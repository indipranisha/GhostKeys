import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import updater

class BootstrapTests(unittest.TestCase):
 def test_fresh_cache_preserves_existing_checkout_and_uses_public_clone(self):
  root=Path(__file__).parent
  extension='command' if updater.BRANCH.endswith('macos') else 'sh'
  script=root/('Install GhostKeys '+updater.BRANCH.split('-')[0].title()+'.'+extension)
  with tempfile.TemporaryDirectory() as folder:
   folder=Path(folder);cache=folder/'cache';old=cache/updater.BRANCH;old.mkdir(parents=True)
   (old/'local-edit.txt').write_text('preserve')
   binary=folder/'bin';binary.mkdir();fake=binary/'git'
   fake.write_text('#!/usr/bin/env python3\nimport os,pathlib,sys,json\na=sys.argv[1:]\nassert "clone" in a and "credential.helper=" in a\nassert "https://github.com/indipranisha/GhostKeys.git" in a\np=pathlib.Path(a[-1]);p.mkdir(exist_ok=True)\n(p/"install.sh").write_text("#!/bin/sh\\necho fixture-install\\n")\n')
   fake.chmod(0o755)
   env={**os.environ,'PATH':str(binary)+os.pathsep+os.environ['PATH'],'GHOSTKEYS_SOURCE_CACHE':str(cache)}
   result=subprocess.run(['bash',str(script)],env=env,capture_output=True,text=True)
   self.assertEqual(result.returncode,0,result.stderr)
   self.assertEqual((old/'local-edit.txt').read_text(),'preserve')
   self.assertIn('fixture-install',result.stdout)
   self.assertEqual(len(list(cache.iterdir())),2)
