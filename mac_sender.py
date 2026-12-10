#!/usr/bin/env python3
"""macOS sender. All Tk calls run on the UI thread."""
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
from ui import hide_native_dialog_controls, ToggleSwitch, RoundedChoice, SelectableDetails, StatusMessage, theme, header, card, about, clipboard, bind_clipboard, StatusToggle, Button, show_window, RoundedNotebook
from common import text_counts, TransferRates
from network import resolve_address, details, local_address, transfer_details
from common import settings, normalize, PeerHealth, HEARTBEAT_SECONDS, STATUS_TIMEOUT_SECONDS, TransferStats, valid_transfer
from usage_metrics import UsageMetrics,privacy_dialog
from app_support import help_dialog,bind_shortcuts,profile_dialog,diagnostic
from batch_sender import batch_settings, transmit_batches
from connection import (Tunnel, ReceiverClient, load_config, save_config, save_preferences, secrets_for, machine_info, CONFIG_DIR)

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
        if config.get('typing_mode','char') == 'batch':
            transmit_batches(client,session,text,config,playback,report,on_key,on_transfer)
            return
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
        self.metrics=UsageMetrics('sender-macos')
        self.metrics.event('app_open')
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
        except Exception as error: self.credential_error = diagnostic(error)
        self.tunnel = self.client = None
        self.health=PeerHealth();self.last_tray_check=0
        self.transferred=TransferStats().snapshot();self.transfer_speed=0;self.transfer_rates=None;self.receiver_version=None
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
        theme(root);root.minsize(936,640);root.geometry('940x680')
        header(root,f'Sender | v{version}', [('Help',lambda:help_dialog(root)),('Settings',self.settings_dialog),('About',lambda:about(root,self.update)),('Quit',self.close)],logo_size=65)
        network=card(root,'Connection');network.pack(fill='x',padx=16,pady=(0,8))
        indicators=ttk.Frame(network,style='Card.TFrame');indicators.pack(fill='x')
        self.network_toggle=StatusToggle(indicators,'Network',lambda:self.disconnect() if self.client else self.connect())
        self.network_toggle.pack(side='left',fill='x',expand=True,padx=(0,6))
        self.receiver_toggle=StatusToggle(indicators,'Receiver',lambda:self.remote_control('disarm' if self.receiver_armed else 'arm'))
        self.receiver_toggle.pack(side='left',fill='x',expand=True,padx=(6,0))
        self.receiver_toggle.set(None,enabled=False)
        body=ttk.Frame(root);body.pack(fill='both',expand=True,padx=16)
        body.columnconfigure(0,weight=1);body.rowconfigure(0,weight=1)
        editor=card(body,'Text to send');editor.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        tools=ttk.Frame(editor,style='Card.TFrame');tools.pack(fill='x',pady=(0,10))
        self.edit_buttons={}
        for label,action in [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all'),('Undo','undo'),('Redo','redo'),('Clear','clear')]:
            button=Button(tools,text=label,icon=action,tooltip=label,style='Compact.TButton',padding=(5,3),command=lambda action=action:clipboard(self.text,action));button.pack(side='left',padx=(0,4));self.edit_buttons[action]=button
        text_area=ttk.Frame(editor,style='Card.TFrame');text_area.pack(fill='both',expand=True)
        self.text=tk.Text(text_area,width=50,height=9,wrap='word',undo=True,relief='flat',borderwidth=0,background='#f7f9fc',foreground='#18283f',insertbackground='#12a79b',selectbackground='#cdebe7',padx=10,pady=8,highlightthickness=1,highlightbackground='#dce3ee',highlightcolor='#12a79b')
        scroll=ttk.Scrollbar(text_area,command=self.text.yview);self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y');self.text.pack(fill='both',expand=True)
        bind_clipboard(self.text)
        self.text_count=tk.StringVar(value='Words: 0  ·  Characters: 0  ·  Spaces: 0  ·  Sentences: 0')
        ttk.Label(editor,textvariable=self.text_count,style='Muted.TLabel').pack(anchor='e',pady=(4,0))
        self.text.bind('<<Modified>>',self.update_text_count)
        self.text.edit_modified(False)
        self.text.tag_configure('sent',background='#dff4ec',foreground='#1c3260')
        self.text.tag_configure('current',background='#ffe4a3',foreground='#1c3260')
        self.text.tag_raise('current')
        ttk.Label(editor,text='Highlight follows live typing. Green text is acknowledged. Editing blocked during playback.',style='Muted.TLabel',font=('TkDefaultFont',9)).pack(anchor='w',pady=(6,0))
        timing=card(body,'Typing preferences');timing.grid(row=0,column=1,sticky='ns')
        tabs=RoundedNotebook(timing);tabs.pack(fill='both',expand=True)
        timing_page=ttk.Frame(tabs,style='Card.TFrame',padding=8)
        mistake_page=ttk.Frame(tabs,style='Card.TFrame',padding=8)
        batch_page=ttk.Frame(tabs,style='Card.TFrame',padding=8)
        tabs.add(timing_page,text='Timing');tabs.add(mistake_page,text='Humanise');tabs.add(batch_page,text='Batch')
        self.humanise_page=mistake_page
        self.preference_tabs=tabs
        timing=timing_page
        self.values={}
        labels={'wpm':'Words per minute · 1–800','frequency':'Pause interval · N chars (0 = off)','pause_min':'Min pause · ms','pause_max':'Max pause · ms','countdown':'Start countdown · ms'}
        for keys in [('wpm',),('countdown',),('frequency',),('pause_min','pause_max')]:
            target=timing if keys[0] in ('wpm','countdown') else mistake_page
            row=ttk.Frame(target,style='Card.TFrame');row.pack(fill='x',pady=2)
            for key in keys:
                field=ttk.Frame(row,style='Card.TFrame');field.pack(side='left',fill='x',expand=True,padx=(0,5))
                ttk.Label(field,text=labels[key],style='Muted.TLabel').pack(anchor='w',pady=(0,3))
                self.values[key]=tk.StringVar(value=str(int(float(self.config[key]))) if key in ('pause_min','pause_max','countdown') else str(self.config[key]))
                entry=ttk.Spinbox(field,textvariable=self.values[key],width=12,from_=1 if key=='wpm' else 0,to=800 if key=='wpm' else 100000 if key=='frequency' else 60000 if key=='countdown' else 30000,increment=1);entry.pack(fill='x');bind_clipboard(entry)
        self.random_pauses=tk.BooleanVar(value=self.config['random_pauses'])
        ToggleSwitch(mistake_page,text='Random pause interval (1–N chars)',variable=self.random_pauses).pack(anchor='w',pady=(6,0))
        self.pause_summary=tk.StringVar()
        ttk.Label(mistake_page,textvariable=self.pause_summary,style='Muted.TLabel',font=('TkDefaultFont',9)).pack(anchor='w',pady=(4,0))
        for variable in [self.random_pauses,self.values['frequency'],self.values['pause_min'],self.values['pause_max']]:
            variable.trace_add('write',self.update_pause_summary)
        self.update_pause_summary()
        self.mistakes=tk.BooleanVar(value=self.config.get('mistakes',False))
        ToggleSwitch(mistake_page,text='Introduce typing mistakes',variable=self.mistakes).pack(anchor='w',pady=(6,0))
        mistake_row=ttk.Frame(mistake_page,style='Card.TFrame');mistake_row.pack(fill='x')
        ttk.Label(mistake_row,text='Rate · % of letters',style='Muted.TLabel').pack(side='left')
        self.mistake_rate=tk.StringVar(value=str(self.config.get('mistake_rate',2)))
        mistake_entry=ttk.Spinbox(mistake_row,from_=0,to=100,textvariable=self.mistake_rate,width=5);mistake_entry.pack(side='right');bind_clipboard(mistake_entry)
        self.typing_mode=tk.StringVar(value=self.config.get('typing_mode','char'))
        self.batch_size=tk.StringVar(value=str(self.config.get('batch_size',16)))
        mode_row=ttk.Frame(batch_page,style='Card.TFrame');mode_row.pack(fill='x',pady=(0,10))
        style=ttk.Style(root)
        style.configure('BatchMode.Toolbutton',padding=(8,6),foreground='#1c3260',background='#e8f1f1')
        style.map('BatchMode.Toolbutton',foreground=[('selected','white')],background=[('selected','#087e74')])
        for label,value in (('Character','char'),('Batch','batch')):
            RoundedChoice(mode_row,text=label,value=value,variable=self.typing_mode).pack(side='left',fill='x',expand=True)
        ttk.Label(batch_page,text='Characters per batch · 2–128',style='Muted.TLabel').pack(anchor='w',pady=(0,3))
        self.batch_size_entry=ttk.Spinbox(batch_page,from_=2,to=128,textvariable=self.batch_size,width=8)
        self.batch_size_entry.pack(fill='x');bind_clipboard(self.batch_size_entry)
        ttk.Label(batch_page,text='The receiver applies speed, pauses and corrected mistakes. Saved Humanise values remain active; switch to Character to edit them.',style='Muted.TLabel',wraplength=230).pack(anchor='w',pady=(10,0))
        self.typing_mode.trace_add('write',self.update_batch_mode)
        self.update_batch_mode()
        playback=ttk.Frame(root,padding=(16,8));playback.pack(side='bottom',fill='x',before=body)
        self.start_button=Button(playback,text='Start / Resume',style='Primary.TButton',command=self.start);self.start_button.pack(side='left',padx=(0,8))
        self.pause_button=Button(playback,text='Pause',command=self.pause);self.pause_button.pack(side='left',padx=(0,8))
        self.stop_button=Button(playback,text='Stop',style='Danger.TButton',command=self.stop);self.stop_button.pack(side='left')
        self.status=tk.StringVar(value='Ready. Connect to a receiver to begin.')
        StatusMessage(playback,self.status).pack(side='left',fill='x',expand=True,padx=12)
        footer=ttk.Frame(root,style='Card.TFrame',padding=(10,8));footer.pack(side='bottom',fill='x',padx=16,pady=(0,12),before=playback)
        self.connection=tk.StringVar();self.render_connection()
        Button(footer,text='Minimize to tray',command=self.hide).pack(side='right',padx=(10,0))
        SelectableDetails(footer,self.connection).pack(side='left',fill='x',expand=True)
        root.bind('<Escape>',lambda e:self.stop())
        bind_shortcuts(root,{'Settings':self.settings_dialog,'About':lambda:about(root,self.update),
            'Help':lambda:help_dialog(root),'Quit':self.close,'Connect':self.connect,'Disconnect':self.disconnect,
            'Arm':lambda:self.remote_control('arm'),'Disarm':lambda:self.remote_control('disarm'),
            **{label:(lambda action=action:clipboard(self.text,action)) for label,action in
                [('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select all','select_all'),('Undo','undo'),('Redo','redo'),('Clear','clear')]},
            'Timing':lambda:self.preference_tabs.select(0),'Humanise':lambda:self.preference_tabs.select(1),
            'Batch':lambda:self.preference_tabs.select(2),'Start / Resume':self.start,'Pause':self.pause,'Stop':self.stop})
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
        text+='\n'+transfer_details(self.transferred,self.transfer_speed if self.client else 0,self.transfer_rates if self.client else None)
        if self.client and self.receiver_version:text+='  ·  v'+str(self.receiver_version)
        self.connection.set(text)

    def update_transfer(self,stats):
        if valid_transfer(stats) and stats['characters']>=self.transferred['characters']:
            self.transferred={key:stats[key] for key in ('words','characters','bytes')}

    def update_text_count(self,event=None):
        if not self.text.edit_modified():return
        text=self.text.get('1.0','end-1c')
        counts=text_counts(text)
        self.text_count.set('  ·  '.join(f'{label}: {counts[key]:,}' for label,key in [('Words','words'),('Characters','characters'),('Spaces','spaces'),('Sentences','sentences')]))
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
                self.pause_summary.set(f'Every {interval} chars · {low}–{high} ms')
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

    def update_batch_mode(self,*args):
        batching=self.typing_mode.get()=='batch'
        def visit(widget):
            for child in widget.winfo_children():
                if isinstance(child,(ttk.Entry,ttk.Spinbox,ttk.Checkbutton)):
                    child.state(['disabled'] if batching else ['!disabled'])
                visit(child)
        visit(self.humanise_page)
        self.batch_size_entry.state(['!disabled'] if batching else ['disabled'])

    def timing(self):
        config = {**self.config, **{key:float(var.get()) for key,var in self.values.items()}, 'random_pauses':self.random_pauses.get(),'mistakes':self.mistakes.get(),'mistake_rate':int(self.mistake_rate.get())}
        for key in ('pause_min','pause_max','countdown'):
            value=config[key]
            if not value.is_integer(): raise ValueError('Pause and countdown values must be whole milliseconds')
            config[key]=int(value)
            self.values[key].set(str(config[key]))
        if not 0 <= config['mistake_rate'] <= 100: raise ValueError('Mistake rate must be 0–100 percent')
        config['typing_mode'],config['batch_size']=batch_settings(self.typing_mode.get(),int(self.batch_size.get()))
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
        dialog=tk.Toplevel(self.root);dialog.withdraw();dialog.title('Connection settings');dialog.transient(self.root)
        self._settings_dialog=dialog
        dialog.configure(background='#f0f5f5');dialog.resizable(False,False)
        outer=ttk.Frame(dialog,padding=16);outer.pack(fill='both',expand=True)
        heading=ttk.Frame(outer);heading.pack(fill='x',pady=(0,8))
        ttk.Label(heading,text='Settings',style='Title.TLabel').pack(side='left')
        Button(heading,text='',icon='cancel',icon_size=14,padding=(8,4),tooltip='Cancel settings',style='Danger.TButton',command=dialog.destroy).pack(side='right')
        box=ttk.Frame(outer,style='Card.TFrame',padding=12);box.pack(fill='both',expand=True)
        for column in range(4):box.columnconfigure(column,weight=1)
        fields={};widgets={}
        def field(key,label,value,row,column=0,span=1,secret=False,width=12):
            cell=ttk.Frame(box,style='Card.TFrame');cell.grid(row=row,column=column,columnspan=span,sticky='ew',padx=(0,8 if column+span<4 else 0),pady=(0,8))
            ttk.Label(cell,text=label,style='Muted.TLabel').pack(anchor='w',pady=(0,3))
            fields[key]=tk.StringVar(value=str(value))
            line=ttk.Frame(cell,style='Card.TFrame');line.pack(fill='x')
            entry=ttk.Entry(line,textvariable=fields[key],width=width,show='*' if secret else '')
            entry.pack(side='left',fill='x',expand=True)
            bind_clipboard(entry);widgets[key]=entry
            if key=='token':
                def paste_token():
                    try:fields['token'].set(dialog.clipboard_get().strip())
                    except tk.TclError:dialog.bell()
                Button(line,text='',icon='paste',icon_size=17,padding=(7,3),tooltip='Paste receiver token',command=paste_token).pack(side='left',padx=(5,0))
                Button(line,text='',icon='clear',icon_size=17,padding=(7,3),tooltip='Clear receiver token',command=lambda:fields['token'].set('')).pack(side='left',padx=(5,0))
        field('host','Receiver IP',self.config['host'],0,width=18)
        field('ssh_port','SSH Port',self.config['ssh_port'],0,1,width=7)
        field('local_port','Local Port',self.config['local_port'],0,2,width=7)
        field('receiver_port','Receiver Port',self.config['receiver_port'],0,3,width=7)
        field('username','SSH Username',self.config['username'],1,span=2,width=22)
        field('password','SSH Password / passphrase',self.password,1,2,span=2,secret=True,width=22)
        field('token','Receiver Token',self.token,2,span=4,secret=True)
        field('key_file','Private key (optional)',self.config['key_file'],3,span=4)
        def dispose(event):
            if event.widget is dialog and self._settings_dialog is dialog:self._settings_dialog=None
        dialog.bind('<Destroy>',dispose,add='+')
        remember=tk.BooleanVar(value=True)
        ToggleSwitch(box,text='Remember password and token in OS credential store',variable=remember).grid(row=4,columnspan=3,sticky='w',padx=(0,8))
        ttk.Label(outer,text=f'Config: {CONFIG_DIR / "sender.json"}',style='Subtitle.TLabel',wraplength=620).pack(anchor='w',pady=(10,0))
        actions=ttk.Frame(box,style='Card.TFrame');actions.grid(row=4,column=3,sticky='e')
        Button(outer,text='Privacy and metrics',command=lambda:privacy_dialog(dialog,self.metrics)).pack(anchor='w',pady=(8,0))
        dialog.fields=fields;dialog.field_widgets=widgets
        Button(outer,text='Profiles',command=lambda:profile_dialog(dialog,'sender',fields)).pack(anchor='w',pady=(8,0))
        def save():
            try:
                config=self.timing()
                for key,var in fields.items():
                    if key not in ('password','token'): config[key]=var.get().strip()
                for key in ('ssh_port','local_port','receiver_port'):
                    config[key]=int(config[key])
                    if not 1 <= config[key] <= 65535: raise ValueError('Ports must be 1–65535')
                if not config['host'] or not config['username'] or not fields['token'].get(): raise ValueError('Host, username and token are required')
                config['host']=resolve_address(config['host'],'IPv4')
                fields['host'].set(config['host'])
                save_config(config,fields['password'].get(),fields['token'].get(),remember.get())
                self.config=config;self.password=fields['password'].get();self.token=fields['token'].get();self.render_connection()
                dialog.destroy()
            except Exception as error: messagebox.showerror('Settings',diagnostic(error),parent=dialog)
        Button(actions,text='Save',icon_size=17,padding=(6,2),style='Primary.TButton',command=save).pack(side='right')
        dialog.bind('<Escape>',lambda event:(dialog.destroy(),'break')[1])
        dialog.update_idletasks()
        hide_native_dialog_controls(dialog)
        show_window(dialog)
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
                config['host']=resolve_address(config['host'],'IPv4')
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
                if client and hasattr(client,'close'):client.close()
                tunnel.close();self.events.put(('connect_error',diagnostic(error)))
        threading.Thread(target=worker,daemon=True).start()

    def remote_control(self,action):
        if not self.client or self.control_busy or self.updating:return
        if action=='disarm':self.stop()
        self.control_busy=True;client=self.client
        def worker():
            try:
                info=client.request(action)
                self.events.put(('control_done',(client,info['armed'],None,info.get('state_revision',0))))
            except Exception as error:self.events.put(('control_done',(client,None,diagnostic(error),-1)))
        threading.Thread(target=worker,daemon=True).start()

    def disconnect(self):
        self.connect_cancel.set();self.stop()
        client,tunnel=self.client,self.tunnel
        self.client=self.tunnel=None;self.receiver_armed=None;self.control_busy=False;self.state_revision=-1
        self.active_config=None
        self.health.clear();self.network_toggle.set(False);self.receiver_toggle.set(None,enabled=False)
        self.transfer_speed=0;self.render_connection();self.status.set('Disconnected.');self.metrics.event('disconnected')
        if not client and not tunnel:return
        self.disconnecting=True;done=threading.Event();self.cleanup_done=done
        def worker():
            try:
                if client:
                    try:client.request('disconnect')
                    except Exception:pass
                if client and hasattr(client,'close'):client.close()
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
        except ValueError as error: messagebox.showerror('Input',diagnostic(error));return
        if text!=self.text.get('1.0','end-1c'):
            self.text.delete('1.0','end');self.text.insert('1.0',text)
        try:save_preferences(config)
        except OSError as error:messagebox.showerror('Preferences',diagnostic(error));return
        self.config=config
        self.prepare_progress(text)
        self.playback=Playback();self.running=True;self.text.configure(state='disabled')
        client=self.client;playback=self.playback
        def worker():
            result='Stopped'
            try:
                transmit(client,text,config,playback,lambda text:self.events.put(('status',text)),lambda kind,start,end:self.events.put(('progress',(kind,start,end))),on_transfer=lambda stats:self.events.put(('transfer',(client,stats))))
                result='Stopped' if playback.stopped.is_set() else 'Completed'
            except Exception as error: result=diagnostic(error)
            self.events.put(('done',result))
        threading.Thread(target=worker,daemon=True).start()

    def pause(self):
        if self.running:
            self.playback.paused.set();self.status.set('Paused — Start / Resume continues at next character')
    def stop(self):
        self.playback.stopped.set()
        client=self.client
        if client and {'paced_batch_v1','humanised_batch_v2'}.intersection(getattr(client,'features',())):
            def cancel():
                try:client.cancel_session()
                except Exception:pass  # Never replay an uncertain operation.
            threading.Thread(target=cancel,daemon=True).start()

    def monitor(self):
        previous=None;last_bytes=0;last_time=time.monotonic();sampler=TransferRates()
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
                if client is not previous: last_bytes=byte_count;last_time=now;previous=client;sampler=TransferRates()
                speed=max(0,byte_count-last_bytes)/max(.001,now-last_time)
                last_bytes=byte_count;last_time=now
                config=self.active_config
                if config:
                    self.events.put(('heartbeat',(client,now,{**info,'rate':speed,'rates':sampler.sample(info.get('transfer',{}),now)})))
            except Exception as error: self.events.put(('lost',(client,diagnostic(error))))

    def poll(self):
        previous_arm=self.receiver_armed
        if self.closing:return
        for action,button in self.edit_buttons.items():
            disabled=self.running and action not in ('copy','select_all')
            if button.instate(['disabled'])!=disabled:button.state(['disabled'] if disabled else ['!disabled'])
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
                    self.updating=False;value=diagnostic(value,'GK-UPDATE-1008') if kind=='update_error' else value;self.status.set(value)
                    (messagebox.showinfo if kind=='update_done' else messagebox.showerror)('Update',value)
                elif kind=='confirm':
                    host,fingerprint,done,answer=value
                    answer.append(messagebox.askyesno('Verify SSH host',f'{host}\n{fingerprint}\nCompare this fingerprint with the receiver machine. Trust this host?'))
                    done.set()
                elif kind=='connected':
                    self.tunnel,self.client,self.active_config=value;self.connecting=False
                    if self.connect_cancel.is_set(): self.disconnect();continue
                    self.health.seen(time.monotonic())
                    self.transferred=TransferStats().snapshot();self.transfer_speed=0;self.transfer_rates=None;self.receiver_version=None;self.render_connection()
                    self.status.set('Connected. Arm receiver, focus destination, then Start.');self.metrics.event('connected')
                elif kind=='connect_error': self.connecting=False;self.status.set(diagnostic(value))
                elif kind=='disconnected':self.disconnecting=False
                elif kind=='control_done':
                    if value[0] is self.client:
                        self.control_busy=False
                        if value[2]:self.status.set(diagnostic(value[2]))
                        elif value[3]>=self.state_revision:self.state_revision=value[3];self.receiver_armed=value[1];self.status.set('Receiver armed' if value[1] else 'Receiver manually disarmed')
                elif kind=='receiver_state':
                    if value[0] is self.client and value[2]>=self.state_revision:
                        self.state_revision=value[2];self.receiver_armed=value[1]
                elif kind=='connection':
                    if value[0] is self.client: self.connection.set(value[1])
                elif kind=='transfer':
                    if value[0] is self.client:
                        self.update_transfer(value[1]);self.render_connection()
                elif kind=='heartbeat':
                    client,received,info=value
                    if client is not None and client is self.client:
                        if time.monotonic()-received>=STATUS_TIMEOUT_SECONDS:
                            self.disconnect();self.status.set(diagnostic('Connection timed out'))
                        else:
                            self.health.seen(received);self.update_transfer(info.get('transfer'))
                            self.transfer_speed=info.get('rate',0);self.transfer_rates=info.get('rates');self.receiver_version=info.get('version','?');self.render_connection(info.get('port'))
                            revision=info.get('state_revision',0)
                            if revision>=self.state_revision:
                                self.state_revision=revision;self.receiver_armed=info['armed']
                elif kind=='lost':
                    if value[0] is self.client: self.disconnect();self.status.set(diagnostic(value[1]))
                elif kind=='done':
                    self.running=False;self.text.configure(state='normal');self.status.set(value if value in ('Completed','Stopped') else diagnostic(value))
                    if value=='Completed':self.metrics.event('typing_complete')
                elif kind=='status' and not self.playback.paused.is_set(): self.status.set(value)
        except queue.Empty: pass
        now=time.monotonic()
        if self.client and self.health.last_seen is not None and not self.health.fresh(now):
            self.disconnect();self.status.set(diagnostic('Connection timed out'))
        if self.tray and now-self.last_tray_check>=HEARTBEAT_SECONDS:
            self.last_tray_check=now;self.tray.check(self.root)
        self.network_toggle.set(bool(self.client),enabled=not (self.connecting or self.disconnecting or self.updating))
        self.receiver_toggle.set(self.receiver_armed if self.client else None,enabled=bool(self.client) and self.receiver_armed is not None and not self.control_busy and not self.running and not self.updating)
        for button,enabled in [(self.start_button,bool(self.client) and not self.updating and (not self.running or not self.playback.stopped.is_set())),(self.pause_button,self.running and not self.playback.paused.is_set()),(self.stop_button,self.running)]:
            if button.instate(['disabled'])==bool(enabled):button.state(['!disabled'] if enabled else ['disabled'])
        if self.receiver_armed is not None and self.receiver_armed!=previous_arm:self.metrics.event('armed' if self.receiver_armed else 'disarmed')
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
        root=tk.Tk();root.withdraw();Sender(root,events=events,instance=instance,tray_enabled=True);__import__('launch').show(root);root.mainloop()
    finally:instance.close()

if __name__=='__main__':main()
