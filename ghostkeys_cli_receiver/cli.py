"""Loopback-only GhostKeys receiver with explicit arming and native focus checks."""
import argparse
import getpass
import importlib
import json
import os
import platform
import shlex
import signal
import socket
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from . import __version__
from .common import TransferRates
from .diagnostics import diagnostic, ERRORS
from .network import machine_info
from .protocol import Gate, handler
from .support import (Store, assignments, validate, private_write, print_json,
                      clipboard_set, pairing, export_pairing, update_check, update_source, split_command)

class InstanceLock:
    """Single receiver per configuration, also protecting offline token rotation."""
    def __init__(self, directory):self.path=directory/'receiver.lock';self.file=None
    def __enter__(self):
        self.file=open(self.path,'a+b');os.chmod(self.path,0o600)
        try:
            if os.name=='nt':
                import msvcrt
                self.file.seek(0);self.file.write(b'0');self.file.flush();self.file.seek(0)
                msvcrt.locking(self.file.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError:
            self.file.close();self.file=None
            raise ValueError('Receiver already running for this config; use its shell or quit it first') from None
        return self
    def __exit__(self,*args):
        if self.file:
            if os.name=='nt':
                import msvcrt
                self.file.seek(0);msvcrt.locking(self.file.fileno(),msvcrt.LK_UNLCK,1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(),fcntl.LOCK_UN)
            self.file.close();self.file=None

class RecordingBackend:
    """Explicit dry run: records applied text privately, never emits OS input."""
    def __init__(self,path=None):self.text='';self.path=path
    def check(self):pass
    def focus(self):return ('dry-run',1)
    def escape(self):return False
    def emit(self,char):
        if len(self.text.encode('utf-8'))>=4*1024*1024 and char!='\b':raise ValueError('Dry-run text exceeds the 4 MiB limit')
        self.text=self.text[:-1] if char=='\b' else self.text+char
        if self.path:private_write(self.path,self.text)

def native_backend():
    key={'Darwin':'macos','Windows':'windows','Linux':'linux'}.get(platform.system())
    if not key:raise ValueError('Unsupported OS; use Windows, macOS or Linux X11')
    return importlib.import_module('.backends.'+key,__package__).Backend()

class Service:
    def __init__(self,store,port=None,dry_run=False,record_file=None,backend=None):
        self.store=store;self.config=store.profile();self.port=self.config['receiver_port'] if port is None else port
        if type(self.port) is not int or not 0<=self.port<=65535:raise ValueError('Invalid receiver port')
        if record_file and not dry_run:raise ValueError('--record-file requires --dry-run; normal receivers never record text')
        self.dry_run=dry_run;self.backend=backend or (RecordingBackend(record_file) if dry_run else native_backend())
        self.gate=Gate(self.backend);self.server=None;self.stop_event=threading.Event();self.thread=None
        self.sampler=TransferRates();self.sampler.sample(self.gate.transfer.snapshot(),time.monotonic())
        self.instance=InstanceLock(store.directory);self.locked=False;self.error=None;self.update_status={"update_available":None}
    def start(self):
        self.instance.__enter__();self.locked=True
        try:
            self.backend.check()
            self.server=ThreadingHTTPServer(('127.0.0.1',self.port),handler(self.gate,self.store.token()))
            self.server.daemon_threads=True;self.server.info={**machine_info(),'receiver_os':platform.system(),'receiver_version':__version__,'dry_run':self.dry_run}
            self.port=self.server.server_port
            self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
            threading.Thread(target=self._watchdog,daemon=True).start()
            return self
        except Exception:
            if self.server:self.server.server_close()
            self.instance.__exit__();self.locked=False;raise
    def _watchdog(self):
        while not self.stop_event.wait(.05):
            try:
                with self.gate.lock:
                    self.gate.expire()
                    if self.gate.armed and self.backend.escape():self.gate.disarm()
            except Exception as error:
                self.error=diagnostic(error);self.gate.disarm()
    def status(self):
        with self.gate.lock:
            self.gate.expire();stats=self.gate.transfer.snapshot();rates=self.sampler.sample(stats,time.monotonic())
            return {'application':'GhostKeys Receiver CLI','version':__version__,'profile':self.store.selected,
                    'network':'connected' if self.gate.owner else 'disconnected','receiver':'armed' if self.gate.armed else 'disarmed',
                    'bind':'127.0.0.1','receiver_ip':self.server.info.get('ip') if self.server else None,
                    'sender_ip':self.gate.peer.get('ip'),'receiver_port':self.port,'ssh_port':self.config['ssh_port'],
                    'dry_run':self.dry_run,'sender':dict(self.gate.peer),'transfer':stats,
                    'rates':{'B/s':rates['bytes'],'char/s':rates['characters'],'words/s':rates['words'],
                             'char/min':60*rates['characters'],'words/min':60*rates['words']},'error':self.error}
    def rotate(self):
        return self.gate.rotate_token(lambda token:private_write(self.store.token_path(),token+'\n'))
    def close(self):
        self.stop_event.set();self.gate.shutdown()
        if self.server:
            self.server.shutdown();self.server.server_close()
        if self.locked:self.instance.__exit__();self.locked=False


def parser():
    p=argparse.ArgumentParser(prog='ghostkeys-receiver',description=__doc__)
    p.add_argument('--version',action='version',version=__version__)
    p.add_argument('--config-dir');p.add_argument('--profile')
    sub=p.add_subparsers(dest='command')
    run=sub.add_parser('run');run.add_argument('--headless',action='store_true',help='Disable console; native input still requires a desktop session');run.add_argument('--port',type=int)
    run.add_argument('--dry-run',action='store_true');run.add_argument('--record-file')
    for name in ['arm','disarm','disconnect','stop','status','quit','about','doctor']:sub.add_parser(name)
    token=sub.add_parser('token');token.add_argument('action',choices=['show','copy','rotate'])
    pair=sub.add_parser('pairing');pair.add_argument('--ip',required=True);pair.add_argument('--username');pair.add_argument('--qr',action='store_true');pair.add_argument('--output')
    configure=sub.add_parser('configure');configure.add_argument('values',nargs='*');configure.add_argument('--alias')
    profiles=sub.add_parser('profiles');profiles.add_argument('action',choices=['list','use','show','delete']);profiles.add_argument('alias',nargs='?')
    update=sub.add_parser('update');update.add_argument('--check',action='store_true')
    help_p=sub.add_parser('help');help_p.add_argument('code',nargs='?');help_p.add_argument('--all',action='store_true')
    return p

def execute(store,args,service=None):
    command=args.command
    if command=='quit':return False
    if command in ('arm','disarm','disconnect','stop','status'):
        if not service:raise ValueError('Receiver not running in this process; use run and its shell, or the authenticated Sender')
        if command=='arm':service.backend.check();service.gate.arm()
        elif command=='disarm':service.gate.disarm()
        elif command=='disconnect':
            with service.gate.lock:service.gate.disconnect()
        elif command=='stop':service.gate.end_session()
        print_json(service.status())
    elif command=='token':
        if args.action=='rotate':
            if service:service.rotate()
            else:
                with InstanceLock(store.directory):store.rotate()
            print('Token rotated; old clients disconnected. Use token show or token copy privately.')
        elif args.action=='copy':clipboard_set(store.token());print('Token copied; clipboard data is sensitive.')
        else:print(store.token())
    elif command=='pairing':
        c=store.profile();payload=pairing(args.ip,args.username or c['username'] or getpass.getuser(),store.token())
        export_pairing(payload,args.output,args.qr)
    elif command=='configure':
        if service:raise ValueError('Quit the receiver before changing saved listener/profile settings')
        with InstanceLock(store.directory):
            alias=args.alias or store.selected;c=validate({**(store.profile(alias) if alias in store.data['profiles'] else store.profile()),**assignments(args.values)})
            store.save(c,alias);store.select(alias);print_json({'profile':alias,'settings':c})
    elif command=='profiles':
        alias=args.alias or store.selected
        if args.action=='list':print_json({'selected':store.selected,'aliases':list(store.data['profiles'])})
        elif args.action=='show':print_json(store.profile(alias))
        else:
            if service:raise ValueError('Quit the receiver before switching or deleting profiles')
            with InstanceLock(store.directory):
                if args.action=='use':store.select(alias)
                else:
                    store.delete(alias);(store.directory/('receiver-token-'+alias)).unlink(missing_ok=True)
    elif command=='doctor':
        result={'os':platform.system(),'python':sys.version.split()[0],'backend_ready':False,
                'config_dir':str(store.directory),'note':'macOS needs Accessibility; Linux Receiver needs X11 and xdotool; Windows needs an interactive desktop at compatible privilege.'}
        try:
            b=native_backend();b.check();result['backend_ready']=True
        except Exception as error:result['error']=diagnostic(error)
        print_json(result)
    elif command=='about':print_json({'name':'GhostKeys Receiver CLI','version':__version__,'status':'development CLI branch','credit':'Created with ❤️ by Prateek Dubey','creator':'Prateek Dubey','creator_url':'http://prateekdubey.in','tagline':'Sent text remotely. Effortlessly!','repository':'https://github.com/indipranisha/GhostKeys/tree/cli-receiver','telemetry':False,'update':service.update_status if service else {'update_available':None}})
    elif command=='update':
        if not args.check and service:raise ValueError('Quit receiver before updating source')
        print_json(update_check('receiver') if args.check else update_source('receiver'))
    elif command=='help':
        if args.all:
            from importlib.resources import files
            print(files(__package__).joinpath('help.md').read_text(encoding='utf-8'))
        elif args.code:print_json({args.code:ERRORS.get(args.code,('Unknown code','Use help without a code'))})
        else:parser().print_help();print('Run shell: arm/disarm, status, stop, disconnect, token, pairing, quit. Escape disarms; Ctrl+C quits and disarms. Never share the token or QR publicly.')
    return True

def main(argv=None):
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    args=parser().parse_args(argv);service=None
    try:
        store=Store('receiver',args.config_dir)
        if args.profile:store.select(args.profile)
        if args.command in (None,'run'):
            if not getattr(args,'headless',False) and not sys.stdin.isatty():raise ValueError('Interactive receiver requires a terminal; use run --headless for noninteractive operation')
            service=Service(store,getattr(args,'port',None),getattr(args,'dry_run',False),getattr(args,'record_file',None)).start()
            print_json(service.status())
            if service.dry_run:print('DRY RUN: no OS keyboard events. Record files contain test text and are private.',file=sys.stderr)
            print('Receiver starts disarmed. Token is hidden; use token show/copy or an explicit pairing export.',file=sys.stderr)
            if hasattr(signal,'SIGTERM'):
                def terminate(*_):
                    service.gate.shutdown();service.stop_event.set();raise KeyboardInterrupt
                signal.signal(signal.SIGTERM,terminate)
            if getattr(args,'headless',False):
                while not service.stop_event.wait(.2):pass
            else:
                from prompt_toolkit import PromptSession
                from prompt_toolkit.patch_stdout import patch_stdout
                prompt=PromptSession()
                if os.environ.get('GHOSTKEYS_NO_UPDATE_CHECK')!='1':
                    threading.Thread(target=lambda:setattr(service,'update_status',update_check('receiver')),daemon=True).start()
                with patch_stdout():
                    while not service.stop_event.is_set():
                        try:
                            line=prompt.prompt('ghostkeys-receiver> ')
                            if not line.strip():continue
                            command=parser().parse_args(split_command(line))
                            if command.config_dir or command.profile:raise ValueError('Global flags apply at launch; quit before changing Receiver profile/configuration')
                            if command.command in (None,'run'):continue
                            if not execute(store,command,service):break
                        except EOFError:break
                        except SystemExit:continue
                        except KeyboardInterrupt:break
                        except Exception as error:print(diagnostic(error),file=sys.stderr)
        else:execute(store,args)
        return 0
    except KeyboardInterrupt:return 130
    except Exception as error:print(diagnostic(error),file=sys.stderr);return 1
    finally:
        if service:service.close()

if __name__=='__main__':raise SystemExit(main())
