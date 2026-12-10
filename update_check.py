"""Non-blocking stable-release discovery from the public role tags."""
import json
import re
import time
import threading
import queue
from pathlib import Path
from updater import git, BRANCH, REPOSITORY, LEGACY_REPOSITORY, UpdateError

INTERVAL=6*60*60
RETRY=60

def stable_version(value):
    match=re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)',value)
    return tuple(map(int,match.groups())) if match else None

def check(app_dir):
    app=Path(app_dir)
    try:metadata=json.loads((app/'update-source.json').read_text())
    except (OSError,ValueError) as error:raise UpdateError('Automatic checks need the original installation checkout. Rerun this role’s installer once.') from error
    if metadata.get('branch')!=BRANCH:raise UpdateError('Update source belongs to another installation role.')
    source=Path(metadata['source']).resolve()
    remote=git(source,'config','--get','remote.origin.url')
    allowed={url for name in (REPOSITORY,LEGACY_REPOSITORY) for url in (f'https://github.com/{name}.git',f'https://github.com/{name}',f'git@github.com:{name}.git',f'ssh://git@github.com/{name}.git')}
    if remote not in allowed:raise UpdateError('Update checks require the official public repository.')
    # No fetch, checkout, merge, install or interaction with the typing connection.
    prefix=f'refs/tags/{BRANCH}/'
    refs=git(source,'ls-remote','--tags','--refs','origin',prefix+'v*',timeout=8)
    versions=[]
    for line in refs.splitlines():
        _, separator, ref=line.partition('\t')
        if separator and ref.startswith(prefix):
            versions.append(stable_version(ref[len(prefix):]))
    latest=max((v for v in versions if v is not None),default=None)
    current=stable_version((app/'VERSION').read_text().strip())
    if current is None:raise UpdateError('Automatic stable checks need a stable installed version.')
    return '.'.join(map(str,latest)) if latest and latest>current else None

def _check_in_background(checker,app_dir,events):
    # Worker threads must never own a Tk root/widget through a Watcher closure.
    try:events.put((checker(app_dir),None))
    except Exception as error:events.put((None,str(error)))

class Watcher:
    def __init__(self,root,button,app_dir=None,*,checker=check,clock=time.monotonic):
        self.root,self.button=root,button
        self.app_dir=Path(app_dir or Path(__file__).parent)
        self.checker,self.clock=checker,clock
        self.events=queue.Queue();self.next_check=0;self.running=False;self.closed=False;self.after_id=None
        root._update_watcher=self
        root.bind('<Destroy>',self.destroy,add='+')
        self.tick()
    def destroy(self,event):
        if event.widget is not self.root:return
        self.closed=True
        if self.after_id:
            try:self.root.after_cancel(self.after_id)
            except Exception:pass
            self.after_id=None
        root=self.root
        if getattr(root,'_update_watcher',None) is self:del root._update_watcher
        self.root=self.button=None  # Release GUI references on their owning thread.
    def request(self):
        if not self.running:self.next_check=0
    def tick(self):
        if self.closed:return
        try:
            result,error=self.events.get_nowait();self.running=False
            self.next_check=self.clock()+(RETRY if error else INTERVAL)
            # An offline retry cannot invalidate a release we already confirmed.
            if not error:self.root._available_update=result
            self.root._update_status.set(error or (f'Version {result} is available.' if result else 'Up to date.'))
            if getattr(self.button,'icon_only',False) and hasattr(self.button,'set_update_available'):
                self.button.set_update_available(bool(self.root._available_update))
            else:
                self.button.configure(text=('●' if self.root._available_update else '') if getattr(self.button,'icon_only',False) else ('About ●' if self.root._available_update else 'About'))
        except queue.Empty:pass
        if not self.running and self.clock()>=self.next_check:
            self.running=True
            threading.Thread(target=_check_in_background,args=(self.checker,self.app_dir,self.events),daemon=True).start()
        self.after_id=self.root.after(500,self.tick)

def attach(root,button):
    import tkinter as tk
    root._available_update=None
    root._update_status=tk.StringVar(root,value='Checking for updates…')
    return Watcher(root,button)
