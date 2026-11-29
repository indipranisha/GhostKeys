"""Single GUI instance per role; relaunch requests restore through local authenticated IPC."""
import atexit
import hmac
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import threading
import time
from urllib.request import Request,build_opener,ProxyHandler

def directory():return Path(os.environ.get('APPDATA',Path.home()/'.config'))/'ssh-hid-keyboard'

class Instance:
    def __init__(self,role,on_show,path=None):
        self.role,self.on_show=role,on_show
        self.path=Path(path or directory());self.profile=self.path/(role+'-instance.json')
        self.handle=self.server=None;self.closing=False
        self.token=secrets.token_urlsafe(32)
    def acquire(self):
        self.path.mkdir(parents=True,exist_ok=True)
        self.handle=(self.path/(self.role+'-instance.lock')).open('a+b')
        self.handle.seek(0,2)
        if self.handle.tell()==0:self.handle.write(b'0');self.handle.flush()
        self.handle.seek(0)
        for _ in range(50):
            try:
                self.handle.seek(0)
                if os.name=='nt':
                    import msvcrt
                    msvcrt.locking(self.handle.fileno(),msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(self.handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except OSError:
                if self.notify():self.handle.close();self.handle=None;return False
                time.sleep(.1)
        else:
            self.handle.close();self.handle=None
            raise RuntimeError('GhostKeys is already starting or not responding. Try opening it again shortly.')
        parent=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                self.connection.settimeout(1)
                if self.path!='/show' or not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+parent.token):
                    self.send_error(403);return
                if parent.closing:self.send_error(410);return
                parent.on_show();self.send_response(204);self.end_headers()
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.server.daemon_threads=True
        fd=os.open(self.profile,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
        with os.fdopen(fd,'w') as file:json.dump({'port':self.server.server_port,'token':self.token,'pid':os.getpid()},file)
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        atexit.register(self.close)
        return True
    def notify(self):
        try:
            data=json.loads(self.profile.read_text())
            if os.name=='nt' and data.get('pid'):
                import ctypes
                ctypes.windll.user32.AllowSetForegroundWindow(int(data['pid']))
            request=Request(f'http://127.0.0.1:{int(data["port"])}/show',b'',{'Authorization':'Bearer '+data['token']})
            with build_opener(ProxyHandler({})).open(request,timeout=1) as reply:return reply.status==204
        except (OSError,ValueError,KeyError):return False
    def begin_close(self):self.closing=True
    def close(self):
        self.closing=True
        if self.server:
            self.server.shutdown();self.server.server_close();self.server=None
            try:
                if json.loads(self.profile.read_text()).get('token')==self.token:self.profile.unlink()
            except (OSError,ValueError):pass
        if self.handle:self.handle.close();self.handle=None
