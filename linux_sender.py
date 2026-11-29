#!/usr/bin/env python3
"""Windows/Linux sender. All Tk calls run on the UI thread."""
import json
import queue
import random
import secrets
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
from ui import theme, header, card, about, clipboard, bind_clipboard
from common import settings, normalize
from connection import (Tunnel, ReceiverClient, load_config, save_config, secrets_for, machine_info, CONFIG_DIR)

class Playback:
    """Cooperative pause/stop, preserving both the character cursor and remaining delay."""
    def __init__(self):
        self.stopped = threading.Event()
        self.paused = threading.Event()
    def wait(self, seconds, progress=None):
        remaining = seconds
        while remaining > 0 or self.paused.is_set():
            if self.stopped.is_set(): return False
            if self.paused.is_set():
                self.stopped.wait(.02)
                continue
            if progress: progress(max(0, round(remaining * 1000)))
            started = time.monotonic()
            self.stopped.wait(min(.02, remaining))
            remaining -= time.monotonic() - started
        return not self.stopped.is_set()

def transmit(client, text, config, playback, report):
    session = None
    try:
        if not playback.wait(config['countdown']/1000, lambda ms: report(f'Starts in {ms} ms — focus destination')): return
        session = client.request('begin')['session']
        timing = settings(config['wpm'], config['frequency'], config['pause_min']/1000, config['pause_max']/1000)
        wpm, frequency, low, high = timing
        for index, char in enumerate(text, 1):
            if not playback.wait(0): return
            # Advance only after acknowledgement; never retry an uncertain key automatically.
            client.request('key', {'session': session, 'char': char})
            report(f'Sent {index}/{len(text)} characters')
            extra = 0
            if frequency and (random.randrange(frequency) == 0 if config['random_pauses'] else index % frequency == 0):
                extra = random.uniform(low, high)
            if index < len(text) and not playback.wait(60/(5*wpm) + extra): return
        report('Completed')
    finally:
        if session:
            try: client.request('stop', {'session': session})
            except Exception: pass

class Sender:
    def __init__(self, root):
        self.root, self.events = root, queue.Queue()
        self.config = load_config()
        self.password = self.token = ''
        self.credential_error = ''
        try: self.password, self.token = secrets_for(self.config)
        except Exception as error: self.credential_error = str(error)
        self.tunnel = self.client = None
        self.running = self.connecting = self.updating = False
        self.playback = Playback()
        self.quit = threading.Event()
        self.connect_cancel = threading.Event()
        self.identity = secrets.token_hex(16)
        self.approvals = []
        self.active_config = None
        version = Path(__file__).with_name('VERSION').read_text().strip()
        root.title(f'SSH HID Keyboard {version} — Sender')
        theme(root);root.minsize(980,820);root.geometry('1080x840')
        header(root,'Sender  /  Compose and send', [('Settings',self.settings_dialog),('Update',self.update),('About',lambda:about(root))])
        network=card(root,'Connection');network.pack(fill='x',padx=24,pady=(0,14))
        network_actions=ttk.Frame(network,style='Card.TFrame');network_actions.pack(side='right')
        self.connect_button=ttk.Button(network_actions,text='Connect',style='Primary.TButton',command=self.connect);self.connect_button.pack(side='left',padx=4)
        self.disconnect_button=ttk.Button(network_actions,text='Disconnect',command=self.disconnect);self.disconnect_button.pack(side='left',padx=4)
        ttk.Label(network,text='Configure the receiver in Settings, then connect.',style='Muted.TLabel').pack(anchor='w')
        body=ttk.Frame(root);body.pack(fill='both',expand=True,padx=24)
        body.columnconfigure(0,weight=1);body.rowconfigure(0,weight=1)
        editor=card(body,'Text to send');editor.grid(row=0,column=0,sticky='nsew',padx=(0,14))
        tools=ttk.Frame(editor,style='Card.TFrame');tools.pack(fill='x',pady=(0,10))
        for label,action in [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all'),('Undo','undo'),('Clear','clear')]:
            ttk.Button(tools,text=label,command=lambda action=action:clipboard(self.text,action)).pack(side='left',padx=(0,4))
        text_area=ttk.Frame(editor,style='Card.TFrame');text_area.pack(fill='both',expand=True)
        self.text=tk.Text(text_area,width=50,height=14,wrap='word',undo=True,relief='flat',borderwidth=0,background='#f7f9fc',foreground='#18283f',insertbackground='#2359b8',selectbackground='#cbdcf9',padx=14,pady=12,highlightthickness=1,highlightbackground='#dce3ee',highlightcolor='#2359b8')
        scroll=ttk.Scrollbar(text_area,command=self.text.yview);self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');self.text.pack(fill='both',expand=True)
        bind_clipboard(self.text)
        ttk.Label(editor,text='Spaces and line breaks are preserved. Editing is locked during a send.',style='Muted.TLabel',wraplength=530).pack(anchor='w',pady=(10,0))
        timing=card(body,'Typing preferences');timing.grid(row=0,column=1,sticky='ns')
        self.values={}
        for key,label in [('wpm','Words per minute · 1–400'),('frequency','Pause interval · characters (0 = off)'),('pause_min','Minimum pause · ms'),('pause_max','Maximum pause · ms'),('countdown','Start countdown · ms')]:
            ttk.Label(timing,text=label,style='Muted.TLabel').pack(anchor='w',pady=(5,3))
            self.values[key]=tk.StringVar(value=str(self.config[key]))
            entry=ttk.Entry(timing,textvariable=self.values[key],width=25);entry.pack(fill='x');bind_clipboard(entry)
        self.random_pauses=tk.BooleanVar(value=self.config['random_pauses'])
        ttk.Checkbutton(timing,text='Randomize character intervals',variable=self.random_pauses).pack(anchor='w',pady=(14,0))
        playback=ttk.Frame(root,padding=(24,16));playback.pack(side='bottom',fill='x',before=body)
        self.start_button=ttk.Button(playback,text='Start / Resume',style='Primary.TButton',command=self.start);self.start_button.pack(side='left',padx=(0,8))
        self.pause_button=ttk.Button(playback,text='Pause',command=self.pause);self.pause_button.pack(side='left',padx=(0,8))
        self.stop_button=ttk.Button(playback,text='Stop',style='Danger.TButton',command=self.stop);self.stop_button.pack(side='left')
        self.status=tk.StringVar(value='Ready. Connect to a receiver to begin.')
        ttk.Label(playback,textvariable=self.status,style='Subtitle.TLabel',wraplength=600).pack(side='left',padx=18)
        footer=card(root,'Connection details');footer.pack(side='bottom',fill='x',padx=24,pady=(0,20),before=playback)
        self.connection=tk.StringVar(value='Disconnected | 0 text bytes/s')
        ttk.Label(footer,textvariable=self.connection,style='Muted.TLabel',wraplength=980).pack(anchor='w')
        root.bind('<Escape>',lambda e:self.stop())
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.after(50,self.poll)
        threading.Thread(target=self.monitor,daemon=True).start()

    def timing(self):
        config = {**self.config, **{key:float(var.get()) for key,var in self.values.items()}, 'random_pauses':self.random_pauses.get()}
        config['frequency']=int(self.values['frequency'].get())
        settings(config['wpm'],config['frequency'],config['pause_min']/1000,config['pause_max']/1000)
        if not 0 <= config['countdown'] <= 60000: raise ValueError('Countdown must be 0–60000 ms')
        if not __import__('math').isfinite(config['countdown']): raise ValueError('Countdown must be finite')
        return config

    def settings_dialog(self):
        if self.updating or self.running or self.connecting or self.client:
            messagebox.showinfo('Settings','Stop and disconnect before changing connection settings.'); return
        dialog=tk.Toplevel(self.root);dialog.title('Connection settings');dialog.transient(self.root)
        dialog.configure(padx=20,pady=16)
        fields={}
        entries=[('host','Receiver IP / hostname',self.config['host']),('ssh_port','SSH port',self.config['ssh_port']),('username','SSH username',self.config['username']),('password','SSH password / private key passphrase',self.password),('key_file','Private key path (optional)',self.config['key_file']),('local_port','Local tunnel port',self.config['local_port']),('receiver_port','Receiver port',self.config['receiver_port']),('token','Receiver token',self.token)]
        for row,(key,label,value) in enumerate(entries):
            ttk.Label(dialog,text=label).grid(row=row,column=0,sticky='w',padx=8,pady=4)
            fields[key]=tk.StringVar(value=str(value))
            entry=ttk.Entry(dialog,textvariable=fields[key],width=48,show='*' if key in ('password','token') else '')
            entry.grid(row=row,column=1,padx=8,pady=4);bind_clipboard(entry)
        remember=tk.BooleanVar(value=True)
        ttk.Checkbutton(dialog,text='Remember password and token in OS credential store',variable=remember).grid(row=8,columnspan=2)
        ttk.Label(dialog,text=f'Config: {CONFIG_DIR / "sender.json"}',wraplength=600).grid(row=9,columnspan=2)
        def save():
            try:
                config=self.timing()
                for key,var in fields.items():
                    if key not in ('password','token'): config[key]=var.get().strip()
                for key in ('ssh_port','local_port','receiver_port'):
                    config[key]=int(config[key])
                    if not 1 <= config[key] <= 65535: raise ValueError('Ports must be 1–65535')
                if not config['host'] or not config['username'] or not fields['token'].get(): raise ValueError('Host, username and token are required')
                save_config(config,fields['password'].get(),fields['token'].get(),remember.get())
                self.config=config;self.password=fields['password'].get();self.token=fields['token'].get()
                dialog.destroy()
            except Exception as error: messagebox.showerror('Settings',str(error),parent=dialog)
        ttk.Button(dialog,text='Save',command=save).grid(row=10,columnspan=2,pady=8)
        dialog.grab_set()

    def update(self):
        if self.updating: return
        if self.running or self.client or self.connecting:
            messagebox.showinfo('Update', 'Stop playback and disconnect before updating.');return
        from updater import start
        self.updating=True
        self.status.set('Checking for updates…')
        start(Path(__file__).resolve().parent,self.events)

    def confirm_host(self,host,fingerprint,cancel):
        done=threading.Event();answer=[];self.approvals.append(done)
        self.events.put(('confirm',(host,fingerprint,done,answer)))
        while not done.wait(.1):
            if self.quit.is_set() or cancel.is_set(): return False
        return bool(answer and answer[0])

    def connect(self):
        if self.updating or self.client or self.connecting: return
        if not self.config['host'] or not self.token:
            self.settings_dialog();return
        self.connecting=True;self.status.set('Connecting…')
        self.connect_cancel=threading.Event();cancel=self.connect_cancel
        config=self.config.copy();password=self.password;token=self.token
        def worker():
            tunnel=Tunnel();client=None
            try:
                tunnel.connect(config,password,lambda host,fingerprint:self.confirm_host(host,fingerprint,cancel))
                client=ReceiverClient(config['local_port'],token,self.identity)
                info=machine_info()
                info.update(ssh_username=config['username'],ssh_port=config['ssh_port'],local_port=config['local_port'],receiver_host=config['host'])
                client.request('connect',{'peer':info})
                if self.quit.is_set() or cancel.is_set(): raise ValueError('Connection cancelled')
                self.events.put(('connected',(tunnel,client,config)))
            except Exception as error:
                if client:
                    try: client.request('disconnect')
                    except Exception: pass
                tunnel.close();self.events.put(('connect_error',str(error)))
        threading.Thread(target=worker,daemon=True).start()

    def disconnect(self):
        self.connect_cancel.set()
        self.stop()
        client,tunnel=self.client,self.tunnel
        self.client=self.tunnel=None
        self.connection.set('Disconnected | 0 bytes/s')
        def worker():
            if client:
                try: client.request('disconnect')
                except Exception: pass
            if tunnel: tunnel.close()
        threading.Thread(target=worker,daemon=True).start()

    def start(self):
        if self.updating: return
        if self.running:
            self.playback.paused.clear();self.status.set('Resuming…');return
        if not self.client: messagebox.showinfo('Connect','Connect to the receiver first.');return
        try:
            config=self.timing();text=normalize(self.text.get('1.0','end-1c'))
            if not 1 <= len(text) <= 100000: raise ValueError('Enter 1–100000 characters')
        except ValueError as error: messagebox.showerror('Input',str(error));return
        self.playback=Playback();self.running=True;self.text.configure(state='disabled')
        client=self.client;playback=self.playback
        def worker():
            result='Stopped'
            try:
                transmit(client,text,config,playback,lambda text:self.events.put(('status',text)))
                result='Stopped' if playback.stopped.is_set() else 'Completed'
            except Exception as error: result=f'Stopped: {error}. Inspect destination before restarting; no automatic retry.'
            self.events.put(('done',result))
        threading.Thread(target=worker,daemon=True).start()

    def pause(self):
        if self.running:
            self.playback.paused.set();self.status.set('Paused — Start / Resume continues at next character')
    def stop(self): self.playback.stopped.set()

    def monitor(self):
        previous=None;last_bytes=0;last_time=time.monotonic()
        while not self.quit.wait(1):
            client=self.client
            if not client: continue
            try:
                info=client.request('heartbeat')
                now=time.monotonic()
                if client is not previous: last_bytes=info['bytes'];last_time=now;previous=client
                speed=max(0,info['bytes']-last_bytes)/max(.001,now-last_time)
                last_bytes=info['bytes'];last_time=now
                config=self.active_config
                if config:
                    text=f"Connected | {speed:.1f} text bytes/s | receiver IP {config['host']} | reported IP {info['ip']} | machine MAC {info['mac']} | receiver port {info['port']} | local {config['local_port']} | SSH {config['username']}:{config['ssh_port']}"
                    self.events.put(('connection',(client,text)))
            except Exception as error: self.events.put(('lost',(client,str(error))))

    def poll(self):
        try:
            while True:
                kind,value=self.events.get_nowait()
                if kind=='update_progress': self.status.set(value)
                elif kind in ('update_done','update_error'):
                    self.updating=False;self.status.set(value)
                    (messagebox.showinfo if kind=='update_done' else messagebox.showerror)('Update',value)
                elif kind=='confirm':
                    host,fingerprint,done,answer=value
                    answer.append(messagebox.askyesno('Verify SSH host',f'{host}\n{fingerprint}\nCompare this fingerprint with the receiver machine. Trust this host?'))
                    done.set()
                elif kind=='connected':
                    self.tunnel,self.client,self.active_config=value;self.connecting=False
                    if self.connect_cancel.is_set(): self.disconnect();continue
                    self.connection.set('Connected | 0 text bytes/s');self.status.set('Connected. Arm receiver, focus destination, then Start.')
                elif kind=='connect_error': self.connecting=False;self.status.set(value)
                elif kind=='connection':
                    if value[0] is self.client: self.connection.set(value[1])
                elif kind=='lost':
                    if value[0] is self.client: self.disconnect();self.status.set('Disconnected: '+value[1])
                elif kind=='done': self.running=False;self.text.configure(state='normal');self.status.set(value)
                elif kind=='status' and not self.playback.paused.is_set(): self.status.set(value)
        except queue.Empty: pass
        for button,enabled in [(self.connect_button,not(self.client or self.connecting or self.updating)),(self.disconnect_button,bool(self.client or self.connecting)),(self.start_button,bool(self.client) and not self.updating),(self.pause_button,self.running and not self.playback.paused.is_set()),(self.stop_button,self.running)]:
            button.state(['!disabled'] if enabled else ['disabled'])
        if not self.quit.is_set(): self.root.after(50,self.poll)

    def close(self):
        if self.updating:
            messagebox.showinfo('Update','Wait for the update to finish before closing.');return
        self.quit.set();self.disconnect();self.root.destroy()

if __name__=='__main__':
    root=tk.Tk();Sender(root);root.mainloop()
