#!/usr/bin/env python3
"""Windows/Linux sender. All Tk calls run on the UI thread."""
import json
import queue
import random
import string
import secrets
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
from ui import theme, header, card, about, clipboard, bind_clipboard, ConnectionLight, StatusTag, Button, show_window, IPVersionSwitch
from network import resolve_address, details, local_address, transfer_details
from common import settings, normalize, PeerHealth, HEARTBEAT_SECONDS, STATUS_TIMEOUT_SECONDS, TransferStats, valid_transfer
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

def transmit(client, text, config, playback, report, on_key=None, *, pause_rng=None, mistake_rng=None, on_transfer=None):
    session = None
    # Independent streams: adding corrected mistakes must not shift pause positions.
    pause_rng=random.Random() if pause_rng is None else pause_rng
    mistake_rng=random.Random() if mistake_rng is None else mistake_rng
    try:
        if not playback.wait(config['countdown']/1000, lambda ms: report(f'Starts in {ms} ms — focus destination')): return
        session = client.request('begin')['session']
        timing = settings(config['wpm'], config['frequency'], config['pause_min']/1000, config['pause_max']/1000)
        wpm, frequency, low, high = timing
        def interval():return pause_rng.randint(1,frequency) if config['random_pauses'] else frequency
        next_pause=interval() if frequency else None
        for index, char in enumerate(text, 1):
            if not playback.wait(0): return
            if on_key:on_key('sending',index-1,index)
            # Advance only after acknowledgement; never retry an uncertain key automatically.
            if config.get('mistakes') and char in string.ascii_letters and mistake_rng.random()*100 < config.get('mistake_rate',2):
                alphabet=string.ascii_uppercase if char.isupper() else string.ascii_lowercase
                wrong=mistake_rng.choice(alphabet.replace(char,''))
                reply=client.request('corrected_key', {'session':session,'char':char,'wrong':wrong})
            else:
                reply=client.request('key', {'session': session, 'char': char})
            if on_transfer and isinstance(reply,dict) and valid_transfer(reply.get('transfer')):on_transfer(reply['transfer'])
            if on_key:on_key('sent',index-1,index)
            report(f'Sent {index}/{len(text)} characters')
            if index < len(text):
                if not playback.wait(60/(5*wpm)):return
                if next_pause is not None and index==next_pause:
                    extra=pause_rng.uniform(low,high)
                    if not playback.wait(extra,lambda ms:report(f'Random pause · {ms} ms remaining' if config['random_pauses'] else f'Pause · {ms} ms remaining')):return
                    next_pause=index+interval()
        report('Completed')
    finally:
        if session:
            try: client.request('stop', {'session': session})
            except Exception: pass

class Sender:
    def __init__(self, root, *, events=None, instance=None, tray_enabled=False):
        self.root, self.events = root, events if events is not None else queue.Queue()
        self.instance=instance;self.tray=None
        if tray_enabled:
            from tray import Tray
            self.tray=Tray(self.events,role='sender');self.tray.start()
        self.snapshot_indices=['1.0']
        self.config = load_config()
        self.password = self.token = ''
        self.credential_error = ''
        try: self.password, self.token = secrets_for(self.config)
        except Exception as error: self.credential_error = str(error)
        self.tunnel = self.client = None
        self.health=PeerHealth();self.last_tray_check=0
        self.transferred=TransferStats().snapshot();self.transfer_speed=0;self.receiver_version=None
        self.running = self.connecting = self.updating = False
        self.control_busy=False;self.receiver_armed=None;self.state_revision=-1;self.disconnecting=False
        self.cleanup_done=threading.Event();self.cleanup_done.set()
        self.closing=False;self.closed=False
        self.playback = Playback()
        self.quit = threading.Event()
        self.connect_cancel = threading.Event()
        self.identity = secrets.token_hex(16)
        self.approvals = []
        self.active_config = None
        version = Path(__file__).with_name('VERSION').read_text().strip()
        root.title(f'GhostKeys {version} — Sender')
        theme(root);root.minsize(900,640);root.geometry('940x680')
        header(root,'Sender  /  Compose and send', [('Settings',self.settings_dialog),('About',lambda:about(root,self.update)),('Quit sender',self.close)])
        network=card(root,'Connection');network.pack(fill='x',padx=16,pady=(0,8))
        network_actions=ttk.Frame(network,style='Card.TFrame');network_actions.pack(side='right')
        self.connect_button=Button(network_actions,text='Connect',style='Primary.TButton',command=self.connect);self.connect_button.pack(side='left',padx=4)
        self.arm_button=Button(network_actions,text='Arm',command=lambda:self.remote_control('arm'));self.arm_button.pack(side='left',padx=4)
        self.disarm_button=Button(network_actions,text='Disarm',style='Danger.TButton',command=lambda:self.remote_control('disarm'));self.disarm_button.pack(side='left',padx=4)
        self.disconnect_button=Button(network_actions,text='Disconnect',command=self.disconnect);self.disconnect_button.pack(side='left',padx=4)
        indicators=ttk.Frame(network,style='Card.TFrame');indicators.pack(anchor='w')
        self.ssh_light=ConnectionLight(indicators,peer='SSH / Receiver');self.ssh_light.pack(side='left')
        self.receiver_state=tk.StringVar(value='Receiver: Unavailable')
        self.receiver_badge=StatusTag(indicators,textvariable=self.receiver_state);self.receiver_badge.pack(side='left',padx=10)
        body=ttk.Frame(root);body.pack(fill='both',expand=True,padx=16)
        body.columnconfigure(0,weight=1);body.rowconfigure(0,weight=1)
        editor=card(body,'Text to send');editor.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        tools=ttk.Frame(editor,style='Card.TFrame');tools.pack(fill='x',pady=(0,10))
        for label,action in [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all'),('Undo','undo'),('Clear','clear')]:
            Button(tools,text=label,command=lambda action=action:clipboard(self.text,action)).pack(side='left',padx=(0,4))
        text_area=ttk.Frame(editor,style='Card.TFrame');text_area.pack(fill='both',expand=True)
        self.text=tk.Text(text_area,width=50,height=9,wrap='word',undo=True,relief='flat',borderwidth=0,background='#f7f9fc',foreground='#18283f',insertbackground='#12a79b',selectbackground='#cdebe7',padx=10,pady=8,highlightthickness=1,highlightbackground='#dce3ee',highlightcolor='#12a79b')
        scroll=ttk.Scrollbar(text_area,command=self.text.yview);self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');self.text.pack(fill='both',expand=True)
        bind_clipboard(self.text)
        self.text_count=tk.StringVar(value='Words: 0  ·  Characters: 0')
        ttk.Label(editor,textvariable=self.text_count,style='Muted.TLabel').pack(anchor='e',pady=(4,0))
        self.text.bind('<<Modified>>',self.update_text_count)
        self.text.edit_modified(False)
        self.text.tag_configure('sent',background='#dff4ec',foreground='#1c3260')
        self.text.tag_configure('current',background='#ffe4a3',foreground='#1c3260')
        self.text.tag_raise('current')
        ttk.Label(editor,text='Highlight follows live typing; green text is acknowledged. Editing locks during playback.',style='Muted.TLabel',wraplength=500).pack(anchor='w',pady=(6,0))
        timing=card(body,'Typing preferences');timing.grid(row=0,column=1,sticky='ns')
        tabs=ttk.Notebook(timing);tabs.pack(fill='both',expand=True)
        timing_page=ttk.Frame(tabs,style='Card.TFrame',padding=8)
        mistake_page=ttk.Frame(tabs,style='Card.TFrame',padding=8)
        tabs.add(timing_page,text='Timing');tabs.add(mistake_page,text='Humanise')
        self.preference_tabs=tabs
        timing=timing_page
        self.values={}
        labels={'wpm':'Words per minute · 1–400','frequency':'Pause interval · N chars (0 = off)','pause_min':'Min pause · ms','pause_max':'Max pause · ms','countdown':'Start countdown · ms'}
        for keys in [('wpm',),('countdown',),('frequency',),('pause_min','pause_max')]:
            target=timing if keys[0] in ('wpm','countdown') else mistake_page
            row=ttk.Frame(target,style='Card.TFrame');row.pack(fill='x',pady=2)
            for key in keys:
                field=ttk.Frame(row,style='Card.TFrame');field.pack(side='left',fill='x',expand=True,padx=(0,5))
                ttk.Label(field,text=labels[key],style='Muted.TLabel').pack(anchor='w',pady=(0,3))
                self.values[key]=tk.StringVar(value=str(int(float(self.config[key]))) if key in ('pause_min','pause_max','countdown') else str(self.config[key]))
                entry=ttk.Entry(field,textvariable=self.values[key],width=12);entry.pack(fill='x');bind_clipboard(entry)
        self.random_pauses=tk.BooleanVar(value=self.config['random_pauses'])
        ttk.Checkbutton(mistake_page,text='Random pause interval (1–N chars)',variable=self.random_pauses).pack(anchor='w',pady=(6,0))
        self.pause_summary=tk.StringVar()
        ttk.Label(mistake_page,textvariable=self.pause_summary,style='Muted.TLabel',wraplength=220).pack(anchor='w',pady=(4,0))
        for variable in [self.random_pauses,self.values['frequency'],self.values['pause_min'],self.values['pause_max']]:
            variable.trace_add('write',self.update_pause_summary)
        self.update_pause_summary()
        self.mistakes=tk.BooleanVar(value=self.config.get('mistakes',False))
        ttk.Checkbutton(mistake_page,text='Introduce typing mistakes',variable=self.mistakes).pack(anchor='w',pady=(6,0))
        mistake_row=ttk.Frame(mistake_page,style='Card.TFrame');mistake_row.pack(fill='x')
        ttk.Label(mistake_row,text='Rate · % of letters',style='Muted.TLabel').pack(side='left')
        self.mistake_rate=tk.StringVar(value=str(self.config.get('mistake_rate',2)))
        mistake_entry=ttk.Spinbox(mistake_row,from_=0,to=100,textvariable=self.mistake_rate,width=5);mistake_entry.pack(side='right');bind_clipboard(mistake_entry)
        ttk.Label(mistake_page,text='A wrong letter is corrected with Backspace before typing continues.',style='Muted.TLabel',wraplength=220).pack(anchor='w',pady=12)
        playback=ttk.Frame(root,padding=(16,8));playback.pack(side='bottom',fill='x',before=body)
        self.start_button=Button(playback,text='Start / Resume',style='Primary.TButton',command=self.start);self.start_button.pack(side='left',padx=(0,8))
        self.pause_button=Button(playback,text='Pause',command=self.pause);self.pause_button.pack(side='left',padx=(0,8))
        self.stop_button=Button(playback,text='Stop',style='Danger.TButton',command=self.stop);self.stop_button.pack(side='left')
        self.status=tk.StringVar(value='Ready. Connect to a receiver to begin.')
        ttk.Label(playback,textvariable=self.status,style='Subtitle.TLabel',wraplength=500).pack(side='left',padx=12)
        footer=ttk.Frame(root,style='Card.TFrame',padding=(10,8));footer.pack(side='bottom',fill='x',padx=16,pady=(0,12),before=playback)
        self.connection=tk.StringVar();self.render_connection()
        Button(footer,text='Minimize to tray',command=self.hide).pack(side='right',padx=(10,0))
        ttk.Label(footer,textvariable=self.connection,style='Muted.TLabel',wraplength=680).pack(side='left',fill='x',expand=True)
        root.bind('<Escape>',lambda e:self.stop())
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.poll_after=root.after(50,self.poll)
        self.monitor_thread=threading.Thread(target=self.monitor,daemon=True)
        self.monitor_thread.start()

    def hide(self):
        if self.tray:
            if not self.tray.minimize(self.root):self.status.set(self.tray.error)
        else:self.root.iconify()

    def render_connection(self,port=None):
        config=self.active_config or self.config
        text=details(config.get('sender_ip') or local_address(config['host']),config['host'],config['local_port'],port or config['receiver_port'],config['ssh_port'])
        text+='\n'+transfer_details(self.transferred,self.transfer_speed if self.client else 0)
        if self.client and self.receiver_version:text+='  ·  v'+str(self.receiver_version)
        self.connection.set(text)

    def update_transfer(self,stats):
        if valid_transfer(stats) and stats['characters']>=self.transferred['characters']:
            self.transferred={key:stats[key] for key in ('words','characters','bytes')}

    def update_text_count(self,event=None):
        if not self.text.edit_modified():return
        text=self.text.get('1.0','end-1c')
        self.text_count.set(f'Words: {len(text.split()):,}  ·  Characters: {len(text):,}')
        self.text.edit_modified(False)

    def update_pause_summary(self,*args):
        try:
            frequency=int(self.values['frequency'].get())
            low=int(self.values['pause_min'].get());high=int(self.values['pause_max'].get())
            if frequency<=0:self.pause_summary.set('Pauses off · set the interval above 0.')
            elif high<=0:self.pause_summary.set('Pauses off · set a pause duration above 0 ms.')
            elif not 0<=low<=high<=30000:self.pause_summary.set('Set valid whole-millisecond pause bounds.')
            else:
                interval=f'1–{frequency}' if self.random_pauses.get() else str(frequency)
                self.pause_summary.set(f'Pause every {interval} characters\nDuration: {low}–{high} ms')
        except ValueError:self.pause_summary.set('Enter whole numbers for pause settings.')

    def prepare_progress(self,text):
        self.snapshot_indices=['1.0'];line=1;column=0
        for char in text:
            if char=='\n':line+=1;column=0
            else:column+=int(self.root.tk.call('string','length',char))
            self.snapshot_indices.append(f'{line}.{column}')
        self.text.tag_remove('sent','1.0','end');self.text.tag_remove('current','1.0','end')

    def highlight(self,kind,start,end):
        if not 0 <= start < end < len(self.snapshot_indices):return
        first=self.snapshot_indices[start];last=self.snapshot_indices[end]
        self.text.tag_remove('current','1.0','end')
        if kind=='sent':
            self.text.tag_add('sent','1.0',last)
            self.text.tag_configure('current',background='#12a79b',foreground='white')
        else:self.text.tag_configure('current',background='#ffe4a3',foreground='#1c3260')
        self.text.tag_add('current',first,last);self.text.tag_raise('current');self.text.see(first)

    def timing(self):
        config = {**self.config, **{key:float(var.get()) for key,var in self.values.items()}, 'random_pauses':self.random_pauses.get(),'mistakes':self.mistakes.get(),'mistake_rate':int(self.mistake_rate.get())}
        for key in ('pause_min','pause_max','countdown'):
            value=config[key]
            if not value.is_integer(): raise ValueError('Pause and countdown values must be whole milliseconds')
            config[key]=int(value)
            self.values[key].set(str(config[key]))
        if not 0 <= config['mistake_rate'] <= 100: raise ValueError('Mistake rate must be 0–100 percent')
        config['frequency']=int(self.values['frequency'].get())
        settings(config['wpm'],config['frequency'],config['pause_min']/1000,config['pause_max']/1000)
        if not 0 <= config['countdown'] <= 60000: raise ValueError('Countdown must be 0–60000 ms')
        if not __import__('math').isfinite(config['countdown']): raise ValueError('Countdown must be finite')
        return config

    def settings_dialog(self):
        if self.updating or self.running or self.connecting or self.disconnecting or self.client:
            messagebox.showinfo('Settings','Stop and disconnect before changing connection settings.'); return
        existing=getattr(self,'_settings_dialog',None)
        if existing is not None and existing.winfo_exists():
            show_window(existing);return existing
        dialog=tk.Toplevel(self.root);dialog.title('Connection settings');dialog.transient(self.root)
        self._settings_dialog=dialog
        dialog.configure(background='#f0f5f5');dialog.resizable(False,False)
        outer=ttk.Frame(dialog,padding=16);outer.pack(fill='both',expand=True)
        ttk.Label(outer,text='Connection settings',style='Title.TLabel').pack(anchor='w',pady=(0,10))
        box=ttk.Frame(outer,style='Card.TFrame',padding=14);box.pack(fill='both',expand=True)
        box.columnconfigure(1,weight=1);box.columnconfigure(3,weight=1)
        fields={};widgets={}
        def field(key,label,value,row,column=0,span=1,secret=False,width=25):
            ttk.Label(box,text=label,style='Muted.TLabel').grid(row=row,column=column,sticky='w',padx=(0,8),pady=7)
            fields[key]=tk.StringVar(value=str(value))
            entry=ttk.Entry(box,textvariable=fields[key],width=width,show='*' if secret else '')
            entry.grid(row=row,column=column+1,columnspan=span,sticky='ew',padx=(0,12 if column==0 and span==1 else 0),pady=7)
            bind_clipboard(entry);widgets[key]=entry
        field('host','Receiver IP',self.config['host'],0)
        field('ssh_port','SSH Port',self.config['ssh_port'],0,2,width=7)
        field('username','SSH username',self.config['username'],1,span=3)
        field('password','Password / passphrase',self.password,2,span=3,secret=True)
        field('key_file','Private key (optional)',self.config['key_file'],3,span=3)
        field('local_port','Local Port',self.config['local_port'],4,width=7)
        field('receiver_port','Receiver Port',self.config['receiver_port'],4,2,width=7)
        field('token','Receiver token',self.token,5,span=3,secret=True)
        ttk.Label(box,text='IP version',style='Muted.TLabel').grid(row=6,column=0,sticky='w',padx=(0,8),pady=7)
        family=tk.StringVar(value=self.config.get('ip_family','IPv4'))
        switch=IPVersionSwitch(box,family);switch.grid(row=6,column=1,sticky='w',padx=(0,12))
        ttk.Label(box,text='Sender IP',style='Muted.TLabel').grid(row=6,column=2,sticky='w',padx=(0,8))
        sender_address=tk.StringVar(value=local_address(self.config['host']))
        address_entry=ttk.Entry(box,textvariable=sender_address,state='readonly',width=25)
        address_entry.grid(row=6,column=3,sticky='ew');bind_clipboard(address_entry)
        # Route lookup uses numeric addresses only; no DNS or blocking SSH work in Tk callbacks.
        def refresh_address(*args):
            import ipaddress
            try:
                address=ipaddress.ip_address(fields['host'].get().strip().strip('[]'))
                sender_address.set(local_address(str(address)) if address.version==(6 if family.get()=='IPv6' else 4) else '—')
            except ValueError:sender_address.set('—')
        traces=[(var,var.trace_add('write',refresh_address)) for var in (fields['host'],family)]
        def dispose(event):
            if event.widget is not dialog:return
            for var,trace in traces:var.trace_remove('write',trace)
            if self._settings_dialog is dialog:self._settings_dialog=None
        dialog.bind('<Destroy>',dispose,add='+')
        refresh_address()
        remember=tk.BooleanVar(value=True)
        ttk.Checkbutton(box,text='Remember password and token in OS credential store',variable=remember).grid(row=7,columnspan=4,sticky='w',pady=(10,0))
        ttk.Label(outer,text=f'Config: {CONFIG_DIR / "sender.json"}',style='Subtitle.TLabel',wraplength=620).pack(anchor='w',pady=(10,0))
        actions=ttk.Frame(outer);actions.pack(fill='x',pady=(12,0))
        dialog.fields=fields;dialog.field_widgets=widgets;dialog.family=family;dialog.sender_address=sender_address
        dialog.ip_switch=switch
        def save():
            try:
                config=self.timing()
                for key,var in fields.items():
                    if key not in ('password','token'): config[key]=var.get().strip()
                for key in ('ssh_port','local_port','receiver_port'):
                    config[key]=int(config[key])
                    if not 1 <= config[key] <= 65535: raise ValueError('Ports must be 1–65535')
                if not config['host'] or not config['username'] or not fields['token'].get(): raise ValueError('Host, username and token are required')
                config['ip_family']=family.get()
                config['host']=resolve_address(config['host'],family.get())
                fields['host'].set(config['host'])
                config['sender_ip']=local_address(config['host']);sender_address.set(config['sender_ip'])
                save_config(config,fields['password'].get(),fields['token'].get(),remember.get())
                self.config=config;self.password=fields['password'].get();self.token=fields['token'].get();self.render_connection()
                dialog.destroy()
            except Exception as error: messagebox.showerror('Settings',str(error),parent=dialog)
        Button(actions,text='Save',style='Primary.TButton',command=save).pack(side='right')
        Button(actions,text='Cancel',command=dialog.destroy).pack(side='right',padx=(0,8))
        dialog.bind('<Escape>',lambda event:dialog.destroy())
        dialog.grab_set()
        widgets['host'].focus_set()
        return dialog

    def update(self):
        if self.updating: return
        if self.running or self.client or self.connecting or self.disconnecting:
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
        if self.updating or self.client or self.connecting or self.disconnecting: return
        if not self.config['host'] or not self.token:
            self.settings_dialog();return
        self.connecting=True;self.status.set('Connecting…')
        self.connect_cancel=threading.Event();cancel=self.connect_cancel
        config=self.config.copy();password=self.password;token=self.token
        def worker():
            tunnel=Tunnel();client=None
            try:
                config['host']=resolve_address(config['host'],config.get('ip_family','IPv4'))
                tunnel.connect(config,password,lambda host,fingerprint:self.confirm_host(host,fingerprint,cancel))
                client=ReceiverClient(config['local_port'],token,secrets.token_hex(16),tunnel=tunnel)
                info={'ip':tunnel.sender_ip}
                info.update(ssh_username=config['username'],ssh_port=config['ssh_port'],local_port=config['local_port'],receiver_host=tunnel.receiver_ip)
                reply=client.request('connect',{'peer':info})
                if not {'persistent_arming_v2','remote_arm','transfer_stats_v1'}.issubset(reply.get('features',[])):
                    raise ValueError('Receiver is running an older version. Update it, Quit receiver (including tray), and reopen it before connecting.')
                config['sender_ip']=tunnel.sender_ip
                if self.quit.is_set() or cancel.is_set(): raise ValueError('Connection cancelled')
                self.events.put(('connected',(tunnel,client,config)))
                self.events.put(('receiver_state',(client,reply['armed'],reply.get('state_revision',0))))
            except Exception as error:
                if client:
                    try: client.request('disconnect')
                    except Exception: pass
                tunnel.close();self.events.put(('connect_error',str(error)))
        threading.Thread(target=worker,daemon=True).start()

    def remote_control(self,action):
        if not self.client or self.control_busy or self.updating:return
        if action=='disarm':self.stop()
        self.control_busy=True;client=self.client
        def worker():
            try:
                info=client.request(action)
                self.events.put(('control_done',(client,info['armed'],None,info.get('state_revision',0))))
            except Exception as error:self.events.put(('control_done',(client,None,str(error),-1)))
        threading.Thread(target=worker,daemon=True).start()

    def disconnect(self):
        self.connect_cancel.set();self.stop()
        client,tunnel=self.client,self.tunnel
        self.client=self.tunnel=None;self.receiver_armed=None;self.control_busy=False;self.state_revision=-1
        self.active_config=None
        self.health.clear();self.receiver_state.set('Receiver: Unavailable');self.ssh_light.set(False)
        self.receiver_badge.configure(style='Tag.Grey.TLabel');self.transfer_speed=0;self.render_connection()
        if not client and not tunnel:return
        self.disconnecting=True;done=threading.Event();self.cleanup_done=done
        def worker():
            try:
                if client:
                    try:client.request('disconnect')
                    except Exception:pass
                if tunnel:tunnel.close()
            finally:done.set();self.events.put(('disconnected',None))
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
        if text!=self.text.get('1.0','end-1c'):
            self.text.delete('1.0','end');self.text.insert('1.0',text)
        self.prepare_progress(text)
        self.playback=Playback();self.running=True;self.text.configure(state='disabled')
        client=self.client;playback=self.playback
        def worker():
            result='Stopped'
            try:
                transmit(client,text,config,playback,lambda text:self.events.put(('status',text)),lambda kind,start,end:self.events.put(('progress',(kind,start,end))),on_transfer=lambda stats:self.events.put(('transfer',(client,stats))))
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
        next_poll=time.monotonic()+HEARTBEAT_SECONDS
        while not self.quit.wait(max(0,next_poll-time.monotonic())):
            next_poll=time.monotonic()+HEARTBEAT_SECONDS
            client=self.client
            if not client: continue
            try:
                info=client.request('heartbeat')
                if not info.get('online',True):raise ValueError('Receiver has quit')
                now=time.monotonic()
                byte_count=info.get('transfer',{}).get('bytes',info['bytes'])
                if client is not previous: last_bytes=byte_count;last_time=now;previous=client
                speed=max(0,byte_count-last_bytes)/max(.001,now-last_time)
                last_bytes=byte_count;last_time=now
                config=self.active_config
                if config:
                    self.events.put(('heartbeat',(client,now,{**info,'rate':speed})))
            except Exception as error: self.events.put(('lost',(client,str(error))))

    def poll(self):
        if self.closing:return
        if self.poll_after:self.root.after_cancel(self.poll_after);self.poll_after=None
        try:
            while True:
                kind,value=self.events.get_nowait()
                if kind=='window':
                    if value=='show':show_window(self.root)
                    elif value=='hide':self.hide()
                    elif value=='menu' and self.tray:self.tray.popup(self.root)
                    elif value=='quit':
                        self.close()
                        if self.closing:return
                elif kind=='progress':self.highlight(*value)
                elif kind=='update_progress': self.status.set(value)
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
                    self.health.seen(time.monotonic())
                    self.transferred=TransferStats().snapshot();self.transfer_speed=0;self.receiver_version=None;self.render_connection()
                    self.status.set('Connected. Arm receiver, focus destination, then Start.')
                elif kind=='connect_error': self.connecting=False;self.status.set(value)
                elif kind=='disconnected':self.disconnecting=False
                elif kind=='control_done':
                    if value[0] is self.client:
                        self.control_busy=False
                        if value[2]:self.status.set('Receiver control failed: '+value[2])
                        elif value[3]>=self.state_revision:self.state_revision=value[3];self.receiver_armed=value[1];self.receiver_state.set('Receiver: Armed' if value[1] else 'Receiver: Disarmed');self.status.set('Receiver armed' if value[1] else 'Receiver manually disarmed')
                elif kind=='receiver_state':
                    if value[0] is self.client and value[2]>=self.state_revision:
                        self.state_revision=value[2];self.receiver_armed=value[1];self.receiver_state.set('Receiver: Armed' if value[1] else 'Receiver: Disarmed')
                elif kind=='connection':
                    if value[0] is self.client: self.connection.set(value[1])
                elif kind=='transfer':
                    if value[0] is self.client:
                        self.update_transfer(value[1]);self.render_connection()
                elif kind=='heartbeat':
                    client,received,info=value
                    if client is not None and client is self.client:
                        if time.monotonic()-received>=STATUS_TIMEOUT_SECONDS:
                            self.disconnect();self.status.set('Disconnected: receiver heartbeat expired')
                        else:
                            self.health.seen(received);self.update_transfer(info.get('transfer'))
                            self.transfer_speed=info.get('rate',0);self.receiver_version=info.get('version','?');self.render_connection(info.get('port'))
                            revision=info.get('state_revision',0)
                            if revision>=self.state_revision:
                                self.state_revision=revision;self.receiver_armed=info['armed']
                                self.receiver_state.set('Receiver: Armed' if info['armed'] else 'Receiver: Disarmed')
                elif kind=='lost':
                    if value[0] is self.client: self.disconnect();self.status.set('Disconnected: '+value[1])
                elif kind=='done': self.running=False;self.text.configure(state='normal');self.status.set(value)
                elif kind=='status' and not self.playback.paused.is_set(): self.status.set(value)
        except queue.Empty: pass
        now=time.monotonic()
        if self.client and self.health.last_seen is not None and not self.health.fresh(now):
            self.disconnect();self.status.set('Disconnected: no receiver heartbeat for 4 seconds')
        if self.tray and now-self.last_tray_check>=HEARTBEAT_SECONDS:
            self.last_tray_check=now;self.tray.check(self.root)
        self.ssh_light.set(bool(self.client))
        if not self.client:self.receiver_state.set('Receiver: Unavailable')
        self.receiver_badge.configure(style='Tag.'+('Grey' if not self.client or self.receiver_armed is None else ('Green' if self.receiver_armed else 'Red'))+'.TLabel')
        for button,enabled in [(self.connect_button,not(self.client or self.connecting or self.disconnecting or self.updating)),(self.disconnect_button,bool(self.client or self.connecting)),(self.start_button,bool(self.client) and not self.updating and (not self.running or not self.playback.stopped.is_set())),(self.pause_button,self.running and not self.playback.paused.is_set()),(self.stop_button,self.running),(self.arm_button,bool(self.client) and self.receiver_armed is False and not self.control_busy and not self.running),(self.disarm_button,bool(self.client) and self.receiver_armed is True and not self.control_busy)]:
            button.state(['!disabled'] if enabled else ['disabled'])
        if not self.quit.is_set(): self.poll_after=self.root.after(50,self.poll)

    def close(self):
        if self.updating:
            messagebox.showinfo('Update','Wait for the update to finish before closing.');return
        if self.closing:return
        self.closing=True
        if self.instance:self.instance.begin_close()
        if getattr(self,'poll_after',None):self.root.after_cancel(self.poll_after);self.poll_after=None
        self.quit.set();self.disconnect();self.status.set('Closing connection…')
        deadline=time.monotonic()+4
        def finish():
            if (self.cleanup_done.is_set() and not self.monitor_thread.is_alive()) or time.monotonic()>=deadline:
                if self.tray:self.tray.close()
                if self.instance:self.instance.close()
                self.closed=True
                self.root.destroy()
            else:self.root.after(50,finish)
        finish()

def main():
    from app_instance import Instance
    events=queue.Queue();instance=Instance('sender',lambda:events.put(('window','show')))
    try:
        if not instance.acquire():return
        root=tk.Tk();Sender(root,events=events,instance=instance,tray_enabled=True);root.mainloop()
    finally:instance.close()

if __name__=='__main__':main()
