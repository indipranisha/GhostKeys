import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from ghostkeys_cli_receiver.support import Store, DEFAULTS, validate, private_write, pairing, read_pairing

class Vault:
    def __init__(self):self.values={}
    def get_password(self,service,account):return self.values.get((service,account))
    def set_password(self,service,account,value):self.values[service,account]=value
    def delete_password(self,service,account):self.values.pop((service,account),None)

class ProfileTests(unittest.TestCase):
    def test_settings_roundtrip_and_no_plaintext_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store('sender',tmp);c={**DEFAULTS,'host':'example.test','username':'test','batch_size':128}
            store.save(c,'work');store.select('work');vault=Vault()
            with patch.object(store,'vault',return_value=vault):
                store.remember(c,'private-password','t'*43)
                self.assertEqual(store.remembered(c)['password'],'private-password')
                self.assertEqual(store.remembered({**c,'host':'different.test'}),{})
                text=store.path.read_text();self.assertNotIn('private-password',text);self.assertNotIn('t'*43,text)
                store.forget();self.assertEqual(vault.values,{})
            self.assertEqual(Store('sender',tmp).profile(),c)
            if os.name!='nt':self.assertEqual(store.path.stat().st_mode & 0o777,0o600)
    def test_rejected_config_does_not_overwrite_saved_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store('sender',tmp);store.save(DEFAULTS);before=store.path.read_bytes()
            for change in [{'batch_size':129},{'wpm':0},{'countdown':-1},{'pause_min':3000,'pause_max':2},{'mistakes':'on'},{'receiver_port':0},{'host':'bad\nhost'}]:
                with self.assertRaises(ValueError):store.save({**DEFAULTS,**change})
                self.assertEqual(store.path.read_bytes(),before)
    def test_profiles_and_pairing_only_include_approved_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store('sender',tmp);store.save(DEFAULTS,'other');store.select('other');store.delete('other')
            self.assertEqual(store.selected,'default')
            with self.assertRaises(ValueError):store.save(DEFAULTS,'../bad')
            payload=pairing('192.0.2.10','test','t'*43);path=Path(tmp)/'pair.json';private_write(path,json.dumps(payload))
            self.assertEqual(set(read_pairing(path)),{'type','version','ip','username','token'})
            with self.assertRaises(ValueError):pairing('::1','test','t'*43)
    def test_binary_atomic_write_and_token_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data';private_write(p,b'\x00\xff');self.assertEqual(p.read_bytes(),b'\x00\xff')
            store=Store('receiver',tmp);first=store.token();self.assertEqual(store.token(),first);self.assertNotEqual(store.rotate(),first)

class PersistenceFailureTests(unittest.TestCase):
    def test_disk_write_failure_preserves_draft_and_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store('sender',tmp);store.save(DEFAULTS);before=store.path.read_bytes();original=json.loads(json.dumps(store.data))
            with patch.object(store,'write',side_effect=OSError('read-only storage')):
                with self.assertRaises(OSError):store.save({**DEFAULTS,'wpm':800},'new')
            self.assertEqual(store.data,original);self.assertEqual(store.path.read_bytes(),before)

class WindowsCommandTests(unittest.TestCase):
    def test_windows_paths_keep_backslashes_and_remove_grouping_quotes(self):
        from ghostkeys_cli_receiver.support import split_command
        with patch('ghostkeys_cli_receiver.support.os.name','nt'):
            parsed=split_command(r'load "C:\Users\Test User\text.txt"')
            self.assertEqual(parsed,['load',r'C:\Users\Test User\text.txt'])
            self.assertEqual(split_command(r'configure username=DOMAIN\user'),['configure',r'username=DOMAIN\user'])

class RoleIsolationTests(unittest.TestCase):
    def test_sender_receiver_metadata_do_not_collide_in_a_custom_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            sender=Store('sender',tmp);receiver=Store('receiver',tmp)
            sender.save({**DEFAULTS,'host':'sender-destination.test'})
            receiver.save({**DEFAULTS,'receiver_port':9001})
            self.assertNotEqual(sender.path,receiver.path)
            self.assertEqual(Store('sender',tmp).profile()['host'],'sender-destination.test')
            self.assertEqual(Store('receiver',tmp).profile()['receiver_port'],9001)
