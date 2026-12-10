#!/usr/bin/env python3
"""Locally armed, authenticated keyboard receiver behind a loopback SSH tunnel."""
import argparse
import hmac
import math
import json
import os
import secrets
import socket
import threading
import time
import tkinter as tk
import string
import re
import ipaddress
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from tkinter import ttk
from usage_metrics import UsageMetrics,privacy_dialog
from app_support import help_dialog,bind_shortcuts,profile_dialog,diagnostic
from ui import SelectableDetails, theme, header, card, about, bind_clipboard, Button, StatusToggle, show_window
from button_icons import image as button_image
from network import machine_info, details, transfer_details, pairing_ipv4
from receiver_settings import Listener, load as load_preferences, validate as validate_preferences, config_path as preferences_path
from batch_playback import BatchPlayer, FEATURE as BATCH_FEATURE
from common import TransferRates, normalize, LEASE_SECONDS, HEARTBEAT_SECONDS, TransferStats
APP_VERSION=Path(__file__).with_name("VERSION").read_text().strip()

def pairing_payload(ip,username,token):
    ip=pairing_ipv4(ip)
    if not username or len(username)>128 or not token or len(token)>256:raise ValueError('Pairing details are incomplete')
    return json.dumps({'type':'ghostkeys-ssh','version':1,'ip':ip,'username':username,'token':token},separators=(',',':'))

class Gate:
    def __init__(self,backend):
        self.backend=backend;self.lock=threading.RLock()
        self.owner=None;self.peer={};self.last_seen=0;self.bytes=0;self.maintenance=False;self.online=True
        self.auto_disarm_seconds=0;self.last_input=time.monotonic()
        self.state_revision=0;self.armed=False;self.transfer=TransferStats();self.token=None;self.batch_player=BatchPlayer(self);self.end_session()
    def disarm(self):
        with self.lock:
            if self.armed:self.state_revision+=1
            self.armed=False;self.end_session()
    stop=disarm  # Compatibility for callers; protocol /stop only ends the session.
    def end_session(self):
        with self.lock:
            self.batch_player.cancel()
            self.session=None;self.pid=None;self.batch_cursor=0;self.batch_busy=False
    def expire(self):
        with self.lock:
            if self.owner and time.monotonic()-self.last_seen > LEASE_SECONDS:
                self.disconnect()
            if self.armed and not self.session and self.auto_disarm_seconds and time.monotonic()-self.last_input>=self.auto_disarm_seconds:
                self.disarm()
    def disconnect(self):
        with self.lock:
            self.end_session();self.owner=None;self.peer={}
    def rotate_token(self,persist):
        with self.lock:
            token=secrets.token_urlsafe(32)
            persist(token)  # A failed write must leave the previous token/session usable.
            self.token=token;self.disconnect()
            return token
    def touch(self,owner):
        self.expire()
        if not self.online:raise ValueError('Receiver has quit')
        if not owner or owner != self.owner: raise ValueError('Sender disconnected; reconnect to continue')
        self.last_seen=time.monotonic()
    def connect(self,owner,peer):
        with self.lock:
            if not self.online:raise ValueError('Receiver has quit')
            if self.maintenance: raise ValueError('Receiver is updating; reconnect after restart')
            self.expire()
            if not isinstance(owner,str) or not 16 <= len(owner) <= 128: raise ValueError('Invalid sender identity')
            if self.owner and owner != self.owner: raise ValueError('Another sender is connected')
            if not isinstance(peer,dict): raise ValueError('Invalid peer metadata')
            if owner!=self.owner:self.transfer=TransferStats()
            self.peer={key:str(peer.get(key,''))[:160] for key in ('ip','ssh_port','local_port','receiver_host')}
            for key in ('sender_os','sender_version','sender_device'):
                value=peer.get(key,'')
                self.peer[key]=re.sub(r'[^\w .()/-]','',value)[:80] if isinstance(value,str) else ''
            self.owner=owner;self.last_seen=time.monotonic()
    def arm(self):
        with self.lock:
            if self.online and not self.maintenance and not self.armed:self.armed=True;self.state_revision+=1;self.last_input=time.monotonic()
    def shutdown(self):
        with self.lock:
            self.online=False;self.disarm();self.owner=None;self.peer={}
    def begin(self):
        with self.lock:
            if not self.armed: raise ValueError('Receiver is Disarmed. Click Arm receiver to accept input.')
            if self.session: raise ValueError('A typing session is already active. Stop or disconnect the sender before starting again.')
            self.backend.check();self.pid=self.backend.focus();self.batch_player.begin();self.session=secrets.token_hex(16)
            return self.session
    def _verify_focus(self):
        self.backend.check()
        if not self.pid or self.backend.focus()!=self.pid:
            self.end_session()
            raise ValueError('Typing stopped: destination focus changed. Confirm the target and start a new send.')
    def key(self,session,char,*,record=True):
        with self.lock:
            if not self.armed or not self.session or session != self.session: raise ValueError('Session ended; start a new send')
            if not isinstance(char,str) or len(char)!=1 or normalize(char)!=char: raise ValueError('Expected one supported character')
            self._verify_focus();self.backend.emit(char);self.bytes+=len(char.encode())
            self.last_input=time.monotonic()
            if record:self.transfer.add(char)

    def batch(self, owner, session, index, text, wpm, authorization=None):
        """One bounded, ordered operation; never replay a partially applied batch."""
        if (type(index) is not int or not isinstance(text,str) or not 1 <= len(text) <= 16
                or normalize(text)!=text or isinstance(wpm,bool) or not isinstance(wpm,(int,float))
                or not math.isfinite(wpm) or not 240 <= wpm <= 800
                or (len(text)-1)*60/(5*wpm) > .25):
            raise ValueError('Invalid paced batch')
        with self.lock:
            if authorization is not None and not hmac.compare_digest(authorization,'Bearer '+self.token):raise ValueError('Invalid token')
            self.touch(owner)
            if not self.session or session!=self.session or index!=self.batch_cursor or self.batch_busy:
                raise ValueError('Invalid batch cursor or session; do not replay')
            self.batch_busy=True
        applied=0;error=None;started=time.perf_counter();deadline=started
        try:
            for char in text:
                delay=deadline-time.perf_counter()
                if delay>0:time.sleep(delay)
                with self.lock:
                    self.touch(owner)
                    if time.perf_counter()-started>.75:raise ValueError('Batch deadline exceeded')
                    self.key(session,char)
                    # Pace from completed emission so a slow focus/backend call
                    # cannot compress the following key interval.
                    emitted=time.perf_counter()
                    applied+=1;self.batch_cursor+=1
                deadline=emitted+60/(5*wpm)
        except Exception as failure:
            error=str(failure)
        finally:
            with self.lock:
                # A new session must never inherit a previous operation's cursor.
                if self.session==session:self.batch_busy=False
                result={'index':index,'applied':applied,'next_index':index+applied,
                        'complete':applied==len(text),'transfer':self.transfer.snapshot()}
                if error:result['error']=error
        return result

    def corrected_key(self,session,char,wrong):
        with self.lock:
            if not isinstance(char,str) or char not in string.ascii_letters or len(char)!=1 or not isinstance(wrong,str) or len(wrong)!=1 or wrong not in string.ascii_letters or wrong==char:
                raise ValueError('Correction requires two different ASCII letters')
            # One acknowledged operation: pause/stop can only interrupt between complete corrections.
            self.key(session,wrong,record=False)
            time.sleep(.08)
            self._verify_focus();self.backend.emit('\b');self.bytes+=1
            time.sleep(.06)
            self.key(session,char,record=False);self.transfer.add(char)

def handler(gate,token):
    gate.token=token
    class Handler(BaseHTTPRequestHandler):
        protocol_version="HTTP/1.1"
        def setup(self):
            super().setup()
            self.connection.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        def log_message(self,*args): pass
        def do_POST(self):
            self.connection.settimeout(3)
            status,reply=200,{}
            try:
                if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length',[]))!=1:
                    raise ValueError('Invalid request framing')
                size=int(self.headers.get('Content-Length','0'))
                if not 0 < size <= 4096: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('Expected object')
                with gate.lock:
                    if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+gate.token): raise ValueError('Invalid token')
                if self.path=='/batch':
                    reply=gate.batch(data.get('client_id'),data.get('session'),data.get('index'),data.get('text'),data.get('wpm'),self.headers.get('Authorization',''))
                else:
                    with gate.lock:
                        if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+gate.token):raise ValueError('Invalid token')
                        if self.path in ('/key','/corrected_key') and gate.batch_busy:raise ValueError('Batch already active')
                        if self.path=='/connect': gate.connect(data.get('client_id'),data.get('peer',{}))
                        else:
                            gate.touch(data.get('client_id'))
                            if self.path=='/batch_submit':
                                reply=gate.batch_player.submit(data.get('session'),data.get('index'),data.get('text'),data.get('options'),data.get('final'))
                            elif self.path=='/batch_status':
                                reply=gate.batch_player.snapshot(data.get('session'),data.get('id'))
                            elif self.path=='/batch_control':
                                reply=gate.batch_player.control(data.get('session'),data.get('paused'))
                            elif self.path=='/heartbeat': pass
                            elif self.path=='/arm':
                                gate.arm();reply={'armed':gate.armed,'state_revision':gate.state_revision}
                            elif self.path=='/disarm':
                                gate.disarm();reply={'armed':gate.armed,'state_revision':gate.state_revision}
                            elif self.path=='/begin': reply={'session':gate.begin()}
                            elif self.path=='/corrected_key': gate.corrected_key(data.get('session'),data.get('char'),data.get('wrong'))
                            elif self.path=='/key': gate.key(data.get('session'),data.get('char'))
                            elif self.path=='/stop':
                                if data.get('session') != gate.session: raise ValueError('Invalid session')
                                gate.end_session()
                            elif self.path=='/disconnect': gate.disconnect()
                            else: raise ValueError('Unknown operation')
                        if self.path in ('/connect','/heartbeat'):
                            reply={**self.server.info,'port':self.server.server_port,'bytes':gate.bytes,'armed':gate.armed,'online':gate.online,'state_revision':gate.state_revision,'version':APP_VERSION,'features':['persistent_arming_v2','corrected_key','remote_arm','transfer_stats_v1','paced_batch_v1',BATCH_FEATURE,'batch_128_v1']}
                            reply['ip']=gate.peer.get('receiver_host') or self.server.info.get('ip','—')
                        reply['transfer']=gate.transfer.snapshot()
            except Exception as error:
                self.close_connection=True
                status,reply=400,{'error':diagnostic(error),'code':diagnostic(error).split(' ·')[0]}
            body=json.dumps(reply).encode()
            self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)))
            if self.close_connection:self.send_header('Connection','close')
            self.end_headers()
            try: self.wfile.write(body)
            except OSError: pass
    return Handler

def token_path():
    directory=Path(os.environ.get('APPDATA',Path.home()/'.config'))/'ssh-hid-keyboard'
    directory.mkdir(parents=True,exist_ok=True)
    return directory/'receiver-token'

def save_token(token,path=None):
    import tempfile
    path=Path(path or token_path());path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.receiver-token-',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as file:
            file.write(token+'\n');file.flush();os.fsync(file.fileno())
        os.chmod(name,0o600);os.replace(name,path)
    finally:
        Path(name).unlink(missing_ok=True)

def load_token():
    path=token_path()
    try:
        token=path.read_text().strip()
        if len(token)>=32: return token
    except FileNotFoundError: pass
    token=secrets.token_urlsafe(32)
    save_token(token,path)
    return token

def run_receiver(commands,instance):
    from backend import Backend
    from tray import Tray
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=None);args=parser.parse_args()
    preferences=load_preferences()
    port=preferences['receiver_port'] if args.port is None else args.port
    backend=Backend();gate=Gate(backend);gate.auto_disarm_seconds=preferences['auto_disarm_minutes']*60;token=load_token()
    try: listener=Listener(port,handler(gate,token),machine_info())
    except OSError as error:
        from tkinter import messagebox
        dialog=tk.Tk();dialog.withdraw()
        messagebox.showerror('Receiver already running or port unavailable',f'Port {port} could not be opened. Check the existing receiver in the tray.\n{error}')
        dialog.destroy();return
    preferences['receiver_port']=listener.port
    root=tk.Tk();root.withdraw();version=APP_VERSION
    root.title(f'GhostKeys {version} — Receiver')
    theme(root);root._ghostkeys_role='receiver';root.minsize(780,350);root.geometry('800x350')
    state_card=ttk.Frame(root,style='Card.TFrame',padding=10);state_card.pack(fill='x',padx=16,pady=(0,8))
    connection=tk.StringVar(value=details(None,listener.server.info.get('ip'),'—',listener.port,preferences['ssh_port'])+'\n'+transfer_details(gate.transfer.snapshot()))
    indicators=ttk.Frame(state_card,style='Card.TFrame');indicators.pack(fill='x')
    indicators.columnconfigure(0,weight=1,uniform='status');indicators.columnconfigure(1,weight=1,uniform='status')
    network_toggle=StatusToggle(indicators,'Network',lambda:gate.disconnect() if not updating else None)
    network_toggle.grid(row=0,column=0,sticky='ew',padx=(0,5))
    receiver_toggle=StatusToggle(indicators,'Receiver',lambda:(gate.disarm() if gate.armed else gate.arm()) if not updating else None)
    receiver_toggle.grid(row=0,column=1,sticky='ew',padx=(5,0))
    token_card=card(root,'Receiver token · share privately');token_card.pack(fill='x',padx=16,pady=(0,8))
    token_row=ttk.Frame(token_card,style='Card.TFrame');token_row.pack(fill='x')
    token_value=tk.StringVar(value=token)
    entry=ttk.Entry(token_row,textvariable=token_value,state='readonly',show='•');entry.pack(side='left',fill='x',expand=True,padx=(0,10));bind_clipboard(entry)
    def reveal_token(show):
        entry.configure(show='' if show else '•')
        reveal_button.configure(image=button_image(token_row,'eye_off' if show else 'eye'))
    entry.bind('<Enter>',lambda event:reveal_token(True));entry.bind('<Leave>',lambda event:reveal_token(False))
    reveal_button=Button(token_row,text='',icon='eye',tooltip='Show or hide token',style='Icon.TButton',command=lambda:reveal_token(entry.cget('show')!=''))
    reveal_button.pack(side='left',padx=(0,6))
    notice=tk.StringVar(value='Arming persists until you click Receiver: Armed or Quit.')
    qr_window=None
    def copy_token():
        try:
            root.clipboard_clear();root.clipboard_append(token_value.get());notice.set('Token copied.')
        except tk.TclError:notice.set('Select and copy the token manually; clipboard unavailable.')
    def refresh_token():
        nonlocal qr_window
        if updating:return
        try:
            token_value.set(gate.rotate_token(save_token));notice.set('Token refreshed. Share it privately and reconnect the sender.')
            if qr_window and qr_window.winfo_exists():qr_window.destroy();qr_window=None
        except OSError:notice.set('Token could not be saved; previous token and connection retained.')
    Button(token_row,text='',icon='copy',tooltip='Copy token',style='Icon.TButton',command=copy_token).pack(side='left',padx=(0,6))
    refresh_button=Button(token_row,text='',icon='update',tooltip='Refresh token',style='Icon.TButton',command=refresh_token);refresh_button.pack(side='left')
    def show_qr():
        nonlocal qr_window
        from tkinter import messagebox
        try:
            import qrcode
            from PIL import ImageTk
            listener.server.info.update(machine_info())
            payload=pairing_payload(preferences.get('pairing_ip') or listener.server.info.get('ip'),preferences['ssh_username'],token_value.get())
            picture=qrcode.make(payload).resize((320,320))
            if qr_window and qr_window.winfo_exists():qr_window.destroy()
            window=tk.Toplevel(root);qr_window=window;window.title('Pair Android sender');window.transient(root)
            window.image=ImageTk.PhotoImage(picture)
            ttk.Label(window,image=window.image).pack(padx=18,pady=(18,8))
            ttk.Label(window,text='Contains receiver IP, SSH username and token. Keep this code private.',wraplength=320).pack(padx=18,pady=(0,12))
            Button(window,text='Close',command=window.destroy).pack(pady=(0,18))
        except (ValueError,ImportError) as error:messagebox.showerror('Pairing QR',str(error),parent=root)
    Button(token_row,text='',icon='qr',tooltip='Show pairing QR code',style='Icon.TButton',command=show_qr).pack(side='left',padx=(6,0))
    network=ttk.Frame(root,style='Card.TFrame',padding=(10,6));network.pack(fill='x',padx=16,pady=(0,8))
    Button(network,text='',icon='copy',tooltip='Copy complete connection details or status',command=lambda:(root.clipboard_clear(),root.clipboard_append(connection.get()))).pack(side='right',anchor='n')
    SelectableDetails(network,connection).pack(fill='x',expand=True)
    sender_summary=tk.StringVar(value='Sender: none connected')
    SelectableDetails(network,sender_summary,height=1).pack(fill='x')

    footer=ttk.Frame(root,padding=(16,0,16,12));footer.pack(side='bottom',fill='x')
    tray=Tray(commands,role='receiver')
    tray.start()
    def hide():
        tray.minimize(root)
    updating=False
    def update():
        nonlocal updating
        from tkinter import messagebox
        if updating: return
        with gate.lock:
            busy=bool(gate.owner or gate.armed)
            if not busy: gate.maintenance=True;updating=True
        if busy:
            messagebox.showinfo('Update','Disconnect the sender and disarm the receiver before updating.');return
        from updater import start
        start(Path(__file__).resolve().parent,commands)
    ttk.Label(footer,textvariable=notice,style='Subtitle.TLabel',wraplength=520).pack(side='left',padx=(0,10))
    Button(footer,text='Minimize to tray',command=hide).pack(side='right')
    if tray.error: ttk.Label(network,text=tray.error,style='Muted.TLabel',wraplength=700).pack(anchor='w')
    closing=False;poll_after=None
    def close():
        nonlocal closing,poll_after
        if updating:
            from tkinter import messagebox
            messagebox.showinfo('Update','Wait for the update to finish before quitting.');return
        closing=True;instance.begin_close()
        if poll_after:root.after_cancel(poll_after);poll_after=None
        gate.shutdown();tray.close();listener.close();root.destroy()
    def settings_dialog():
        from tkinter import messagebox
        existing=getattr(root,'_receiver_settings_dialog',None)
        if existing is not None and existing.winfo_exists():show_window(existing);return existing
        from ui import hide_native_dialog_controls
        dialog=tk.Toplevel(root);dialog.withdraw();dialog.title('Receiver settings');dialog.transient(root);dialog.resizable(False,False)
        root._receiver_settings_dialog=dialog
        panel=ttk.Frame(dialog,style='Card.TFrame',padding=16);panel.pack(fill='both',expand=True)
        ttk.Label(panel,text='Receiver settings',style='Heading.TLabel').grid(row=0,column=0,sticky='w',pady=(0,10))
        Button(panel,text='',icon='cancel',icon_size=14,padding=(8,4),tooltip='Cancel settings',command=dialog.destroy).grid(row=0,column=1,sticky='e',pady=(0,10))
        fields={}
        for row,(key,label) in enumerate([('receiver_port','Receiver Port'),('ssh_port','SSH Port'),('auto_disarm_minutes','Auto-disarm idle (min; 0 = off)')],1):
            ttk.Label(panel,text=label).grid(row=row,column=0,sticky='w',padx=(0,14),pady=6)
            fields[key]=tk.StringVar(value=str(preferences[key]))
            entry=ttk.Entry(panel,textvariable=fields[key],width=12);entry.grid(row=row,column=1);bind_clipboard(entry)
        ttk.Label(panel,text='SSH username for QR pairing').grid(row=4,column=0,sticky='w',padx=(0,14),pady=6)
        fields['ssh_username']=tk.StringVar(value=preferences['ssh_username'])
        ssh_name=ttk.Entry(panel,textvariable=fields['ssh_username'],width=20);ssh_name.grid(row=4,column=1);bind_clipboard(ssh_name)
        ttk.Label(panel,text='QR pairing IPv4 (optional)').grid(row=5,column=0,sticky='w',padx=(0,14),pady=6)
        fields['pairing_ip']=tk.StringVar(value=preferences.get('pairing_ip',''))
        pairing_entry=ttk.Entry(panel,textvariable=fields['pairing_ip'],width=20);pairing_entry.grid(row=5,column=1);bind_clipboard(pairing_entry)
        ttk.Label(panel,text='Receiver Port applies immediately. Update the sender to match.\nSSH Port and username describe the existing OS SSH service; they do not change it.',style='Muted.TLabel',wraplength=410).grid(row=6,columnspan=2,sticky='w',pady=12)
        def apply():
            with gate.lock:
                gate.expire()
                busy=bool(gate.armed or gate.owner or updating)
                if not busy:gate.maintenance=True
            if busy:
                messagebox.showinfo('Receiver settings','Disconnect and manually disarm before changing ports.',parent=dialog);return
            try:
                values=validate_preferences({key:value.get() for key,value in fields.items()})
                new_token=fields['token'].get()
                if not re.fullmatch(r'[A-Za-z0-9_-]{32,256}',new_token):raise ValueError('Invalid receiver token')
                old_token=token_value.get()
                if new_token!=old_token:save_token(new_token)
                try:listener.apply(values)
                except Exception:
                    if new_token!=old_token:save_token(old_token)
                    raise
                if new_token!=old_token:
                    with gate.lock:gate.token=new_token
                    token_value.set(new_token)
                preferences.update(values)
                gate.auto_disarm_seconds=values['auto_disarm_minutes']*60
                connection.set(details(None,listener.server.info.get('ip'),'—',listener.port,preferences['ssh_port'])+'\n'+transfer_details(gate.transfer.snapshot()))
                dialog.destroy()
            except (OSError,ValueError) as error:messagebox.showerror('Receiver settings',diagnostic(error),parent=dialog)
            finally:gate.maintenance=False
        Button(panel,text='Privacy and metrics',command=lambda:privacy_dialog(dialog,metrics)).grid(row=8,columnspan=2,sticky='w',pady=8)
        fields['token']=tk.StringVar(value=token_value.get())
        Button(panel,text='Profiles',command=lambda:profile_dialog(dialog,'receiver',fields,('token',))).grid(row=7,column=0,sticky='w')
        buttons=ttk.Frame(panel,style='Card.TFrame');buttons.grid(row=7,column=1,sticky='e')
        Button(buttons,text='Save',style='Primary.TButton',command=apply).pack(side='left')
        dialog.bind('<Escape>',lambda e:(dialog.destroy(),'break')[1])
        hide_native_dialog_controls(dialog);show_window(dialog);dialog.grab_set()
        return dialog
    bind_shortcuts(root,{'Settings':settings_dialog,'About':lambda:about(root,update),
        'Help':lambda:help_dialog(root),'Quit':close,'Disconnect':gate.disconnect,'Arm':gate.arm,'Disarm':gate.disarm})
    metrics=UsageMetrics('receiver-windows');metrics.event('app_open')
    first=root.winfo_children()[0]
    header(root,f'Receiver | v{version}',[('Help',lambda:help_dialog(root)),('Settings',settings_dialog),('About',lambda:about(root,update)),('Quit',close)],logo_size=65)
    root.winfo_children()[-1].pack_configure(before=first)
    root.update_idletasks()
    compact_height=max(350,root.winfo_reqheight())
    root.minsize(780,compact_height);root.geometry(f'800x{compact_height}')
    last_bytes=0;last_time=time.monotonic();sampler=TransferRates()
    reported_state=[False,False]
    def poll():
        nonlocal last_bytes,last_time,updating,poll_after
        import queue
        try:
            while True:
                command=commands.get_nowait()
                if isinstance(command,tuple):
                    kind,value=command
                    if kind=='update_progress': connection.set(value)
                    elif kind in ('update_done','update_error'):
                        from tkinter import messagebox
                        updating=False;gate.maintenance=False
                        if kind=='update_error':value=diagnostic(value,'GK-UPDATE-1008')
                        (messagebox.showinfo if kind=='update_done' else messagebox.showerror)('Update',value)
                    continue
                if command=='show': show_window(root)
                elif command=='hide':hide()
                elif command=='menu':tray.popup(root)
                elif command=='disarm': gate.disarm()
                elif command=='quit':
                    close()
                    if closing: return
        except queue.Empty: pass
        with gate.lock:
            gate.expire()

            for index,current in enumerate((bool(gate.owner),gate.armed)):
                if current!=reported_state[index]:
                    metrics.event(('connected' if current else 'disconnected') if index==0 else ('armed' if current else 'disarmed'))
                    reported_state[index]=current
            network_toggle.set(bool(gate.owner),enabled=bool(gate.owner) and not updating)
            receiver_toggle.set(gate.armed,enabled=not updating)
            refresh_button.state(['disabled'] if updating else ['!disabled'])
            now=time.monotonic()
            if not updating and now-last_time>=HEARTBEAT_SECONDS:
                totals=gate.transfer.snapshot();rates=sampler.sample(totals,now)
                speed=max(0,totals['bytes']-last_bytes)/(now-last_time);last_bytes=totals['bytes'];last_time=now
                peer=gate.peer
                reported=', '.join(filter(None,(peer.get('sender_os'),peer.get('sender_version'),peer.get('sender_device'))))
                sender_summary.set(('Sender (reported): '+(reported or 'unknown') if gate.owner else 'Sender: none connected')+
                    (f'  ·  Target: {gate.pid}' if gate.session and gate.pid else ''))
                receiver_ip=peer.get('receiver_host') or listener.server.info.get('ip','—')
                connection.set(details(peer.get('ip'),receiver_ip,peer.get('local_port','—'),listener.port,peer.get('ssh_port',preferences['ssh_port']))+'\n'+transfer_details(totals,speed if gate.owner else 0,rates if gate.owner else None))
                tray.check(root)

        if not closing: poll_after=root.after(50,poll)
    root.protocol('WM_DELETE_WINDOW',hide)
    poll();__import__('launch').show(root);root.mainloop()

def main():
    from app_instance import Instance
    commands=__import__('queue').Queue();instance=Instance('receiver',lambda:commands.put('show'))
    try:
        if not instance.acquire():return
        run_receiver(commands,instance)
    finally:instance.close()

if __name__=='__main__':main()
