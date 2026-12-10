"""Candidate downloads must contain this source and never private checkout state."""
import json,pathlib,subprocess,tempfile,unittest,zipfile
from prepare_candidate import build,payload_files
class CandidatePackagingTests(unittest.TestCase):
 def test_candidate_snapshot_is_role_locked_and_excludes_private_files(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);source=root/'source';source.mkdir();output=root/'downloads'
   for name,text in {'VERSION':'2.4.0\n','updater.py':"BRANCH = 'sender-windows'\n",'app_support.py':'# fixture','usage_metrics.py':'# fixture','analytics-stream.json':'{}','install.ps1':'# fixture','README.md':'Guide','.env':'Never package','private.key':'Never package','update-source.json':'Never package'}.items():(source/name).write_text(text)
   (source/'app_support.py').chmod(0o755)
   secret=root/'outside.md';secret.write_text('Never follow');helpdir=source/'docs/knowledgebase';helpdir.mkdir(parents=True);(helpdir/'secret.md').symlink_to(secret);(helpdir/'safe.md').write_text('Offline Help')
   path=build(source,output)
   with zipfile.ZipFile(path) as archive:
    self.assertIsNone(archive.testzip());names=archive.namelist()
    self.assertFalse(any(n.endswith(('/.env','/private.key','/update-source.json','/secret.md')) for n in names))
    archive.extractall(root/'expanded')
   extracted=root/'expanded'/path.stem/'source'
   manifest=json.loads((extracted/'CANDIDATE_BUILD.json').read_text());self.assertFalse(manifest['published']);self.assertEqual(manifest['role'],'sender-windows')
   result=subprocess.check_output(['git','-C',str(extracted),'config','--get','remote.origin.url'],text=True).strip();self.assertEqual(result,'https://github.com/indipranisha/GhostKeys.git')
   self.assertEqual(subprocess.check_output(['git','-C',str(extracted),'status','--porcelain'],text=True),'')
   self.assertTrue((extracted/'docs/knowledgebase/safe.md').is_file())
