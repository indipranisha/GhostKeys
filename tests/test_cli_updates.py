import tempfile
import unittest
from unittest.mock import patch
from ghostkeys_cli_receiver.support import update_check, update_source
from ghostkeys_cli_receiver.diagnostics import diagnostic

class OfflineTests(unittest.TestCase):
    def test_offline_check_is_an_unknown_status_not_a_crash(self):
        with patch('ghostkeys_cli_receiver.support.urllib.request.urlopen',side_effect=OSError('offline')):
            self.assertIsNone(update_check('receiver')['update_available'])
    def test_dirty_source_update_is_blocked_before_fetch(self):
        from pathlib import Path
        import ghostkeys_cli_receiver.support as support
        root=Path(support.__file__).resolve().parent.parent
        def git(args,**kwargs):
            if args[1:]==['rev-parse','--show-toplevel']:return str(root)+'\n'
            if args[1:]==['branch','--show-current']:return 'cli-receiver\n'
            if args[1:]==['remote','get-url','origin']:return 'https://github.com/indipranisha/GhostKeys.git\n'
            if args[1:]==['status','--porcelain']:return ' M README.md\n'
            raise AssertionError('No fetch/merge after local changes')
        with patch('ghostkeys_cli_receiver.support.subprocess.check_output',side_effect=git):
            with self.assertRaisesRegex(ValueError,'local changes'):update_source('receiver')
    def test_diagnostics_never_expose_untrusted_exception_content(self):
        value=diagnostic(ValueError('token secret-never-print-this; invalid input text'))
        self.assertNotIn('secret-never-print-this',value);self.assertIn('GK-',value)
