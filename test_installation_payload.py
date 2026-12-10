"""A fresh installer payload must import without borrowing source-tree modules."""
import pathlib,re,shlex,shutil,subprocess,sys,tempfile,unittest
class InstallationPayloadTests(unittest.TestCase):
    def test_isolated_installer_payload(self):
        source=pathlib.Path(__file__).resolve().parent
        if (source/'install.ps1').exists():
            script=(source/'install.ps1').read_text()
            match=re.search(r"foreach\s*\(\$file\s+in\s+@\((.*?)\)\)",script,re.S|re.I)
            if match is None:match=re.search(r"\$files\s*=\s*@\((.*?)\)",script,re.S|re.I)
            self.assertIsNotNone(match,'Installer manifest must be explicit')
            names=re.findall(r"'([^']+)'",match.group(1))
        else:
            script=(source/'install.sh').read_text()
            match=re.search(r'for file in (.*?); do',script,re.S)
            self.assertIsNotNone(match)
            names=shlex.split(match.group(1))
        self.assertTrue({'app_support.py','usage_metrics.py','analytics-stream.json'}.issubset(names))
        from updater import BRANCH
        entry='mac_sender' if BRANCH=='sender-macos' else 'linux_sender' if BRANCH.startswith('sender') else 'receiver'
        with tempfile.TemporaryDirectory() as tmp:
            stage=pathlib.Path(tmp)
            for name in names:
                self.assertTrue((source/name).is_file(),name)
                shutil.copy2(source/name,stage/name)
            result=subprocess.run([sys.executable,'-I','-c','import sys;sys.path.insert(0,'+repr(tmp)+');import '+entry],cwd=tmp,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
