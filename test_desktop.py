import base64
import json
import os
from pathlib import Path
import plistlib
import shutil
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from button_icons import ICONS
import desktop

class LauncherTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.base=Path(self.temp.name).resolve();self.app=self.base/'application with spaces';self.app.mkdir()
  self.marker=self.app/'launched.json'
  (self.app/'VERSION').write_text('0.15.0\n')
  (self.app/'main.py').write_text('import json,sys\nfrom pathlib import Path\nPath(__file__).with_name("launched.json").write_text(json.dumps(sys.argv[1:]))\n')
  self.locations={'desktop':self.base/'Desktop','applications':self.base/'Applications'}
  (self.app/'app-icon.png').write_bytes(base64.b64decode(ICONS['application']))
 def test_beta_bundle_versions(self):
  self.assertEqual(desktop.mac_versions('1.0.0-beta'),('1.0.0','1.0.0b1'))
  self.assertEqual(desktop.mac_versions('1.0.0-beta.1'),('1.0.0','1.0.0b2'))
  self.assertEqual(desktop.mac_versions('0.16.0'),('0.16.0','0.16.0'))
 def test_linux_clickable_shortcut_quoting(self):
  with patch.object(desktop.sys,'platform','linux'),patch('subprocess.run'):
   desktop.install(self.app,'main.py','test',locations=self.locations)
  entry=self.locations['desktop']/'ghostkeys-test.desktop';text=entry.read_text()
  self.assertIn('Terminal=false',text);self.assertIn('Icon='+str(self.app/'app-icon.png'),text)
  command=next(line[5:] for line in text.splitlines() if line.startswith('Exec='))
  self.assertIn(str(self.app/'main.py'),shlex.split(command));self.assertTrue(os.access(entry,os.X_OK))
 def test_mac_application_link_launches_without_terminal(self):
  if sys.platform!='darwin' or not Path('app-icon.icns').exists():self.skipTest('Requires macOS role assets')
  shutil.copy('app-icon.icns',self.app/'app-icon.icns')
  desktop.install(self.app,'main.py','launcher-test',locations=self.locations)
  link=self.locations['desktop']/'GhostKeys Launcher-Test.app';self.assertTrue(link.is_symlink())
  with (link/'Contents/Info.plist').open('rb') as file:info=plistlib.load(file)
  self.assertEqual(info['CFBundleIconFile'],'app.icns')
  # Launch Services can fail its first registration attempt for a new temp bundle.
  # The marker, rather than open(1)'s exit code, proves the desktop link ran.
  for _ in range(3):
   result=subprocess.run(['open','-n','-W',str(link),'--args','argument with spaces'],capture_output=True,text=True,timeout=20)
   if self.marker.exists():break
  self.assertTrue(self.marker.exists(),f'Finder link did not launch: {result.stderr}')
  self.assertEqual(json.loads(self.marker.read_text()),['argument with spaces'])
 def test_windows_shortcut_launches_pythonw(self):
  if sys.platform!='win32' or not Path('app-icon.ico').exists():self.skipTest('Requires Windows role assets')
  shutil.copy('app-icon.ico',self.app/'app-icon.ico')
  desktop.install(self.app,'main.py','launcher-test',locations=self.locations)
  link=self.locations['desktop']/'GhostKeys Launcher-Test.lnk';self.assertTrue(link.exists())
  env={**os.environ,'HID_TEST_LINK':str(link)}
  result=subprocess.run(['powershell.exe','-NoProfile','-Command','$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:HID_TEST_LINK); $s.TargetPath; Start-Process -FilePath $env:HID_TEST_LINK -Wait'],env=env,capture_output=True,text=True,check=True,timeout=20)
  self.assertIn('pythonw.exe',result.stdout.lower())
  deadline=time.monotonic()+10
  while not self.marker.exists() and time.monotonic()<deadline:time.sleep(.05)
  self.assertTrue(self.marker.exists())
if __name__=='__main__':unittest.main()
