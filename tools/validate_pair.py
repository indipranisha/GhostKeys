#!/usr/bin/env python3
"""Real SSH + CLI pair validation using recording input only (never OS input)."""
import argparse
import base64
import hashlib
import json
import logging
import os
from pathlib import Path
import secrets
import select
import socket
import subprocess
import sys
import tempfile
import threading
import time
import paramiko

class SSHFixture:
    def __init__(self,destination):
        self.destination=destination;self.password=secrets.token_urlsafe(32)
        self.key=paramiko.ECDSAKey.generate();self.fingerprint='SHA256:'+base64.b64encode(hashlib.sha256(self.key.asbytes()).digest()).decode().rstrip('=')
        self.socket=socket.socket();self.socket.bind(('127.0.0.1',0));self.socket.listen(8);self.socket.settimeout(.2)
        self.port=self.socket.getsockname()[1];self.stopped=threading.Event();self.transports=[];self.auth_attempts=0
        threading.Thread(target=self._serve,daemon=True).start()
    def _bridge(self,channel):
        try:
            with socket.create_connection(self.destination,timeout=3) as remote:
                remote.settimeout(None)
                while not self.stopped.is_set():
                    ready,_,_=select.select([channel,remote],[],[],.1)
                    for source in ready:
                        data=source.recv(65536)
                        if not data:return
                        (remote if source is channel else channel).sendall(data)
        except (OSError,EOFError):pass
        finally:channel.close()
    def _client(self,sock):
        fixture=self
        class Auth(paramiko.ServerInterface):
            def get_allowed_auths(self,user):return 'password'
            def check_auth_password(self,user,password):
                fixture.auth_attempts+=1
                return paramiko.AUTH_SUCCESSFUL if user=='cli-fixture' and secrets.compare_digest(password,fixture.password) else paramiko.AUTH_FAILED
            def check_channel_direct_tcpip_request(self,i,origin,destination):
                return paramiko.OPEN_SUCCEEDED if destination==fixture.destination else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
        t=paramiko.Transport(sock);self.transports.append(t);t.add_server_key(self.key)
        try:
            t.start_server(server=Auth())
            while not self.stopped.is_set() and t.is_active():
                channel=t.accept(.1)
                if channel:threading.Thread(target=self._bridge,args=(channel,),daemon=True).start()
        except (OSError,EOFError,paramiko.SSHException):pass
        finally:t.close()
    def _serve(self):
        while not self.stopped.is_set():
            try:sock,_=self.socket.accept()
            except socket.timeout:continue
            except OSError:return
            threading.Thread(target=self._client,args=(sock,),daemon=True).start()
    def close(self):
        self.stopped.set();self.socket.close()
        for t in self.transports:t.close()

def wait(predicate,timeout=8):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        if predicate():return
        time.sleep(.02)
    raise AssertionError('Timed out waiting for controlled test state')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receiver-source',required=True);parser.add_argument('--report');args=parser.parse_args()
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]));sys.path.insert(0,str(Path(args.receiver_source).resolve()))
    from ghostkeys_cli_receiver.cli import Service, RecordingBackend
    from ghostkeys_cli_receiver.support import Store as ReceiverStore
    from ghostkeys_cli_sender.cli import Session
    from ghostkeys_cli_sender.support import Store, DEFAULTS
    logging.getLogger('paramiko').setLevel(logging.CRITICAL)
    report={'transport':'real loopback SSH with restricted forwarding','input_backend':'recording; no OS keystrokes','results':{}}
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);service=Service(ReceiverStore('receiver',root/'receiver'),0,True).start();fixture=SSHFixture(('127.0.0.1',service.port));session=None
        try:
            c={**DEFAULTS,'host':'127.0.0.1','username':'cli-fixture','ssh_port':fixture.port,'receiver_port':service.port,'local_port':0,'countdown':0,'frequency':0,'wpm':800}
            store=Store('sender',root/'sender');store.save(c);token=service.store.token()
            env={**os.environ,'GHOSTKEYS_TOKEN':token,'GHOSTKEYS_SSH_PASSWORD':fixture.password,'GHOSTKEYS_NO_UPDATE_CHECK':'1'}
            source=Path(__file__).resolve().parents[1];env['PYTHONPATH']=str(source)
            sample='GhostKeys CLI.\nTwo  spaces.\nCafé ✓.';path=root/'input.txt';path.write_text(sample,encoding='utf-8')
            cmd=[sys.executable,'-m','ghostkeys_cli_sender.cli','--config-dir',str(store.directory),'--quiet','--host-fingerprint',fixture.fingerprint,'send','--file',str(path),'--arm','--mode','char']
            wrong=cmd.copy();wrong[wrong.index(fixture.fingerprint)]='SHA256:incorrect'
            before=fixture.auth_attempts;r=subprocess.run(wrong,env=env,capture_output=True,text=True,timeout=15)
            assert r.returncode!=0 and fixture.auth_attempts==before and service.backend.text==''
            report['results']['wrong_host_key_rejected_before_password_auth']=True
            r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=20)
            assert r.returncode==0,(r.returncode,r.stderr)
            assert service.backend.text==sample;status=json.loads(r.stdout.strip().splitlines()[-1]);assert status['ssh']=='disconnected' and status['last_receiver_dry_run'] is True
            report['results']['character_exact']={'characters':len(sample),'sha256':hashlib.sha256(sample.encode()).hexdigest(),'exact_match':True,'local_port_automatic':True}
            service.backend.text=''
            # In-process Shell controller uses the very same real SSH transport.
            with __import__('unittest.mock',fromlist=['patch']).patch.dict(os.environ,env):
                session=Session(store,quiet=True,fingerprint=fixture.fingerprint);session.connect()
                text='Batch  café.\n'+'abcdefghij '*14+'Done ✓.'
                session.editor.put(text);session.config.update(typing_mode='batch',batch_size=128,frequency=7,pause_min=5,pause_max=10,random_pauses=True,mistakes=True,mistake_rate=25)
                session.start(arm=True);wait(lambda:len(service.backend.text)>=2)
                session.playback.paused.set();wait(lambda:service.gate.batch_player.paused)
                applied=service.backend.text;time.sleep(.25);assert service.backend.text==applied
                session.playback.paused.clear();wait(lambda:not session.running,15)
                assert not session.failure and service.backend.text==text
                report['results']['batch_humanise_pause_resume_exact']={'characters':len(text),'sha256':hashlib.sha256(text.encode()).hexdigest(),'exact_match':True,'batch_size':128}
                service.backend.text='';session.editor.put('x'*100);session.config.update(wpm=60,frequency=0,mistakes=False,batch_size=16)
                session.start();wait(lambda:len(service.backend.text)>0);session.stop();wait(lambda:not session.running)
                stopped=service.backend.text;time.sleep(.2);assert service.backend.text==stopped and len(stopped)<100
                report['results']['stop_cancels_without_replay']=True
                session.disconnect();session=None
            # Failed forwarding must not open a local listener or emit text.
            bad=Store('sender',root/'bad');bad.save({**c,'receiver_port':service.port+1 if service.port<65535 else service.port-1})
            with __import__('unittest.mock',fromlist=['patch']).patch.dict(os.environ,env):
                broken=Session(bad,quiet=True,fingerprint=fixture.fingerprint)
                try:
                    try:broken.connect();raise AssertionError('Unexpected forwarding acceptance')
                    except ConnectionError:report['results']['refused_forwarding_fails_closed']=True
                finally:broken.disconnect()
        finally:
            if session:session.disconnect()
            fixture.close();service.close()
    report['cleanup_complete']=True
    print(json.dumps(report,indent=2))
    if args.report:Path(args.report).write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
