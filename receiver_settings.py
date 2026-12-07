"""Receiver preferences and listening-port lifecycle (loopback only)."""
import json
import os
from pathlib import Path
import threading
import getpass
from network import pairing_ipv4
from http.server import ThreadingHTTPServer

DEFAULTS={'receiver_port':8765,'ssh_port':22,'auto_disarm_minutes':0,'ssh_username':getpass.getuser(),'pairing_ip':''}

def config_path():
    return Path(os.environ.get('APPDATA',Path.home()/'.config'))/'ssh-hid-keyboard'/'receiver-settings.json'

def validate(values):
    result={}
    for key in ('receiver_port','ssh_port'):
        try:
            value=str(values[key])
            if not value.isdecimal():raise ValueError()
            port=int(value)
            if not 1 <= port <= 65535:raise ValueError()
        except (KeyError,TypeError,ValueError):raise ValueError('Ports must be whole numbers from 1 to 65535') from None
        result[key]=port
    idle=str(values.get('auto_disarm_minutes',0))
    if not idle.isdecimal() or not 0<=int(idle)<=1440:raise ValueError('Auto-disarm must be 0–1440 minutes; 0 disables it')
    result['auto_disarm_minutes']=int(idle)
    username=str(values.get('ssh_username',DEFAULTS['ssh_username'])).strip()
    if not 1<=len(username)<=128 or any(ord(char)<32 or ord(char)==127 for char in username):raise ValueError('Enter a valid SSH username')
    result['ssh_username']=username
    pairing_ip=str(values.get('pairing_ip','')).strip()
    result['pairing_ip']=pairing_ipv4(pairing_ip) if pairing_ip else ''
    return result

def load(path=None):
    try:return validate(json.loads(Path(path or config_path()).read_text()))
    except (OSError,ValueError,TypeError):return DEFAULTS.copy()

def save(values,path=None):
    values=validate(values)
    target=Path(path or config_path());target.parent.mkdir(parents=True,exist_ok=True)
    temporary=target.with_suffix('.tmp')
    with temporary.open('w') as file:json.dump(values,file,indent=2)
    os.replace(temporary,target)

class Listener:
    def __init__(self,port,handler,info):
        self.handler,self.info=handler,info
        self.server=self._bind(port)
        self._start(self.server)
    def _bind(self,port):
        server=ThreadingHTTPServer(('127.0.0.1',port),self.handler)
        server.info=self.info.copy();server.daemon_threads=True
        return server
    @staticmethod
    def _start(server):threading.Thread(target=server.serve_forever,daemon=True).start()
    @property
    def port(self):return self.server.server_port
    def apply(self,values,path=None):
        values=validate(values)
        new=None
        try:
            if values['receiver_port']!=self.port:new=self._bind(values['receiver_port'])
            save(values,path)
        except Exception:
            if new:new.server_close()
            raise
        if new:
            old=self.server;self.server=new;self._start(new)
            old.shutdown();old.server_close()
    def close(self):self.server.shutdown();self.server.server_close()
