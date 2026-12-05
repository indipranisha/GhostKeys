import importlib.util, pathlib, threading, time, unittest, json, http.client
spec=importlib.util.spec_from_file_location('relay',pathlib.Path(__file__).parents[1]/'relay/relay.py');relay=importlib.util.module_from_spec(spec);spec.loader.exec_module(relay)
class RelayTests(unittest.TestCase):
 def test_absent_keyboard(self):
  with self.assertRaises(ValueError):relay.Broker().request('/key',{})
 def test_ack_and_no_replay(self):
  b=relay.Broker();device='d'*32;b.poll(device)
  results=[]
  t=threading.Thread(target=lambda:results.append(b.request('/key',{'char':'a'})));t.start()
  command=b.poll(device);self.assertEqual(command['path'],'/key')
  with self.assertRaises(ValueError):b.request('/key',{})
  self.assertEqual(b.poll(device)['id'],command['id'])
  b.poll(device,{'id':command['id'],'reply':{'transfer':{'characters':1}}});t.join(2)
  self.assertEqual(results,[{'transfer':{'characters':1}}]);self.assertIsNone(b.pending)
 def test_missing_ack_drops_command(self):
  b=relay.Broker();b.poll('a'*32)
  with self.assertRaises(ValueError):b.request('/key',{'char':'x'})
  self.assertIsNone(b.pending)
 def test_health_does_not_claim_keyboard_lease(self):
  b=relay.Broker();s=relay.server(('127.0.0.1',0),b,'k'*32,True)
  threading.Thread(target=s.serve_forever,daemon=True).start()
  try:
   c=http.client.HTTPConnection(*s.server_address);c.request('POST','/health','{}',{'Authorization':'Bearer '+'k'*32});r=c.getresponse();self.assertEqual(r.status,200);self.assertTrue(json.loads(r.read())['ready']);c.close();self.assertIsNone(b.keyboard)
  finally:s.shutdown();s.server_close()
 def test_wrong_keyboard(self):
  b=relay.Broker();b.poll('a'*32)
  with self.assertRaises(ValueError):b.poll('b'*32)
 def test_auth_and_invalid_operations(self):
  s=relay.server(('127.0.0.1',0),relay.Broker(),'s'*32)
  threading.Thread(target=s.serve_forever,daemon=True).start()
  try:
   for token,path,code in [('wrong','/connect',401),('s'*32,'/poll',400)]:
    c=http.client.HTTPConnection(*s.server_address);c.request('POST',path,'{}',{'Authorization':'Bearer '+token});r=c.getresponse();self.assertEqual(r.status,code);r.read();c.close()
  finally:s.shutdown();s.server_close()
if __name__=='__main__':unittest.main()
