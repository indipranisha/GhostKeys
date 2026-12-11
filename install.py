#!/usr/bin/env python3
"""Install this CLI role into a private virtual environment; never requires sudo."""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import venv

ROLE = 'receiver'
def main():
    p=argparse.ArgumentParser();p.add_argument('--prefix');p.add_argument('--launcher-dir');p.add_argument('--dry-run',action='store_true');args=p.parse_args()
    if sys.version_info<(3,11):raise SystemExit('Python 3.11+ is required. Use python3.11/python3.13 or py -3.13.')
    root=Path(__file__).resolve().parent
    base=Path(os.environ.get('LOCALAPPDATA',Path.home()/'.local/share'))/'ghostkeys-cli'
    prefix=Path(args.prefix).expanduser().resolve() if args.prefix else base/ROLE
    executable=prefix/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    binary=prefix/('Scripts/ghostkeys-'+ROLE+'.exe' if os.name=='nt' else 'bin/ghostkeys-'+ROLE)
    launcher=(Path(os.environ.get('LOCALAPPDATA',Path.home()))/'GhostKeys/bin'/('ghostkeys-'+ROLE+'.cmd')) if os.name=='nt' else Path.home()/'.local/bin'/('ghostkeys-'+ROLE)
    if args.launcher_dir:launcher=Path(args.launcher_dir).expanduser().resolve()/launcher.name
    if args.dry_run:
        print(json.dumps({'role':ROLE,'environment':str(prefix),'source':str(root),'launcher':str(launcher)}));return
    if prefix.exists() and not (prefix/'pyvenv.cfg').exists():raise SystemExit('Prefix already exists and is not a virtual environment; choose a dedicated --prefix.')
    if launcher.exists() or launcher.is_symlink():
        expected='"'+str(binary)+'"' if os.name=='nt' else shlex.quote(str(binary))
        if not launcher.is_file() or expected not in launcher.read_text(errors='replace'):raise SystemExit('Launcher already exists and was not created by this installer; preserve it and choose another environment/PATH.')
    venv.EnvBuilder(with_pip=True).create(prefix)
    subprocess.run([str(executable),'-m','pip','install','--upgrade','pip'],check=True)
    subprocess.run([str(executable),'-m','pip','install','-e',str(root)],check=True)
    launcher.parent.mkdir(parents=True,exist_ok=True)
    if os.name=='nt':launcher.write_text('@"'+str(binary)+'" %*\r\n')
    else:
        launcher.write_text('#!/bin/sh\nexec '+shlex.quote(str(binary))+' "$@"\n');launcher.chmod(0o755)
    print('Installed GhostKeys '+ROLE.title()+' CLI. Launcher: '+str(launcher))
    print('Keep this source checkout for updates. Add the launcher directory to PATH, then run ghostkeys-'+ROLE+' --help.')
if __name__=='__main__':main()
