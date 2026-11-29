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
        menu = tk.Menu(root)
        menu.add_command(label='Settings', command=self.settings_dialog)
        root.config(menu=menu)
        frame = ttk.Frame(root, padding=12); frame.pack(fill='both', expand=True)
        self.values = {}
        for row, (key, label) in enumerate([('wpm','Words per minute (1–400)'), ('frequency','Pause every / average N characters (0 = off)'), ('pause_min','Minimum pause (ms)'), ('pause_max','Maximum pause (ms)'), ('countdown','Start countdown (ms)')]):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky='w')
            self.values[key] = tk.StringVar(value=str(self.config[key]))
            ttk.Entry(frame, textvariable=self.values[key]).grid(row=row,column=1,sticky='ew')
        self.random_pauses = tk.BooleanVar(value=self.config['random_pauses'])
        ttk.Checkbutton(frame,text='Random character pauses (otherwise fixed every N)',variable=self.random_pauses).grid(row=5,columnspan=2,sticky='w')
        self.text = tk.Text(frame,width=85,height=18,wrap='none',undo=True)
        self.text.grid(row=6,columnspan=2,sticky='nsew',pady=10)
        controls = ttk.Frame(frame); controls.grid(row=7,columnspan=2)
        for label, command in [('Update',self.update),('Connect',self.connect),('Disconnect',self.disconnect),('Start / Resume',self.start),('Pause',self.pause),('Stop (Esc)',self.stop)]:
            ttk.Button(controls,text=label,command=command).pack(side='left',padx=3)
        self.status=tk.StringVar(value='Open Settings, connect, arm receiver, then Start.')
        ttk.Label(frame,textvariable=self.status,wraplength=780).grid(row=8,columnspan=2,sticky='w',pady=8)
        self.connection=tk.StringVar(value='Disconnected | 0 bytes/s')
        ttk.Label(frame,textvariable=self.connection,wraplength=780).grid(row=9,columnspan=2,sticky='w')
        frame.columnconfigure(1,weight=1);frame.rowconfigure(6,weight=1)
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
        fields={}
        entries=[('host','Receiver IP / hostname',self.config['host']),('ssh_port','SSH port',self.config['ssh_port']),('username','SSH username',self.config['username']),('password','SSH password / private key passphrase',self.password),('key_file','Private key path (optional)',self.config['key_file']),('local_port','Local tunnel port',self.config['local_port']),('receiver_port','Receiver port',self.config['receiver_port']),('token','Receiver token',self.token)]
        for row,(key,label,value) in enumerate(entries):
            ttk.Label(dialog,text=label).grid(row=row,column=0,sticky='w',padx=8,pady=4)
            fields[key]=tk.StringVar(value=str(value))
            ttk.Entry(dialog,textvariable=fields[key],width=48,show='*' if key in ('password','token') else '').grid(row=row,column=1,padx=8)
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
        if not self.quit.is_set(): self.root.after(50,self.poll)

    def close(self):
        if self.updating:
            messagebox.showinfo('Update','Wait for the update to finish before closing.');return
        self.quit.set();self.disconnect();self.root.destroy()

if __name__=='__main__':
    root=tk.Tk();Sender(root);root.mainloop()
