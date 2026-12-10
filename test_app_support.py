import json,os,tempfile,unittest
from pathlib import Path
from app_support import ProfileStore,diagnostic,error_code,ERRORS
class Vault:
 def __init__(self):self.data={};self.fail=False
 def get_password(self,s,a):return self.data.get((s,a))
 def set_password(self,s,a,v):
  if self.fail:raise OSError('locked')
  self.data[s,a]=v
 def delete_password(self,s,a):
  if self.fail:raise OSError('locked')
  self.data.pop((s,a),None)
class Profiles(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.vault=Vault();self.store=ProfileStore('receiver',self.temp.name,self.vault)
 def test_round_trip_alias_update_delete_without_plaintext(self):
  key=self.store.save('Office',{'host':'192.0.2.1','username':'hid','password':'forbidden'},{'token':'private-token','password':'private-pass'})
  self.assertEqual(self.store.secret(key)['token'],'private-token')
  self.assertNotIn('private',self.store.path.read_text());self.assertNotIn('forbidden',self.store.path.read_text())
  if os.name!='nt':self.assertEqual(os.stat(self.store.path).st_mode&0o777,0o600)
  else:
   # Windows reports DOS read/write attributes, not POSIX user/group permissions.
   # Secrets remain in the protected vault; the metadata file is secret-free above.
   self.assertTrue(os.stat(self.store.path).st_mode&0o200)
  self.store.save('Renamed',{'ssh_port':8023},{'token':'new'},key)
  self.assertEqual(len(self.store.all()),1);self.assertEqual(self.store.all()[0]['alias'],'Renamed')
  self.store.delete(key);self.assertEqual(self.store.all(),[]);self.assertFalse(self.vault.data)
 def test_failure_does_not_replace_existing_profile(self):
  key=self.store.save('Office',{}, {'token':'keep'})
  self.vault.fail=True
  with self.assertRaises(OSError):self.store.save('Changed',{}, {'token':'lost'},key)
  self.assertEqual(self.store.all()[0]['alias'],'Office')
  with self.assertRaises(OSError):self.store.delete(key)
  self.assertEqual(len(self.store.all()),1)
 def test_aliases_and_identifiers_cannot_be_paths(self):
  self.store.save('Office',{}, {})
  with self.assertRaises(ValueError):self.store.save('office',{}, {})
  with self.assertRaises(ValueError):self.store.save('',{}, {})
  with self.assertRaises(ValueError):self.store.save('x',{}, {},'../other')
 def test_rollback_secret_when_metadata_save_fails(self):
  from unittest.mock import patch
  key=self.store.save('Office',{}, {'token':'old'})
  with patch.object(self.store,'_write',side_effect=OSError('disk full')):
   with self.assertRaises(OSError):self.store.save('Office',{}, {'token':'new'},key)
  self.assertEqual(self.store.secret(key),{'token':'old'})
class Diagnostics(unittest.TestCase):
 def test_redaction_and_known_codes(self):
  for message,code in [('Address already in use','GK-PORT-1004'),('Administratively prohibited forwarding','GK-NET-1003'),('authentication failed','GK-AUTH-1002'),('ambiguous acknowledgement','GK-BATCH-1007')]:self.assertEqual(error_code(message),code)
  self.assertNotIn('TOP-SECRET',diagnostic('token TOP-SECRET http://user:pass@host'))
  self.assertEqual(error_code('unknown weird failure'),'GK-INTERNAL-1099')
  self.assertTrue(all(code in diagnostic('',code) for code in ERRORS))
if __name__=='__main__':unittest.main()
