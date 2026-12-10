"""Offline integration tests with a local Git remote and isolated installation."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import updater

def command(*args):return subprocess.check_output(args,text=True,stderr=subprocess.DEVNULL).strip()

class UpdaterTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        root=Path(self.temp.name);self.source=root/'checkout';self.app=root/'installed';self.remote=root/'remote.git'
        self.source.mkdir();self.app.mkdir()
        command('git','init','--bare',str(self.remote));command('git','init','-b',updater.BRANCH,str(self.source))
        self.git('config','user.name','Fixture');self.git('config','user.email','fixture@example.invalid')
        self.git('remote','add','origin','https://github.com/'+updater.REPOSITORY+'.git')
        self.git('config',f'url.{self.remote}.insteadOf','https://github.com/'+updater.REPOSITORY+'.git')
        files={'VERSION':'99.0.0\n','updater.py':f'BRANCH = {updater.BRANCH!r}\n','desktop.py':'# fixture\n','requirements-app.txt':'',('mac_sender.py' if updater.BRANCH=='sender-macos' else 'linux_sender.py') if updater.BRANCH.startswith('sender') else 'receiver.py':'# fixture\n'}
        for name,value in files.items():(self.source/name).write_text(value)
        self.git('add','.');self.git('commit','-m','fixture');self.git('push','-u','origin',updater.BRANCH)
        (self.app/'VERSION').write_text('0.0.0\n');(self.app/'receiver-token').write_text('preserve-this-secret')
        updater.register(self.source,self.app)
    def git(self,*args):return command('git','-C',str(self.source),*args)
    def run_update(self,desktop_result=0):
        real_run=subprocess.run
        def execute(args,**kwargs):
            if args[0]=='git':return real_run(args,**kwargs)
            return subprocess.CompletedProcess(args,desktop_result if str(args[1]).endswith('desktop.py') else 0,'','')
        with patch.object(updater.subprocess,'run',side_effect=execute):return updater.run(self.app,lambda message:None)
    def test_unsupported_python_preserves_source_and_installation(self):
        head=self.git('rev-parse','HEAD')
        with patch.object(updater.sys,'version_info',(3,10,99)), patch.object(updater,'git') as git_call:
            with self.assertRaisesRegex(updater.UpdateError,'Python 3.11'):
                updater.run(self.app,lambda message:None)
            git_call.assert_not_called()
        self.assertEqual(head,self.git('rev-parse','HEAD'))
        self.assertEqual((self.app/'VERSION').read_text(),'0.0.0\n')
        self.assertEqual((self.app/'receiver-token').read_text(),'preserve-this-secret')

    def test_update_and_preserve_secrets(self):
        result=self.run_update()
        self.assertIn('99.0.0',result);self.assertEqual((self.app/'VERSION').read_text(),'99.0.0\n')
        self.assertEqual((self.app/'receiver-token').read_text(),'preserve-this-secret')
    def test_fetches_new_remote_commit(self):
        other=Path(self.temp.name)/'publisher'
        command('git','clone','--branch',updater.BRANCH,str(self.remote),str(other))
        command('git','-C',str(other),'config','user.name','Fixture')
        command('git','-C',str(other),'config','user.email','fixture@example.invalid')
        (other/'VERSION').write_text('100.0.0\n')
        command('git','-C',str(other),'add','.')
        command('git','-C',str(other),'commit','-m','remote advance')
        command('git','-C',str(other),'push','origin',updater.BRANCH)
        self.assertIn('100.0.0',self.run_update())
        self.assertEqual((self.source/'VERSION').read_text(),'99.0.0\n')
        self.assertEqual((self.app/'VERSION').read_text(),'100.0.0\n')

    def test_dirty_tracked_and_untracked_files_are_preserved(self):
        (self.source/'VERSION').write_text('private local edit')
        (self.source/'untracked-note.txt').write_text('preserve this')
        before=self.git('status','--porcelain')
        self.assertIn('99.0.0',self.run_update())
        self.assertEqual((self.source/'VERSION').read_text(),'private local edit')
        self.assertEqual((self.source/'untracked-note.txt').read_text(),'preserve this')
        self.assertEqual(before,self.git('status','--porcelain'))
        self.assertEqual((self.app/'VERSION').read_text(),'99.0.0\n')
    def test_other_branch_updates_without_switching_checkout(self):
        self.git('checkout','-b','other-work')
        before=self.git('rev-parse','HEAD')
        self.assertIn('99.0.0',self.run_update())
        self.assertEqual(self.git('branch','--show-current'),'other-work')
        self.assertEqual(self.git('rev-parse','HEAD'),before)
        self.assertEqual(self.git('status','--porcelain'),'')
    def test_newer_local_test_build_is_not_downgraded(self):
        (self.app/'VERSION').write_text('100.0.0\n')
        self.assertIn('no files changed',self.run_update())
        self.assertEqual((self.app/'VERSION').read_text(),'100.0.0\n')
        self.assertFalse((self.app/'receiver.py').exists())
    def test_wrong_origin_rejected(self):
        self.git('config','remote.origin.url','https://example.invalid/other.git')
        with self.assertRaisesRegex(updater.UpdateError,'official public'):self.run_update()
    def test_renamed_repository_migrates_official_legacy_origin(self):
        self.git('remote','set-url','origin','https://github.com/'+updater.LEGACY_REPOSITORY+'.git')
        self.assertIn('99.0.0',self.run_update())
        self.assertEqual(self.git('config','--get','remote.origin.url'),'https://github.com/'+updater.REPOSITORY+'.git')
    def test_local_commits_are_not_executed_or_overwritten(self):
        (self.source/'VERSION').write_text('local');self.git('add','.');self.git('commit','-m','local')
        head=self.git('rev-parse','HEAD')
        self.assertIn('99.0.0',self.run_update())
        self.assertEqual(self.git('rev-parse','HEAD'),head)
        self.assertEqual((self.source/'VERSION').read_text(),'local')
    def test_failed_launcher_restores_files(self):
        with self.assertRaisesRegex(updater.UpdateError,'restored'):self.run_update(desktop_result=1)
        self.assertEqual((self.app/'VERSION').read_text(),'0.0.0\n')
        self.assertFalse((self.app/'receiver.py').exists());self.assertFalse((self.app/'linux_sender.py').exists())
    def test_missing_metadata(self):
        (self.app/'update-source.json').unlink()
        with self.assertRaisesRegex(updater.UpdateError,'source is missing'):self.run_update()

    def add_guides(self):
        guide=self.source/'docs/knowledgebase/start.md';guide.parent.mkdir(parents=True);guide.write_text('Candidate help')
        (self.source/'analytics-stream.json').write_text('{"branch":"fixture"}')
        (self.source/'docs/private.txt').write_text('Do not copy')
        self.git('add','.');self.git('commit','-m','guides');self.git('push','origin',updater.BRANCH)
    def test_update_installs_nested_guides_and_metadata_only(self):
        self.add_guides();self.run_update()
        self.assertEqual((self.app/'docs/knowledgebase/start.md').read_text(),'Candidate help')
        self.assertTrue((self.app/'analytics-stream.json').exists())
        self.assertFalse((self.app/'docs/private.txt').exists())
    def test_nested_guides_are_restored_after_failed_launcher(self):
        self.add_guides();target=self.app/'docs/knowledgebase/start.md';target.parent.mkdir(parents=True);target.write_text('Old help')
        with self.assertRaises(updater.UpdateError):self.run_update(desktop_result=1)
        self.assertEqual(target.read_text(),'Old help')
        self.assertFalse((self.app/'analytics-stream.json').exists())
    def test_installed_help_symlink_is_rejected_without_writing_outside_app(self):
        self.add_guides();outside=Path(self.temp.name)/'outside';outside.mkdir()
        (self.app/'docs').symlink_to(outside,target_is_directory=True)
        with self.assertRaisesRegex(updater.UpdateError,'Unsupported installed'):self.run_update()
        self.assertEqual(list(outside.iterdir()),[])
        self.assertEqual((self.app/'VERSION').read_text(),'0.0.0\n')

    def test_new_entry_cannot_install_without_its_support_modules(self):
        entry=('mac_sender.py' if updater.BRANCH=='sender-macos' else 'linux_sender.py') if updater.BRANCH.startswith('sender') else 'receiver.py'
        (self.source/entry).write_text('from app_support import diagnostic\n')
        self.git('add','.');self.git('commit','-m','missing support');self.git('push','origin',updater.BRANCH)
        with self.assertRaisesRegex(updater.UpdateError,'missing required'):self.run_update()
        self.assertEqual((self.app/'VERSION').read_text(),'0.0.0\n')

if __name__=='__main__':unittest.main()
