"""GhostKeys terminal Sender; no GUI imports and no automatic replay."""
import argparse
import getpass
import json
import os
from pathlib import Path
import platform
import secrets
import shlex
import sys
import threading
import time
from . import __version__
from . import connection
from .connection import Tunnel, ReceiverClient
from .engine import Playback, transmit
from .common import text_counts, TransferRates
from .diagnostics import diagnostic, ERRORS
from .support import (Store, validate, assignments, checked_text, read_text,
                      clipboard_get, clipboard_set, read_pairing, print_json,
                      update_check, update_source, split_command)

class Editor:
    def __init__(self):self.text='';self.selection=None;self.undo_stack=[];self.redo_stack=[]
    def put(self, text):
        text=checked_text(text)
        self.undo_stack.append(self.text);self.undo_stack=self.undo_stack[-100:]
        while sum(len(v.encode("utf-8")) for v in self.undo_stack)>16*1024*1024:self.undo_stack.pop(0)
        self.redo_stack.clear();self.text=text;self.selection=None
    def selected(self):
        a,b=self.selection if self.selection is not None else (0,len(self.text))
        return self.text[a:b]
    def paste(self,text):
        a,b=self.selection if self.selection is not None else (len(self.text),len(self.text))
        self.put(self.text[:a]+text+self.text[b:])
    def undo(self):
        if self.undo_stack:self.redo_stack.append(self.text);self.text=self.undo_stack.pop();self.selection=None
    def redo(self):
        if self.redo_stack:self.undo_stack.append(self.text);self.text=self.redo_stack.pop();self.selection=None

class Session:
    def __init__(self, store, quiet=False, fingerprint=None):
        self.store=store;self.config=store.profile();self.quiet=quiet;self.fingerprint=fingerprint
        connection.CONFIG_DIR=store.directory
        self.editor=Editor();self.client=None;self.tunnel=None;self.worker=None
        self.playback=Playback();self.health_stop=threading.Event();self.health_thread=None
        self.lock=threading.RLock();self.health={};self.acknowledged=0;self.failure=None
        self.uncertain=False;self.transfer={'bytes':0,'characters':0,'words':0};self.rates={k:0 for k in self.transfer}
        self.last_receiver_dry_run=None
        self.sampler=TransferRates();self.last_report=0;self.draft_token=None;self.update_status={'update_available':None}
    @property
    def running(self):return self.worker is not None and self.worker.is_alive()
    def idle(self):
        if self.running:raise ValueError('Typing session already active; pause/resume or stop first')
    def confirm(self,host,fingerprint):
        if self.fingerprint:return secrets.compare_digest(self.fingerprint,fingerprint)
        if not sys.stdin.isatty():return False
        print('Verify this SSH host fingerprint on the Receiver machine through a trusted channel:',file=sys.stderr)
        print(host, fingerprint,file=sys.stderr)
        return input('Type the complete SHA256 fingerprint to trust it: ').strip()==fingerprint
    def credentials(self):
        saved={}
        if not os.environ.get('GHOSTKEYS_TOKEN') or not os.environ.get('GHOSTKEYS_SSH_PASSWORD'):
            saved=self.store.remembered(self.config)
        token=self.draft_token or os.environ.get('GHOSTKEYS_TOKEN') or saved.get('token')
        token_file=os.environ.get('GHOSTKEYS_TOKEN_FILE')
        if token_file and not token:
            p=Path(token_file)
            if p.stat().st_size>1024:raise ValueError('Invalid token file size')
            if os.name!='nt' and p.stat().st_mode & 0o077:raise ValueError('Token file must be private (chmod 600)')
            token=p.read_text(encoding='utf-8').strip()
        password=os.environ.get('GHOSTKEYS_SSH_PASSWORD',saved.get('password',''))
        if not token:
            if not sys.stdin.isatty():raise ValueError('Receiver token required: use a private token file or GHOSTKEYS_TOKEN')
            token=getpass.getpass('Receiver token (hidden): ')
        if not password and sys.stdin.isatty() and not self.config['key_file']:
            password=getpass.getpass('SSH password (empty to use SSH agent/default key): ')
        if not isinstance(token,str) or not 32<=len(token)<=256 or any(ord(c)<33 or ord(c)==127 for c in token):raise ValueError('Invalid receiver token')
        return password,token
    def connect(self):
        self.idle()
        if self.client:
            if not self.health.get('online'):raise ValueError('Connection lost; disconnect before reconnecting')
            return
        self.config=validate(self.config)
        if not self.config['host'] or not self.config['username']:raise ValueError('Host and SSH username required; configure first')
        password,token=self.credentials();tunnel=Tunnel();client=None
        try:
            tunnel.connect(self.config,password,self.confirm)
            port=tunnel.server.server_address[1]
            client=ReceiverClient(port,token,secrets.token_hex(16),tunnel=tunnel)
            health=client.request('connect',{'peer':{'sender_os':platform.system(),'sender_device':platform.machine(),
                        'sender_version':__version__,'ip':tunnel.sender_ip,'local_port':port,
                        'ssh_port':self.config['ssh_port'],'receiver_host':tunnel.receiver_ip}})
            if not health.get('online'):raise ValueError('Receiver is unavailable')
            self.tunnel=tunnel;self.client=client;self.health=health;self.health_stop.clear()
            self.last_receiver_dry_run=bool(health.get('dry_run'))
            if isinstance(health.get('transfer'),dict):self.transfer=health['transfer']
            if health.get('dry_run'):self.report('Receiver DRY RUN: no OS keyboard events will be emitted')
            self.health_thread=threading.Thread(target=self._heartbeat,daemon=True);self.health_thread.start()
        except BaseException:
            # Also release a partially opened SSH connection on Ctrl+C.
            if client:client.close()
            tunnel.close();raise
    def _heartbeat(self):
        while not self.health_stop.wait(1):
            try:
                reply=self.client.request('heartbeat')
                with self.lock:self.health=reply
            except Exception as error:
                if self.health_stop.is_set():return
                with self.lock:
                    self.failure=diagnostic(error);self.health={'online':False};self.playback.stopped.set()
                    if self.running:self.uncertain=True
                return
    def stop(self):
        self.playback.stopped.set()
        if self.client:
            try:self.client.cancel_session()
            except Exception:self.uncertain=True
    def disconnect(self):
        self.stop();self.health_stop.set()
        if self.worker and self.worker is not threading.current_thread():self.worker.join(5)
        if self.client:
            try:self.client.request('disconnect')
            except Exception:pass
            self.client.close()
        if self.tunnel:self.tunnel.close()
        if self.health_thread and self.health_thread is not threading.current_thread():self.health_thread.join(4)
        self.health_thread=None
        self.client=self.tunnel=None;self.health={}
    def report(self, message):
        if not self.quiet and (time.monotonic()-self.last_report>.2 or message=='Completed'):
            print(message,file=sys.stderr,flush=True);self.last_report=time.monotonic()
    def start(self, arm=False, restart=False):
        if self.running:
            if self.playback.paused.is_set():self.playback.paused.clear();return
            raise ValueError('Typing session already active')
        if self.uncertain and not restart:raise ValueError('Ambiguous prior acknowledgement; inspect target and explicitly use send --restart')
        if not self.editor.text:raise ValueError('Text required; load a UTF-8 file or paste first')
        if not self.client:self.connect()
        if not self.health.get('online'):raise ConnectionError('Connection lost; reconnect and inspect target')
        if arm:self.health.update(self.client.request('arm'))
        text=self.editor.text;config=validate(self.config);self.playback=Playback();self.acknowledged=0;self.failure=None
        self.sampler=TransferRates();self.sampler.sample(self.transfer,time.monotonic())
        def applied(kind,start,end):
            if kind=='sent':self.acknowledged=end
        def transferred(stats):
            self.rates=self.sampler.sample(stats,time.monotonic());self.transfer=stats
        def work():
            try:
                transmit(self.client,text,config,self.playback,self.report,on_key=applied,on_transfer=transferred)
                if self.playback.stopped.is_set():self.report('Stopped; no text is automatically replayed')
                else:self.uncertain=False
            except Exception as error:
                self.failure=diagnostic(error);self.uncertain=True;self.report(self.failure)
        self.worker=threading.Thread(target=work,daemon=True);self.worker.start()
    def status(self):
        connected=self.client is not None and bool(self.health.get('online')) and not self.health_stop.is_set()
        armed=self.health.get('armed') if connected else None
        return {'ssh':'connected' if connected else 'disconnected',
                'receiver':'armed' if armed else 'disarmed' if connected else 'unavailable',
                'receiver_dry_run':bool(self.health.get('dry_run')) if connected else None,'last_receiver_dry_run':self.last_receiver_dry_run,
                'profile':self.store.selected,'host':self.config['host'],'ssh_port':self.config['ssh_port'],
                'receiver_port':self.config['receiver_port'],
                'local_port':self.tunnel.server.server_address[1] if self.tunnel else self.config['local_port'],
                'sender_ip':getattr(self.tunnel,'sender_ip',None),'receiver_ip':getattr(self.tunnel,'receiver_ip',None),
                'typing':self.running,'pause_requested':self.playback.paused.is_set(),
                'acknowledged_characters':self.acknowledged,'transfer':self.transfer,
                'rates':{'B/s':self.rates['bytes'],'char/s':self.rates['characters'],'words/s':self.rates['words'],
                         'char/min':60*self.rates['characters'],'words/min':60*self.rates['words']},
                'error':self.failure,'restart_requires_inspection':self.uncertain}

def parser():
    p=argparse.ArgumentParser(prog='ghostkeys-sender',description=__doc__)
    p.add_argument('--version',action='version',version=__version__)
    p.add_argument('--config-dir');p.add_argument('--profile');p.add_argument('--host-fingerprint')
    p.add_argument('--quiet',action='store_true')
    subs=p.add_subparsers(dest='command')
    subs.add_parser('shell');subs.add_parser('connect');subs.add_parser('disconnect')
    for name in ['status','arm','disarm','pause','resume','stop','clear','undo','redo','copy','cut','paste','select-all','save','cancel','about','doctor','quit']:
        subs.add_parser(name)
    load=subs.add_parser('load');load.add_argument('file')
    show=subs.add_parser('show');show.add_argument('--progress',action='store_true')
    subs.add_parser('stats')
    select=subs.add_parser('select');select.add_argument('start',type=int);select.add_argument('end',type=int)
    send=subs.add_parser('send');g=send.add_mutually_exclusive_group();g.add_argument('--file');g.add_argument('--stdin',action='store_true');g.add_argument('--clipboard',action='store_true')
    send.add_argument('--arm',action='store_true');send.add_argument('--restart',action='store_true')
    send.add_argument('--wpm',type=int);send.add_argument('--countdown',type=int);send.add_argument('--mode',choices=['char','batch']);send.add_argument('--batch-size',type=int)
    config=subs.add_parser('configure');config.add_argument('values',nargs='*');config.add_argument('--alias');config.add_argument('--remember',action='store_true')
    setp=subs.add_parser('set');setp.add_argument('values',nargs='+')
    profile=subs.add_parser('profiles');profile.add_argument('action',choices=['list','use','show','delete','forget']);profile.add_argument('alias',nargs='?')
    imp=subs.add_parser('import-pairing');imp.add_argument('file')
    update=subs.add_parser('update');update.add_argument('--check',action='store_true')
    error=subs.add_parser('help');error.add_argument('code',nargs='?');error.add_argument('--all',action='store_true')
    return p

def execute(s,args,interactive=False):
    command=args.command
    if command=='quit':return False
    if command=='help':
        if args.all:
            from importlib.resources import files
            print(files(__package__).joinpath('help.md').read_text(encoding='utf-8'))
        elif args.code:print_json({args.code:ERRORS.get(args.code,('Unknown error code','Use help without a code'))})
        else:parser().print_help();print('Shell: load/paste → connect → arm → send. Pause/resume keeps position; Stop ends the session. Ctrl+C stops. See COMMANDS.md and KNOWN_ISSUES.md.')
    elif command=='connect':
        if not interactive:raise ValueError('Use shell for a persistent connection, or send for a one-shot session')
        s.connect();print_json(s.status())
    elif command=='disconnect':s.disconnect();print_json(s.status())
    elif command in ('arm','disarm'):
        if not s.client:s.connect()
        s.health.update(s.client.request(command));print_json(s.status())
    elif command=='status':print_json(s.status())
    elif command=='pause':
        if not s.running:raise ValueError('No active typing session')
        s.playback.paused.set();print('Pause requested; receiver acknowledgement is reflected in progress.')
    elif command=='resume':
        if not s.running:raise ValueError('Session ended; inspect target before starting a new send')
        s.playback.paused.clear();print('Resume requested for the current session.')
    elif command=='stop':s.stop();print('Stop requested; no automatic replay.')
    elif command=='send':
        if not interactive and not (args.file or args.stdin or args.clipboard):raise ValueError('One-shot send requires --file, --stdin or --clipboard')
        if args.file or args.stdin or args.clipboard:
            s.idle();s.editor.put(read_text(args.file) if args.file else stdin_text() if args.stdin else clipboard_get())
        c=s.config.copy()
        for flag,key in [('wpm','wpm'),('countdown','countdown'),('mode','typing_mode'),('batch_size','batch_size')]:
            v=getattr(args,flag)
            if v is not None:c[key]=v
        s.config=validate(c);s.start(args.arm,args.restart)
        if not interactive:
            try:
                while s.running:s.worker.join(.1)
            except KeyboardInterrupt:
                s.stop();s.worker.join(5)
                raise
            failed=s.failure or s.uncertain or s.playback.stopped.is_set()
            s.disconnect();print_json(s.status())
            if failed:raise ValueError('Session ended before verified completion; inspect target')
    elif command in ('load','clear','undo','redo','cut','paste','select','select-all'):
        s.idle()
        if command=='load':s.editor.put(read_text(args.file))
        elif command=='clear':s.editor.put('')
        elif command=='undo':s.editor.undo()
        elif command=='redo':s.editor.redo()
        elif command=='cut':
            clipboard_set(s.editor.selected());a,b=s.editor.selection or (0,len(s.editor.text));s.editor.put(s.editor.text[:a]+s.editor.text[b:])
        elif command=='paste':s.editor.paste(clipboard_get())
        elif command=='select-all':s.editor.selection=(0,len(s.editor.text))
        else:
            if not 0<=args.start<=args.end<=len(s.editor.text):raise ValueError('Invalid selection offsets')
            s.editor.selection=(args.start,args.end)
        if command not in ('select','select-all'):s.acknowledged=0
        print_json(text_counts(s.editor.text))
    elif command=='copy':clipboard_set(s.editor.selected());print('Copied selected text (or the whole editor).')
    elif command=='show':
        text=s.editor.text
        if args.progress and sys.stdout.isatty():text='\033[32m'+text[:s.acknowledged]+'\033[0m'+text[s.acknowledged:]
        print(text)
    elif command=='stats':print_json(text_counts(s.editor.text))
    elif command=='set':
        s.idle();values=assignments(args.values)
        if s.client and set(values).intersection({'host','username','ssh_port','receiver_port','local_port','key_file'}):raise ValueError('Disconnect before changing a destination')
        s.config=validate({**s.config,**values});print('Draft settings changed; save to persist.')
    elif command=='cancel':
        s.idle()
        if s.client:raise ValueError('Disconnect before cancelling connection drafts')
        s.config=s.store.profile();s.draft_token=None;print('Unsaved settings/pairing cancelled; editor unchanged.')
    elif command=='save':s.idle();s.store.save(s.config);print('Settings saved; secrets remain in their existing protected store.')
    elif command=='configure':
        s.idle()
        if s.client:raise ValueError('Disconnect before changing saved destination')
        alias=args.alias or s.store.selected
        c=validate({**(s.store.profile(alias) if alias in s.store.data['profiles'] else s.config),**assignments(args.values)})
        s.store.save(c,alias);s.store.select(alias);s.config=c
        if args.remember:
            password,token=s.credentials();s.store.remember(c,password,token)
        print_json({'profile':alias,'settings':c,'secrets':'protected storage only' if args.remember else 'not written to JSON'})
    elif command=='profiles':
        s.idle()
        if s.client:raise ValueError('Disconnect before changing profiles')
        alias=args.alias or s.store.selected
        if args.action=='list':print_json({'selected':s.store.selected,'aliases':list(s.store.data['profiles'])})
        elif args.action=='show':print_json(s.store.profile(alias))
        elif args.action=='forget':s.store.forget(alias);print('Saved secrets removed.')
        elif args.action=='delete':s.store.delete(alias);s.config=s.store.profile();s.draft_token=None
        else:s.store.select(alias);s.config=s.store.profile();s.draft_token=None
    elif command=='import-pairing':
        s.idle()
        if s.client:raise ValueError('Disconnect before importing a pairing')
        pair=read_pairing(args.file);s.config=validate({**s.config,'host':pair['ip'],'username':pair['username']});s.draft_token=pair['token']
        print('Pairing imported into this process draft. Password/ports/key unchanged. save persists endpoints; configure --remember explicitly saves secrets.')
    elif command=='about':print_json({'name':'GhostKeys Sender CLI','version':__version__,'status':'development CLI branch','tagline':'Sent text remotely. Effortlessly!','credit':'Created with ❤️ by Prateek Dubey','creator':'Prateek Dubey','creator_url':'http://prateekdubey.in','repository':'https://github.com/indipranisha/GhostKeys/tree/cli-sender','update':s.update_status})
    elif command=='doctor':
        import importlib.util
        print_json({'python':sys.version.split()[0],'os':platform.system(),'config_dir':str(s.store.directory),'ssh_host_configured':bool(s.config['host']),'paramiko_installed':bool(importlib.util.find_spec('paramiko')),'note':'Sender needs no keyboard injection permissions; clipboard requires a supported desktop clipboard helper.'})
    elif command=='update':
        s.idle()
        if s.client:raise ValueError('Disconnect before updating source')
        print_json(update_check('sender') if args.check else update_source('sender'))
    return True

MAX_INPUT=4*1024*1024+1

def stdin_text():
    if hasattr(sys.stdin,'buffer'):
        return checked_text(sys.stdin.buffer.read(MAX_INPUT).decode('utf-8'))
    return checked_text(sys.stdin.read(MAX_INPUT))

def main(argv=None):
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    args=parser().parse_args(argv);session=None
    try:
        store=Store('sender',args.config_dir)
        if args.profile:store.select(args.profile)
        session=Session(store,args.quiet,args.host_fingerprint)
        if args.command in (None,'shell'):
            if not sys.stdin.isatty():raise ValueError('Interactive shell requires a terminal; use send --stdin for scripts')
            from prompt_toolkit import PromptSession
            from prompt_toolkit.patch_stdout import patch_stdout
            print('GhostKeys Sender CLI '+__version__+' — help for commands. Ctrl+C stops; quit closes. No telemetry.')
            prompt=PromptSession()
            if os.environ.get('GHOSTKEYS_NO_UPDATE_CHECK')!='1':
                threading.Thread(target=lambda:setattr(session,'update_status',update_check('sender')),daemon=True).start()
            with patch_stdout():
                while True:
                    try:
                        line=prompt.prompt('ghostkeys-sender> ')
                        if not line.strip():continue
                        command=parser().parse_args(split_command(line))
                        if command.config_dir or command.profile or command.host_fingerprint or command.quiet:raise ValueError('Global flags apply at launch; use profiles/configure for shell settings')
                        if command.command in (None,'shell'):continue
                        if not execute(session,command,True):break
                    except EOFError:break
                    except KeyboardInterrupt:session.stop();print('Stopped. Use quit to close.')
                    except SystemExit:continue
                    except Exception as error:print(diagnostic(error),file=sys.stderr)
        else:execute(session,args)
        return 0
    except KeyboardInterrupt:return 130
    except Exception as error:
        print(diagnostic(error),file=sys.stderr);return 1
    finally:
        if session:session.disconnect()

if __name__=='__main__':raise SystemExit(main())
