"""Real loopback PHP HTTP checks. No Google secret or upstream request is used."""
import http.client,json,pathlib,shutil,socket,subprocess,tempfile,time,unittest

class CollectorHttpTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  executable=shutil.which('php')
  if not executable:raise unittest.SkipTest('PHP executable unavailable')
  cls.temp=tempfile.TemporaryDirectory(prefix='ghostkeys-collector-http-');cls.base=pathlib.Path(cls.temp.name)
  root=cls.base/'public';(root/'telemetry').mkdir(parents=True)
  shutil.copy2(pathlib.Path(__file__).with_name('collector.php'),root/'telemetry/index.php')
  private=cls.base/'ghostkeys-metrics-private';private.mkdir(mode=0o700)
  # No streams.json: no upstream dispatch, even for valid synthetic input.
  (private/'not-public.txt').write_text('fixture-private-marker')
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));cls.port=sock.getsockname()[1]
  cls.server=subprocess.Popen([executable,'-S',f'127.0.0.1:{cls.port}','-t',str(root)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(50):
   try:
    with socket.create_connection(('127.0.0.1',cls.port),timeout=.2):return
   except OSError:time.sleep(.05)
  cls.server.terminate();cls.temp.cleanup();raise RuntimeError('PHP HTTP fixture failed to start')
 @classmethod
 def tearDownClass(cls):
  cls.server.terminate();cls.server.wait(timeout=5);cls.temp.cleanup()
 def request(self,method,body,path='/telemetry/index.php'):
  client=http.client.HTTPConnection('127.0.0.1',self.port,timeout=2)
  try:
   client.request(method,path,body,{'Content-Type':'application/json'});response=client.getresponse();return response.status,response.read(),dict(response.getheaders())
  finally:client.close()
 def test_valid_payload_drops_quietly_without_private_config(self):
  status,body,headers=self.request('POST',json.dumps({'branch':'sender-macos','id':'a'*32,'event':'connected'}))
  self.assertEqual(status,204);self.assertEqual(body,b'');self.assertEqual(headers['Cache-Control'],'no-store')
 def test_private_fields_and_bad_codes_are_rejected(self):
  data={'branch':'receiver-android','id':'a'*32,'event':'connected','password':'fixture-private-marker'}
  self.assertEqual(self.request('POST',json.dumps(data))[0],400)
  self.assertEqual(self.request('POST',json.dumps({'branch':'sender-ios','id':'a'*32,'event':'coded_failure','code':'GK-SECRET-1234'}))[0],400)
 def test_methods_and_oversized_body_are_rejected(self):
  self.assertEqual(self.request('GET','')[0],400)
  self.assertEqual(self.request('POST','x'*1025)[0],400)
 def test_private_config_directory_is_outside_http_root(self):
  status,body,_=self.request('GET','','/ghostkeys-metrics-private/not-public.txt')
  self.assertEqual(status,404);self.assertNotIn(b'fixture-private-marker',body)

if __name__=='__main__':unittest.main()
