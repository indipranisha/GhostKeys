"""Prepare an unpublished source installer; never download the published runtime.

macOS emits an unsigned setup PKG, Windows/Linux emit click/terminal ZIPs.
Dependencies still require the documented OS prerequisites and internet access.
The private source snapshot contains only approved runtime/docs and a new local
Git history for role-locked future updates. It contains no original Git history,
credentials, application settings, signing keys or build caches.
"""
import argparse,hashlib,json,os,plistlib,shutil,subprocess,tempfile,zipfile
from pathlib import Path

EXACT={'VERSION','LICENSE','NOTICE','ICON_SOURCES.json','analytics-stream.json','install.sh','install.ps1','setup.sh','setup.ps1','requirements.txt'}
SUFFIX={'.md','.png','.svg','.ico','.icns'}
def payload_files(source):
    files=[]
    for path in source.iterdir():
        if not path.is_file() or path.is_symlink():continue
        if path.name in EXACT or path.suffix in SUFFIX or path.name.startswith('requirements-') or (path.suffix=='.py' and not path.name.startswith('test_')):
            files.append(path)
    help_root=source/'docs/knowledgebase'
    if help_root.exists():
        files += [p for p in help_root.rglob('*.md') if p.is_file() and not any((source/Path(*p.relative_to(source).parts[:n])).is_symlink() for n in range(1,len(p.relative_to(source).parts)+1))]
    return sorted(files)
def run(args,**kwargs):return subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kwargs)
def build(source,output):
    source=Path(source).resolve();output=Path(output).resolve();output.mkdir(parents=True,exist_ok=True)
    # Import only the branch constant, never execute application startup.
    import ast
    tree=ast.parse((source/'updater.py').read_text())
    role=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BRANCH' for t in node.targets))
    version=(source/'VERSION').read_text().strip();name='GhostKeys-'+role+'-'+version+'-CANDIDATE'
    with tempfile.TemporaryDirectory(prefix='ghostkeys-candidate-') as tmp:
        root=Path(tmp);bundle=root/name;runtime=bundle/'source';runtime.mkdir(parents=True)
        hashes={}
        for path in payload_files(source):
            relative=path.relative_to(source);target=runtime/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
            hashes[str(relative)]=hashlib.sha256(target.read_bytes()).hexdigest()
        (runtime/'CANDIDATE_BUILD.json').write_text(json.dumps({'role':role,'version':version,'published':False,'files':hashes},indent=2)+'\n')
        env={**os.environ,'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull}
        def git(*args):return run(['git','-C',str(runtime),*args],env=env)
        git('init','-b',role);git('config','user.name','GhostKeys Local Candidate');git('config','user.email','candidate@ghostkeys.invalid');git('config','core.autocrlf','false');git('config','core.filemode','false')
        git('remote','add','origin','https://github.com/indipranisha/GhostKeys.git');git('add','.');git('-c','commit.gpgsign=false','commit','-m','Unpublished candidate snapshot')
        title=role.split('-')[0].title()
        (bundle/'READ-ME-FIRST.txt').write_text(f'GhostKeys {title} {version} — UNPUBLISHED CANDIDATE\n\nNot a stable release. Preserve current settings and editor text before installing.\nRead source/HOW_TO_INSTALL.md for prerequisites, permissions and known limits.\nDependencies require internet access. Keep the extracted source folder for future updates.\nUse Install Candidate.command on macOS, Install Candidate.cmd on Windows, or bash "Install Candidate.sh" on Linux.\nWindows Receiver requires Administrator. Mac setup PKG is unsigned and not notarized.\nCross-platform and physical-device acceptance remain release gates.\n')
        if role.endswith('windows'):
            (bundle/'Install Candidate.cmd').write_bytes(b'@echo off\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0source\\install.ps1"\r\npause\r\n')
        elif role.endswith('linux'):
            launcher=bundle/'Install Candidate.sh';launcher.write_text('#!/usr/bin/env bash\nset -euo pipefail\ncd -- "$(dirname -- "${BASH_SOURCE[0]}")/source"\nexec bash ./install.sh\n');launcher.chmod(0o755)
        else:
            # Persist a user-owned snapshot, so future in-app Git operations work
            # even when setup is launched from a root-owned /Applications PKG.
            launcher=bundle/'Install Candidate.command'
            launcher.write_text('#!/bin/bash\nset -euo pipefail\nbase="$HOME/Library/Application Support/GhostKeys/CandidateSources"\nmkdir -p "$base"\nsource_dir="$(mktemp -d "$base/'+role+'.XXXXXX")"\ncp -R "$(dirname "$0")/source/." "$source_dir/"\ncd "$source_dir"\nexec bash ./install.sh\n');launcher.chmod(0o755)
        zip_path=output/(name+'.zip')
        with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(bundle.rglob('*')):
                if path.is_file():archive.write(path,path.relative_to(root))
        with zipfile.ZipFile(zip_path) as archive:
            if archive.testzip():raise RuntimeError('Corrupt candidate archive')
            if not any(n.endswith('/source/app_support.py') for n in archive.namelist()):raise RuntimeError('Missing profile/help support')
        if role.endswith('macos'):
            stage=root/'pkg-root';contents=stage/f'Applications/GhostKeys {title} Candidate Setup.app/Contents'
            (contents/'MacOS').mkdir(parents=True);resources=contents/'Resources';shutil.copytree(bundle,resources)
            exe=contents/'MacOS/setup';exe.write_text('#!/bin/sh\nexec /usr/bin/open -a Terminal "$(dirname "$0")/../Resources/Install Candidate.command"\n');exe.chmod(0o755)
            with (contents/'Info.plist').open('wb') as f:plistlib.dump({'CFBundleIdentifier':'dev.ghostkeys.candidate.'+role,'CFBundleName':f'GhostKeys {title} Candidate Setup','CFBundleExecutable':'setup','CFBundlePackageType':'APPL','CFBundleShortVersionString':version,'CFBundleVersion':version},f)
            pkg=output/(name+'-UNSIGNED.pkg')
            run(['pkgbuild','--root',str(stage),'--identifier','dev.ghostkeys.candidate.'+role,'--version',version,'--install-location','/',str(pkg)])
            listing=run(['pkgutil','--payload-files',str(pkg)],text=True).stdout
            if 'source/app_support.py' not in listing or 'Install Candidate.command' not in listing:raise RuntimeError('Incomplete PKG payload')
    return zip_path
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output');parser.add_argument('--source',default=str(Path(__file__).resolve().parent));args=parser.parse_args();print(build(args.source,args.output))
