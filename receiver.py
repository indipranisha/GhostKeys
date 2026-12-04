#!/usr/bin/env python3
"""Locally armed, authenticated keyboard receiver behind a loopback SSH tunnel."""
import argparse
import hmac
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
from ui import theme, header, card, about, bind_clipboard, ConnectionLight, StatusTag, Button, show_window
from network import machine_info, details, transfer_details
from receiver_settings import Listener, load as load_preferences, validate as validate_preferences, config_path as preferences_path
from common import normalize, LEASE_SECONDS, HEARTBEAT_SECONDS, TransferStats
APP_VERSION=Path(__file__).with_name("VERSION").read_text().strip()

def pairing_payload(ip,username,token):
    ipaddress.IPv4Address(ip)
    if not username or len(username)>128 or not token or len(token)>256:raise ValueError('Pairing details are incomplete')
    return json.dumps({'type':'ghostkeys-ssh','version':1,'ip':ip,'username':username,'token':token},separators=(',',':'))

class Gate:
    def __init__(self,backend):
        self.backend=backend;self.lock=threading.RLock()
        self.owner=None;self.peer={};self.last_seen=0;self.bytes=0;self.maintenance=False;self.online=True
        self.auto_disarm_seconds=0;self.last_input=time.monotonic()
        self.state_revision=0;self.armed=False;self.transfer=TransferStats();self.token=None;self.end_session()
    def disarm(self):
        with self.lock:
            if self.armed:self.state_revision+=1
            self.armed=False;self.session=None;self.pid=None
    stop=disarm  # Compatibility for callers; protocol /stop only ends the session.
    def end_session(self):
        with self.lock: self.session=None;self.pid=None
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
            self.backend.check();self.pid=self.backend.focus();self.session=secrets.token_hex(16)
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
        def log_message(self,*args): pass
        def do_POST(self):
            self.connection.settimeout(3)
            status,reply=200,{}
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0 < size <= 4096: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('Expected object')
                with gate.lock:
                    if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+gate.token): raise ValueError('Invalid token')
                    if self.path=='/connect': gate.connect(data.get('client_id'),data.get('peer',{}))
                    else:
                        gate.touch(data.get('client_id'))
                        if self.path=='/heartbeat': pass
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
                        reply={**self.server.info,'port':self.server.server_port,'bytes':gate.bytes,'armed':gate.armed,'online':gate.online,'state_revision':gate.state_revision,'version':APP_VERSION,'features':['persistent_arming_v2','corrected_key','remote_arm','transfer_stats_v1']}
                        reply['ip']=gate.peer.get('receiver_host') or self.server.info.get('ip','—')
                    reply['transfer']=gate.transfer.snapshot()
            except Exception as error: status,reply=400,{'error':str(error)}
            body=json.dumps(reply).encode()
            self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers()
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
    theme(root);root.minsize(780,350);root.geometry('800x350')
    state_card=ttk.Frame(root,style='Card.TFrame',padding=10);state_card.pack(fill='x',padx=16,pady=(0,8))
    connection=tk.StringVar(value=details(None,listener.server.info.get('ip'),'—',listener.port,preferences['ssh_port'])+'\n'+transfer_details(gate.transfer.snapshot()))
    indicators=ttk.Frame(state_card,style='Card.TFrame');indicators.pack(side='left')
    ssh_light=ConnectionLight(indicators);ssh_light.pack(side='left',padx=(0,10))
    state_label=StatusTag(indicators);state_label.receiver(False);state_label.pack(side='left')
    actions=ttk.Frame(state_card,style='Card.TFrame');actions.pack(side='right')
    arm_button=Button(actions,text='Arm receiver',style='Primary.TButton',command=gate.arm);arm_button.pack(side='left',padx=(0,8))
    disarm_button=Button(actions,text='Disarm',style='Danger.TButton',command=gate.disarm);disarm_button.pack(side='left')
    disconnect_button=Button(actions,text='Disconnect',command=gate.disconnect);disconnect_button.pack(side='left',padx=(8,0))
    Button(actions,text='Emergency stop',style='Danger.TButton',command=gate.disarm).pack(side='left',padx=(8,0))
    token_card=card(root,'Receiver token · share privately');token_card.pack(fill='x',padx=16,pady=(0,8))
    token_row=ttk.Frame(token_card,style='Card.TFrame');token_row.pack(fill='x')
    token_value=tk.StringVar(value=token)
    entry=ttk.Entry(token_row,textvariable=token_value,state='readonly',show='•');entry.pack(side='left',fill='x',expand=True,padx=(0,10));bind_clipboard(entry)
    def reveal_token(show):entry.configure(show='' if show else '•')
    entry.bind('<Enter>',lambda event:reveal_token(True));entry.bind('<Leave>',lambda event:reveal_token(False))
    reveal_button=Button(token_row,text='Show',tooltip='Reveal token',command=lambda:reveal_token(entry.cget('show')!=''))
    reveal_button.pack(side='left',padx=(0,6))
    notice=tk.StringVar(value='Arming persists until Disarm or Quit.')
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
            payload=pairing_payload(listener.server.info.get('ip'),preferences['ssh_username'],token_value.get())
            picture=qrcode.make(payload).resize((320,320))
            if qr_window and qr_window.winfo_exists():qr_window.destroy()
            window=tk.Toplevel(root);qr_window=window;window.title('Pair Android sender');window.transient(root)
            window.image=ImageTk.PhotoImage(picture)
            ttk.Label(window,image=window.image).pack(padx=18,pady=(18,8))
            ttk.Label(window,text='Contains receiver IP, SSH username and token. Keep this code private.',wraplength=320).pack(padx=18,pady=(0,12))
            Button(window,text='Close',command=window.destroy).pack(pady=(0,18))
        except (ValueError,ImportError) as error:messagebox.showerror('Pairing QR',str(error),parent=root)
    Button(token_row,text='QR',tooltip='Show pairing QR code',command=show_qr).pack(side='left',padx=(6,0))
    network=ttk.Frame(root,style='Card.TFrame',padding=10);network.pack(fill='x',padx=16,pady=(0,8))
    ttk.Label(network,textvariable=connection,style='Muted.TLabel',wraplength=650,justify='left').pack(anchor='w')
    sender_summary=tk.StringVar(value='Sender: none connected')
    ttk.Label(network,textvariable=sender_summary,style='Muted.TLabel',wraplength=650,justify='left').pack(anchor='w')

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
        dialog=tk.Toplevel(root);dialog.title('Receiver settings');dialog.transient(root);dialog.resizable(False,False)
        panel=ttk.Frame(dialog,style='Card.TFrame',padding=16);panel.pack(fill='both',expand=True)
        ttk.Label(panel,text='Receiver ports',style='Heading.TLabel').grid(row=0,columnspan=2,sticky='w',pady=(0,10))
        fields={}
        for row,(key,label) in enumerate([('receiver_port','Receiver Port'),('ssh_port','SSH Port'),('auto_disarm_minutes','Auto-disarm idle (min; 0 = off)')],1):
            ttk.Label(panel,text=label).grid(row=row,column=0,sticky='w',padx=(0,14),pady=6)
            fields[key]=tk.StringVar(value=str(preferences[key]))
            entry=ttk.Entry(panel,textvariable=fields[key],width=12);entry.grid(row=row,column=1);bind_clipboard(entry)
        ttk.Label(panel,text='SSH username for QR pairing').grid(row=4,column=0,sticky='w',padx=(0,14),pady=6)
        fields['ssh_username']=tk.StringVar(value=preferences['ssh_username'])
        ssh_name=ttk.Entry(panel,textvariable=fields['ssh_username'],width=20);ssh_name.grid(row=4,column=1);bind_clipboard(ssh_name)
        ttk.Label(panel,text='Receiver Port applies immediately. Update the sender to match.\nSSH Port and username describe the existing OS SSH service; they do not change it.',style='Muted.TLabel',wraplength=410).grid(row=5,columnspan=2,sticky='w',pady=12)
        def apply():
            with gate.lock:
                gate.expire()
                busy=bool(gate.armed or gate.owner or updating)
                if not busy:gate.maintenance=True
            if busy:
                messagebox.showinfo('Receiver settings','Disconnect and manually disarm before changing ports.',parent=dialog);return
            try:
                values=validate_preferences({key:value.get() for key,value in fields.items()})
                listener.apply(values)
                preferences.update(values)
                gate.auto_disarm_seconds=values['auto_disarm_minutes']*60
                connection.set(details(None,listener.server.info.get('ip'),'—',listener.port,preferences['ssh_port'])+'\n'+transfer_details(gate.transfer.snapshot()))
                dialog.destroy()
            except (OSError,ValueError) as error:messagebox.showerror('Receiver settings',str(error),parent=dialog)
            finally:gate.maintenance=False
        buttons=ttk.Frame(panel,style='Card.TFrame');buttons.grid(row=6,columnspan=2,sticky='e')
        Button(buttons,text='Cancel',command=dialog.destroy).pack(side='left',padx=6)
        Button(buttons,text='Save',style='Primary.TButton',command=apply).pack(side='left')
        dialog.grab_set()
    first=root.winfo_children()[0]
    header(root,'Receiver  /  Keyboard input',[('Settings',settings_dialog),('About',lambda:about(root,update)),('Quit receiver',close)])
    root.winfo_children()[-1].pack_configure(before=first)
    root.update_idletasks()
    compact_height=max(350,root.winfo_reqheight())
    root.minsize(780,compact_height);root.geometry(f'800x{compact_height}')
    last_bytes=0;last_time=time.monotonic()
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

            state_label.receiver(gate.armed)
            ssh_light.set(bool(gate.owner))
            arm_button.state(['disabled'] if gate.armed or updating else ['!disabled'])
            disarm_button.state(['!disabled'] if gate.armed and not updating else ['disabled'])
            disconnect_button.state(['!disabled'] if gate.owner and not updating else ['disabled'])
            refresh_button.state(['disabled'] if updating else ['!disabled'])
            now=time.monotonic()
            if not updating and now-last_time>=HEARTBEAT_SECONDS:
                totals=gate.transfer.snapshot()
                speed=max(0,totals['bytes']-last_bytes)/(now-last_time);last_bytes=totals['bytes'];last_time=now
                peer=gate.peer
                reported=', '.join(filter(None,(peer.get('sender_os'),peer.get('sender_version'),peer.get('sender_device'))))
                sender_summary.set(('Sender (reported): '+(reported or 'unknown') if gate.owner else 'Sender: none connected')+
                    (f'  ·  Target: {gate.pid}' if gate.session and gate.pid else ''))
                receiver_ip=peer.get('receiver_host') or listener.server.info.get('ip','—')
                connection.set(details(peer.get('ip'),receiver_ip,peer.get('local_port','—'),listener.port,peer.get('ssh_port',preferences['ssh_port']))+'\n'+transfer_details(totals,speed if gate.owner else 0))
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
