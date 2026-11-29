"""Install a per-user GUI launcher. Invoked by the platform installers."""
import os
from pathlib import Path
import plistlib
import shlex
import sys

def install(app_dir, entry, role):
    app_dir=Path(app_dir).resolve()
    name='SSH HID Keyboard '+role.title()
    if sys.platform=='darwin':
        base=Path('/Applications') if os.access('/Applications',os.W_OK) else Path.home()/'Applications'
        bundle=base/(name+'.app');contents=bundle/'Contents';macos=contents/'MacOS';macos.mkdir(parents=True,exist_ok=True)
        launcher=macos/'launch'
        launcher.write_text('#!/bin/sh\nexec '+shlex.quote(sys.executable)+' '+shlex.quote(str(app_dir/entry))+' >> '+shlex.quote(str(app_dir/'application.log'))+' 2>&1\n')
        launcher.chmod(0o755)
        version=(app_dir/'VERSION').read_text().strip()
        with (contents/'Info.plist').open('wb') as file:
            plistlib.dump(dict(CFBundleName=name,CFBundleDisplayName=name,CFBundleIdentifier='io.sshhidkeyboard.'+role,CFBundleExecutable='launch',CFBundlePackageType='APPL',CFBundleShortVersionString=version,CFBundleVersion=version,NSHighResolutionCapable=True),file)
        print('Application:',bundle)
    elif sys.platform=='win32':
        import subprocess
        python=Path(sys.executable).with_name('pythonw.exe')
        target=app_dir/(role+'.vbs')
        def vb(value):return '"'+str(value).replace('"','""')+'"'
        command='"'+str(python)+'" "'+str(app_dir/entry)+'"'
        target.write_text('CreateObject("WScript.Shell").Run '+vb(command)+', 0, False\r\n')
        # PowerShell handles Unicode paths and creates native Desktop/Start Menu shortcuts.
        script='''$shell=New-Object -ComObject WScript.Shell
foreach ($folder in @([Environment]::GetFolderPath('Desktop'),(Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs'))) {
$shortcut=$shell.CreateShortcut((Join-Path $folder $env:HID_SHORTCUT_NAME))
$shortcut.TargetPath=(Join-Path $env:WINDIR 'System32\\wscript.exe')
$shortcut.Arguments='"'+$env:HID_VBS+'"'
$shortcut.WorkingDirectory=$env:HID_APP_DIR
$shortcut.Save()
}'''
        env={**os.environ,'HID_SHORTCUT_NAME':name+'.lnk','HID_VBS':str(target),'HID_APP_DIR':str(app_dir)}
        subprocess.run(['powershell.exe','-NoProfile','-Command',script],env=env,check=True)
    else:
        def quote(value):return '"'+str(value).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$').replace('%','%%')+'"'
        text='[Desktop Entry]\nType=Application\nName='+name+'\nExec='+quote(sys.executable)+' '+quote(app_dir/entry)+'\nTerminal=false\nCategories=Utility;Accessibility;\n'
        applications=Path.home()/'.local/share/applications';applications.mkdir(parents=True,exist_ok=True)
        (applications/('ssh-hid-'+role+'.desktop')).write_text(text)
        import subprocess
        try: desktop=Path(subprocess.check_output(['xdg-user-dir','DESKTOP'],text=True).strip())
        except (OSError,subprocess.CalledProcessError):desktop=Path.home()/'Desktop'
        desktop.mkdir(parents=True,exist_ok=True);shortcut=desktop/('ssh-hid-'+role+'.desktop');shortcut.write_text(text);shortcut.chmod(0o755)
        print('Desktop launcher:',shortcut,'(your desktop may ask you to allow launching it once)')

if __name__=='__main__':install(*sys.argv[1:])
