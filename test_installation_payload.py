"""Installed sender must import without borrowing modules from its source tree."""
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

class InstallationPayloadTests(unittest.TestCase):
    def test_installed_entry_imports_from_isolated_payload(self):
        source=pathlib.Path(__file__).resolve().parent
        manifest=re.search(r'for file in (.*?); do', (source/'install.sh').read_text()).group(1)
        with tempfile.TemporaryDirectory() as temporary:
            stage=pathlib.Path(temporary)
            for name in shlex.split(manifest):
                if name.endswith('.py'):shutil.copy2(source/name,stage/name)
            result=subprocess.run([sys.executable,'-I','-c',
                'import sys;sys.path.insert(0,'+repr(str(stage))+');import mac_sender'],
                cwd=stage,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
