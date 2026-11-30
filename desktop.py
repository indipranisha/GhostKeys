"""Install a per-user GUI launcher. Invoked by the platform installers."""
import os
from pathlib import Path
import plistlib
import shlex
import sys
import shutil

def mac_versions(version):
    """Keep SemVer in the app, use Apple's numeric/beta bundle format."""
    import re
    match=re.fullmatch(r'(\d+\.\d+\.\d+)(?:-beta(?:\.(\d+))?)?',version)
    if not match:raise ValueError('Unsupported application version: '+version)
    base=match.group(1)
    return base,base+('b'+str(int(match.group(2) or '0')+1) if '-beta' in version else '')

def install(app_dir, entry, role, *, locations=None):
    locations=locations or {}
    app_dir=Path(app_dir).resolve()
    from brand import write_icons
    write_icons(app_dir)
    name='GhostKeys '+role.title()
    if sys.platform=='darwin':
        base=Path('/Applications') if os.access('/Applications',os.W_OK) else Path.home()/'Applications'
        base=Path(locations.get('applications',base))
        bundle=base/(name+'.app');contents=bundle/'Contents';macos=contents/'MacOS';macos.mkdir(parents=True,exist_ok=True)
        launcher=macos/'launch'
        launcher.write_text('#!/bin/sh\nexec '+shlex.quote(sys.executable)+' '+shlex.quote(str(app_dir/entry))+' "$@" >> '+shlex.quote(str(app_dir/'application.log'))+' 2>&1\n')
        launcher.chmod(0o755)
        resources=contents/'Resources';resources.mkdir(exist_ok=True)
        shutil.copy2(app_dir/'app-icon.icns',resources/'app.icns')
        desktop=Path(locations.get('desktop',Path.home()/'Desktop'));desktop.mkdir(parents=True,exist_ok=True)
        link=desktop/(name+'.app')
        if link.is_symlink():link.unlink()
        if not link.exists():link.symlink_to(bundle,target_is_directory=True)
        old_link=desktop/('SSH HID Keyboard '+role.title()+'.app')
        if old_link.is_symlink() and old_link.resolve()==(base/('SSH HID Keyboard '+role.title()+'.app')).resolve():old_link.unlink()
        old_bundle=base/('SSH HID Keyboard '+role.title()+'.app')
        old_launch=old_bundle/'Contents/MacOS/launch'
        if old_launch.is_file() and str(app_dir) in old_launch.read_text():shutil.rmtree(old_bundle)
        version=(app_dir/'VERSION').read_text().strip()
        short_version,build_version=mac_versions(version)
        with (contents/'Info.plist').open('wb') as file:
            plistlib.dump(dict(CFBundleName=name,CFBundleDisplayName=name,CFBundleIdentifier='io.sshhidkeyboard.'+role,CFBundleIconFile='app.icns',CFBundleExecutable='launch',CFBundlePackageType='APPL',CFBundleShortVersionString=short_version,CFBundleVersion=build_version,NSHighResolutionCapable=True),file)
        print('Application:',bundle)
    elif sys.platform=='win32':
        import subprocess
        python=Path(sys.executable).with_name('pythonw.exe')
        # Native shortcut targets pythonw directly, with no console or VBScript dependency.
        script="""$shell=New-Object -ComObject WScript.Shell
$desktop=if($env:HID_DESKTOP){$env:HID_DESKTOP}else{[Environment]::GetFolderPath('Desktop')}
$menu=if($env:HID_MENU){$env:HID_MENU}else{Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs'}
foreach ($folder in @($desktop,$menu)) {
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$shortcut=$shell.CreateShortcut((Join-Path $folder $env:HID_SHORTCUT_NAME))
$shortcut.TargetPath=$env:HID_PYTHON
$shortcut.Arguments='"'+$env:HID_ENTRY+'"'
$shortcut.WorkingDirectory=$env:HID_APP_DIR
$shortcut.IconLocation=$env:HID_ICON
$shortcut.Save()
$old=Join-Path $folder $env:HID_OLD_SHORTCUT
if(Test-Path $old){$prior=$shell.CreateShortcut($old);if($prior.TargetPath -eq $env:HID_PYTHON -and $prior.Arguments -eq $shortcut.Arguments){Remove-Item $old}}
}"""
        env={**os.environ,'HID_OLD_SHORTCUT':'SSH HID Keyboard '+role.title()+'.lnk','HID_SHORTCUT_NAME':name+'.lnk','HID_PYTHON':str(python),'HID_ENTRY':str(app_dir/entry),'HID_APP_DIR':str(app_dir),'HID_ICON':str(app_dir/'app-icon.ico')+',0','HID_DESKTOP':str(locations.get('desktop','')),'HID_MENU':str(locations.get('applications',''))}
        subprocess.run(['powershell.exe','-NoProfile','-Command',script],env=env,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    else:
        def quote(value):return '"'+str(value).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$').replace('%','%%')+'"'
        text='[Desktop Entry]\nType=Application\nName='+name+'\nExec='+quote(sys.executable)+' '+quote(app_dir/entry)+'\nIcon='+str(app_dir/'app-icon.png')+'\nTerminal=false\nCategories=Utility;Accessibility;\n'
        applications=Path(locations.get('applications',Path.home()/'.local/share/applications'));applications.mkdir(parents=True,exist_ok=True)
        (applications/('ghostkeys-'+role+'.desktop')).write_text(text)
        import subprocess
        try: desktop=Path(locations['desktop']) if 'desktop' in locations else Path(subprocess.check_output(['xdg-user-dir','DESKTOP'],text=True).strip())
        except (OSError,subprocess.CalledProcessError):desktop=Path.home()/'Desktop'
        desktop.mkdir(parents=True,exist_ok=True);shortcut=desktop/('ghostkeys-'+role+'.desktop');shortcut.write_text(text);shortcut.chmod(0o755)
        try:subprocess.run(['gio','set',str(shortcut),'metadata::trusted','true'],capture_output=True,timeout=5)
        except (OSError,subprocess.TimeoutExpired):pass
        for folder in (applications,desktop):
            old=folder/('ssh-hid-'+role+'.desktop')
            if old.is_file() and 'Name=SSH HID Keyboard ' in old.read_text() and str(app_dir) in old.read_text():old.unlink()
        print('Desktop launcher:',shortcut,'(your desktop may ask you to allow launching it once)')

if __name__=='__main__':install(*sys.argv[1:])
