#!/usr/bin/env python3
"""Optional real native Mac input test, guarded to a disposable target PID only."""
import argparse
import hashlib
import json
import logging
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import time
from validate_pair import SSHFixture,wait

def main():
    p=argparse.ArgumentParser();p.add_argument('--receiver-source',required=True);p.add_argument('--report');args=p.parse_args()
    if sys.platform!='darwin':raise SystemExit('macOS only; use validate_pair.py for recording tests')
    sender=Path(__file__).resolve().parents[1];sys.path.insert(0,str(sender));sys.path.insert(0,str(Path(args.receiver_source).resolve()))
    from ghostkeys_cli_receiver.cli import Service
    from ghostkeys_cli_receiver.backends.macos import Backend
    from ghostkeys_cli_receiver.support import Store as ReceiverStore
    from ghostkeys_cli_sender.support import Store,DEFAULTS
    from AppKit import NSRunningApplication,NSApplicationActivateIgnoringOtherApps
    logging.getLogger('paramiko').setLevel(logging.CRITICAL)
    with tempfile.TemporaryDirectory(prefix='ghostkeys-cli-native-') as tmp:
        root=Path(tmp);bundle=root/'Target.app';contents=bundle/'Contents';binary=contents/'MacOS'/'Target';binary.parent.mkdir(parents=True)
        with (contents/'Info.plist').open('wb') as f:plistlib.dump({'CFBundleExecutable':'Target','CFBundleIdentifier':'dev.ghostkeys.cli.validation','CFBundleName':'GhostKeys CLI Test Target','CFBundlePackageType':'APPL'},f)
        subprocess.run(['swiftc',str(sender/'tools/native_target.swift'),'-o',str(binary)],check=True,capture_output=True)
        target=subprocess.Popen([str(binary),str(root)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        service=fixture=None
        try:
            wait(lambda:(root/'target.pid').exists());pid=int((root/'target.pid').read_text());base=Backend()
            class Guard:
                def check(self):
                    base.check();focus=base.focus()
                    if not focus or focus[0]!=pid:raise ValueError('Typing focus is outside the disposable native target')
                def focus(self):return base.focus()
                def escape(self):return base.escape()
                def emit(self,char):self.check();base.emit(char)
            app=NSRunningApplication.runningApplicationWithProcessIdentifier_(pid);app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
            wait(lambda:base.focus() and base.focus()[0]==pid,4)
            service=Service(ReceiverStore('receiver',root/'receiver'),0,backend=Guard()).start()
            fixture=SSHFixture(('127.0.0.1',service.port));store=Store('sender',root/'sender')
            c={**DEFAULTS,'host':'127.0.0.1','username':'cli-fixture','ssh_port':fixture.port,'receiver_port':service.port,'local_port':0,'countdown':1000,'frequency':0,'wpm':400};store.save(c)
            env={**os.environ,'GHOSTKEYS_TOKEN':service.store.token(),'GHOSTKEYS_SSH_PASSWORD':fixture.password,'GHOSTKEYS_NO_UPDATE_CHECK':'1','PYTHONPATH':str(sender)}
            first='GhostKeys CLI native.\nTwo  spaces.\nCafé ✓.';second='\nBatch  pause, café.\nDone.';expected='';results={}
            for phase,sample in [('character',first),('batch',second)]:
                app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps);wait(lambda:base.focus() and base.focus()[0]==pid,4)
                path=root/'input.txt';path.write_text(sample,encoding='utf-8')
                c.update(typing_mode='char' if phase=='character' else 'batch',frequency=5 if phase=='batch' else 0,pause_min=20,pause_max=40,random_pauses=True,mistakes=phase=='batch',mistake_rate=50,batch_size=16);store.save(c)
                cmd=[sys.executable,'-m','ghostkeys_cli_sender.cli','--config-dir',str(store.directory),'--host-fingerprint',fixture.fingerprint,'--quiet','send','--arm','--file',str(path)]
                run=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=25)
                if run.returncode:raise RuntimeError('Native typing blocked or failed: '+run.stderr.strip())
                expected+=sample;wait(lambda:(root/'received.txt').read_text(encoding='utf-8')==expected,3)
                actual=(root/'received.txt').read_bytes();assert actual==expected.encode()
                results[phase]={'cumulative_characters':len(expected),'exact_match':True,'expected_sha256':hashlib.sha256(expected.encode()).hexdigest(),'received_sha256':hashlib.sha256(actual).hexdigest()}
            result={'platform':'macOS','input_backend':'actual Quartz keyboard events into disposable native NSTextView','transport':'real restricted loopback SSH','results':results,'global_typing_preferences_changed':False,'cleanup_complete':True}
        finally:
            if fixture:fixture.close()
            if service:service.close()
            target.terminate();target.wait(timeout=5)
    print(json.dumps(result,indent=2))
    if args.report:Path(args.report).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
