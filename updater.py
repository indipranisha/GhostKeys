"""Role-locked updates from the official Git remote without changing the user's checkout."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading

BRANCH = 'receiver-windows'
REPOSITORY = 'indipranisha/GhostKeys'
LEGACY_REPOSITORY = 'indipranisha/ssh-hid-keyboard'

class UpdateError(Exception): pass

def run_process(*args,**kwargs):
    if os.name=='nt':kwargs.setdefault('creationflags',subprocess.CREATE_NO_WINDOW)
    return subprocess.run(*args,**kwargs)

def git(source, *args, timeout=120):
    env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never','GH_PROMPT_DISABLED':'1','GIT_SSH_COMMAND':'ssh -o BatchMode=yes'}
    try:
        result=run_process(['git','-C',str(source),*args],env=env,capture_output=True,text=True,timeout=timeout)
    except (OSError,subprocess.TimeoutExpired) as error:
        raise UpdateError('Git is unavailable or timed out. Check Git installation and network access.') from error
    if result.returncode:
        raise UpdateError('Git '+('fetch' if args[0]=='-c' else args[0])+' failed. Check public GitHub access and network connectivity.')
    return result.stdout.strip()

def validate(source):
    source=Path(source).resolve()
    remote=git(source,'config','--get','remote.origin.url')
    allowed={url for name in (REPOSITORY,LEGACY_REPOSITORY) for url in (f'https://github.com/{name}.git',f'https://github.com/{name}',f'git@github.com:{name}.git',f'ssh://git@github.com/{name}.git')}
    if remote not in allowed: raise UpdateError('Update source must use the official public GitHub repository as origin.')
    return source

def register(source, app_dir=None):
    source=validate(source)
    app=Path(app_dir or Path(__file__).resolve().parent)
    (app/'update-source.json').write_text(json.dumps({'source':str(source),'branch':BRANCH},indent=2)+'\n')

def version_number(value):
    match=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)',value.strip())
    return tuple(map(int,match.groups())) if match else None

def run(app_dir, report):
    if sys.version_info < (3,11):
        raise UpdateError('GhostKeys 2 requires Python 3.11+ with Tk. Upgrade Python and rerun the role installer; existing application files and settings are unchanged.')
    app=Path(app_dir).resolve()
    try: metadata=json.loads((app/'update-source.json').read_text())
    except (OSError,ValueError): raise UpdateError('Update source is missing. Pull and rerun this branch’s installer once to enable in-app updates.')
    if metadata.get('branch') != BRANCH: raise UpdateError('Update metadata belongs to a different role; rerun the correct installer.')
    source=validate(metadata['source'])
    if git(source,'status','--porcelain'):
        report('Local checkout changes are preserved; installing from an isolated official snapshot…')
    if source==app: raise UpdateError('Run the app from its installed desktop launcher, then update; the installation must be separate from its source checkout.')
    remote=git(source,'config','--get','remote.origin.url')
    if LEGACY_REPOSITORY in remote:
        git(source,'remote','set-url','origin',remote.replace(LEGACY_REPOSITORY,REPOSITORY))
    report(f'Fetching {BRANCH}…')
    git(source,'-c','credential.helper=','-c','http.https://github.com/.extraHeader=','fetch',f'https://github.com/{REPOSITORY}.git',f'+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}')
    remote=git(source,'rev-parse',f'origin/{BRANCH}')
    published=git(source,'show',f'{remote}:VERSION')
    try: installed=(app/'VERSION').read_text().strip()
    except OSError: raise UpdateError('Installed version is missing; rerun the role installer.') from None
    latest_version=version_number(published);installed_version=version_number(installed)
    if latest_version is None or installed_version is None:raise UpdateError('Cannot compare installed and published versions.')
    if latest_version<=installed_version:return f'Installed {installed} is up to date; no files changed.'
    with tempfile.TemporaryDirectory(prefix='ghostkeys-role-') as temporary:
        snapshot=Path(temporary)/'role'
        git(source,'worktree','add','--detach',str(snapshot),remote)
        try:return install_snapshot(snapshot,app,report)
        finally:git(source,'worktree','remove','--force',str(snapshot))

def install_snapshot(source,app,report):
    report('Validating downloaded files…')
    names=git(source,'ls-files').splitlines()
    runtime=[name for name in names if '/' not in name and (name.endswith('.md') or name in ('RELEASE_2.4.0.md','RELEASE_2.3.1.md','RELEASE_2.3.0.md','BATCH_PROTOCOL.md','BATCH_BUILD_REPORT.md','IOS_HARDWARE_TESTING.md','README.md','CHANGELOG.md','VERSION','THIRD_PARTY_NOTICES.md','ICON_SOURCES.json','app-icon.png','app-icon.ico','app-icon.icns','ghostkeys-logo.png','ghostkeys-logo.svg','BRAND.md','TEST_REPORT.md','INSTALLATION.md') or name.startswith('requirements-') or (name.endswith('.py') and not name.startswith(('test_','setup'))))]
    # Only tracked Markdown guides below this fixed subtree are update payloads.
    # Never copy arbitrary nested files or follow a source/destination symlink.
    runtime += [name for name in names if name.startswith('docs/knowledgebase/') and name.endswith('.md')]
    if 'analytics-stream.json' in names: runtime.append('analytics-stream.json')
    required=['VERSION','updater.py','desktop.py','requirements-app.txt',('mac_sender.py' if BRANCH=='sender-macos' else 'linux_sender.py') if BRANCH.startswith('sender') else 'receiver.py']
    entry=required[-1]
    if (source/entry).is_file() and 'from app_support import' in (source/entry).read_text():
        required += ['app_support.py','usage_metrics.py','analytics-stream.json']
    if any(name not in runtime for name in required): raise UpdateError('Downloaded branch is missing required application files. Installation unchanged.')
    for name in runtime:
        path=source/name
        relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts: raise UpdateError('Unsupported update path.')
        if any((source/Path(*relative.parts[:n])).is_symlink() for n in range(1,len(relative.parts)+1)) or not path.is_file():
            raise UpdateError('Unsupported update file: '+name)
        destination=app/name
        if any((app/Path(*relative.parts[:n])).is_symlink() for n in range(1,len(relative.parts)+1)):
            raise UpdateError('Unsupported installed update path: '+name)
        if name.endswith('.py'):
            try: compile(path.read_text(),name,'exec')
            except (SyntaxError,UnicodeError) as error: raise UpdateError('Downloaded code is invalid. Installation unchanged.') from error
    downloaded=(source/'updater.py').read_text()
    if f"BRANCH = {BRANCH!r}" not in downloaded: raise UpdateError('Downloaded updater has the wrong role. Installation unchanged.')
    report('Installing application dependencies…')
    for requirement in ('requirements-app.txt','requirements-mac.txt'):
        if requirement not in runtime: continue
        try:
            result=run_process([sys.executable,'-m','pip','install','--disable-pip-version-check','--upgrade','--upgrade-strategy','eager','-r',str(source/requirement)],capture_output=True,text=True,timeout=300)
        except (OSError,subprocess.TimeoutExpired) as error: raise UpdateError('Dependency installation failed or timed out. Restart the app before retrying.') from error
        if result.returncode: raise UpdateError('Dependency installation failed. Check internet access and rerun the installer if system packages are needed.')
    report('Installing files…')
    with tempfile.TemporaryDirectory(prefix='hid-update-',dir=app) as backup_dir:
        backup=Path(backup_dir)
        existed=[]
        for name in runtime:
            if (app/name).exists():
                (backup/name).parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(app/name,backup/name);existed.append(name)
        try:
            for name in runtime:
                staged=app/(name+'.update');staged.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(source/name,staged);os.replace(staged,app/name)
            result=run_process([sys.executable,str(app/'desktop.py'),str(app),('mac_sender.py' if BRANCH=='sender-macos' else 'linux_sender.py') if BRANCH.startswith('sender') else 'receiver.py','sender' if BRANCH.startswith('sender') else 'receiver'],capture_output=True,text=True,timeout=60)
            if result.returncode: raise UpdateError('Desktop launcher refresh failed; application files restored. Rerun the installer.')
        except Exception:
            for name in runtime:
                if name in existed: shutil.copy2(backup/name,app/name)
                else: (app/name).unlink(missing_ok=True)
                (app/(name+'.update')).unlink(missing_ok=True)
            raise
    version=(app/'VERSION').read_text().strip()
    return f'Installed {version} from {BRANCH}. Quit and reopen the application to use the update.'

def start(app_dir, events):
    def worker():
        try:
            result=run(app_dir,lambda message:events.put(('update_progress',message)))
            events.put(('update_done',result))
        except Exception as error: events.put(('update_error',str(error)))
    threading.Thread(target=worker,daemon=True).start()

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--register': register(sys.argv[2])
    else: raise SystemExit('This module is used by the application Update button or installer --register SOURCE.')
