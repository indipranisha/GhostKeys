import tempfile,time,threading,unittest
from usage_metrics import UsageMetrics
class MetricsTests(unittest.TestCase):
 def setUp(self):self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
 def test_default_off_and_disabled_endpoint(self):
  sent=[];m=UsageMetrics('sender-linux',self.temp.name,send=sent.append)
  self.assertFalse(m.event('app_open'));disabled=UsageMetrics('sender-linux',self.temp.name,endpoint='',send=sent.append);disabled.consent(True);self.assertFalse(disabled.event('app_open'));self.assertEqual(sent,[])
 def test_optout_removes_and_reoptin_rotates_id(self):
  m=UsageMetrics('sender-linux',self.temp.name);m.consent(True);old=m.settings()['id'];m.consent(False)
  self.assertNotIn('id',m.settings());self.assertNotIn(old,m.path.read_text());m.consent(True);self.assertNotEqual(old,m.settings()['id'])
 def test_async_event_and_no_text_or_secret_payload(self):
  sent=[];done=threading.Event()
  def collect(data):sent.append(data);done.set()
  m=UsageMetrics('sender-linux',self.temp.name,'https://example.invalid/usage',collect);m.consent(True)
  self.assertFalse(m.event('clipboard'));self.assertFalse(m.event('coded_failure','raw secret'))
  self.assertTrue(m.event('coded_failure','GK-NET-1001'));self.assertTrue(done.wait(1))
  self.assertEqual(set(sent[0]),{'branch','id','event','code'});self.assertEqual(sent[0]['branch'],'sender-linux')
  self.assertFalse(m.event('app_open')) # Rate limited, no unbounded workers.
 def test_offline_exception_is_silent_and_worker_released(self):
  done=threading.Event()
  def fail(data):done.set();raise TimeoutError('network unavailable')
  m=UsageMetrics('sender-linux',self.temp.name,'https://example.invalid/usage',fail);m.consent(True)
  self.assertTrue(m.event('connected'));self.assertTrue(done.wait(1))
  for _ in range(100):
   if not m._pending:break
   time.sleep(.001)
  self.assertFalse(m._pending)
 def test_no_insecure_or_credential_url(self):
  for url in ('http://example.invalid','https://user:secret@example.invalid','https://example.invalid/?token=secret'):
   m=UsageMetrics('sender-linux',self.temp.name,url);m.consent(True);self.assertFalse(m.event('app_open'))
if __name__=='__main__':unittest.main()
