"""Opt-in, best-effort coded metrics. Never carries application text or credentials."""
import json,os,secrets,threading,time
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urlsplit

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,request,fp,code,message,headers,new_url):return None

COLLECTOR_ENDPOINT='https://ghostkeys.prateekdubey.in/telemetry/index.php'
EVENTS={'app_open','connected','disconnected','armed','disarmed','typing_complete','coded_failure'}
class UsageMetrics:
    def __init__(self,branch,directory=None,endpoint=COLLECTOR_ENDPOINT,send=None):
        self.branch=branch
        self.path=Path(directory or Path(os.environ.get('APPDATA',Path.home()/'.config'))/'ssh-hid-keyboard')/f'{branch}-metrics.json'
        self.endpoint=endpoint;self.send=send or self._post;self._lock=threading.Lock();self._pending=False;self._last=0
    def settings(self):
        try:
            value=json.loads(self.path.read_text())
            if value.get('consent') is True and isinstance(value.get('id'),str) and len(value['id'])==32:return value
        except (OSError,ValueError,TypeError):pass
        return {'consent':False}
    def consent(self,enabled):
        # A new opt-in always starts a new anonymous identity. Opt-out drops it.
        value={'consent':True,'id':secrets.token_hex(16)} if enabled else {'consent':False}
        self.path.parent.mkdir(parents=True,exist_ok=True);tmp=self.path.with_suffix('.tmp')
        fd=os.open(tmp,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w') as f:json.dump(value,f)
        os.chmod(tmp,0o600);os.replace(tmp,self.path)
    def event(self,name,code=None):
        try:
            if name not in EVENTS or not self.endpoint:return False
            url=urlsplit(self.endpoint)
            if url.scheme!='https' or not url.netloc or url.username or url.password or url.query or url.fragment:return False
            current=self.settings()
            if not current['consent']:return False
            if name=='coded_failure' and (not isinstance(code,str) or not __import__('re').fullmatch(r'GK-[A-Z]+-\d{4}',code)):return False
            with self._lock:
                now=time.monotonic()
                if self._pending or now-self._last<3:return False
                self._pending=True;self._last=now
            payload={'branch':self.branch,'id':current['id'],'event':name}
            if name=='coded_failure':payload['code']=code
            def worker():
                try:
                    # An opt-out before dispatch cancels this best-effort event.
                    if self.settings()==current:self.send(payload)
                except Exception:pass
                finally:
                    with self._lock:self._pending=False
            threading.Thread(target=worker,daemon=True,name='GhostKeys-metrics').start();return True
        except Exception:return False
    def _post(self,payload):
        request=Request(self.endpoint,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST')
        with build_opener(NoRedirect).open(request,timeout=1) as response:response.read(32)

def privacy_dialog(parent,metrics):
    import tkinter as tk
    from tkinter import ttk,messagebox
    from ui import ToggleSwitch,Button
    win=tk.Toplevel(parent);win.title('Privacy and usage metrics');win.transient(parent)
    panel=ttk.Frame(win,padding=16);panel.pack(fill='both',expand=True)
    enabled=tk.BooleanVar(value=metrics.settings()['consent'])
    ToggleSwitch(panel,text='Share optional usage metrics',variable=enabled).pack(anchor='w')
    ttk.Label(panel,text='Optional random identifiers, usage events and error codes are processed by the GhostKeys hosted collector and Google Analytics. Hosting processes normal connection metadata. No editor text, clipboard contents, login credentials, receiver tokens or destination addresses are included in events. Off by default. Offline events are dropped without interrupting typing. Read the full notice at https://ghostkeys.prateekdubey.in/privacy-apps.html. Save applies your choice; Cancel keeps it unchanged.',wraplength=440).pack(pady=12)
    def save():
        try:metrics.consent(enabled.get());win.destroy()
        except OSError:messagebox.showerror('Privacy','GK-STORE-1009 · Could not save your preference.',parent=win)
    Button(panel,text='Save',command=save).pack(side='right');Button(panel,text='Cancel',command=win.destroy).pack(side='right')
    win.bind('<Escape>',lambda e:(win.destroy(),'break')[1])
