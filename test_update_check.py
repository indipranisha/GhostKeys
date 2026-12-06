"""Public stable discovery must never change source or install runtime files."""
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch
from test_updater import UpdaterTests
import update_check

class CheckTests(UpdaterTests):
    # Reuse only setup/helpers; existing updater tests remain in their original suite.
    def test_stable_tags_and_no_source_mutation(self):
        role=update_check.BRANCH
        for tag in ('v99.0.0', 'sender-android/v99.0.0', f'{role}/v9.0.0-beta'):
            self.git('tag',tag)
        self.git('push','origin','--tags')
        self.assertIsNone(update_check.check(self.app))
        for tag in (f'{role}/v0.1.0', f'{role}/v1.3.0'):
            self.git('tag',tag)
        self.git('push','origin','--tags')
        before=self.git('rev-parse','HEAD')
        self.assertEqual(update_check.check(self.app),'1.3.0')
        self.assertEqual(self.git('rev-parse','HEAD'),before)
        self.git('checkout','-b','other-work')
        self.assertEqual(update_check.check(self.app),'1.3.0')
        self.assertEqual(self.git('branch','--show-current'),'other-work')
        self.assertEqual((self.app/'VERSION').read_text(),'0.0.0\n')
        (self.app/'VERSION').write_text('1.3.0\n')
        self.assertIsNone(update_check.check(self.app))
    def test_registered_role_check_allows_other_local_branch_without_mutation(self):
        role=update_check.BRANCH
        self.git('tag',f'{role}/v1.3.0');self.git('push','origin','--tags')
        self.git('switch','-c','historical-local-checkout')
        head=self.git('rev-parse','HEAD')
        self.assertEqual(update_check.check(self.app),'1.3.0')
        self.assertEqual(self.git('branch','--show-current'),'historical-local-checkout')
        self.assertEqual(self.git('rev-parse','HEAD'),head)

    def test_wrong_role_and_missing_source(self):
        (self.app/'update-source.json').write_text(json.dumps({'branch':'wrong','source':str(self.source)}))
        with self.assertRaisesRegex(update_check.UpdateError,'another installation role'):update_check.check(self.app)
        (self.app/'update-source.json').unlink()
        with self.assertRaisesRegex(update_check.UpdateError,'original installation'):update_check.check(self.app)

# Do not duplicate inherited updater checks.
for name in dir(UpdaterTests):
    if name.startswith('test_') and name not in CheckTests.__dict__:setattr(CheckTests,name,None)
del UpdaterTests
