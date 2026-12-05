"""Wire integration with TLS validation and the production Swift protocol engine, fake input sink."""
import pathlib, subprocess, tempfile, ssl, threading, http.client, json, unittest, importlib.util
ROOT=pathlib.Path(__file__).parents[1]
spec=importlib.util.spec_from_file_location('relay',ROOT/'relay/relay.py');relay=importlib.util.module_from_spec(spec);spec.loader.exec_module(relay)
class TransportTests(unittest.TestCase):
 def test_tls_relay_to_swift_protocol(self):
  with tempfile.TemporaryDirectory() as temp:
   d=pathlib.Path(temp)
   subprocess.run(['swiftc',str(ROOT/'KeyboardSources/ReceiverProtocol.swift'),str(ROOT/'tests/driver.swift'),'-o',str(d/'driver')],check=True,capture_output=True)
   (d/'openssl.cnf').write_text('[req]\ndistinguished_name=dn\nx509_extensions=ext\nprompt=no\n[dn]\nCN=localhost\n[ext]\nsubjectAltName=DNS:localhost\nbasicConstraints=critical,CA:TRUE\n')
   subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(d/'key.pem'),'-out',str(d/'cert.pem'),'-days','1','-config',str(d/'openssl.cnf')],check=True,capture_output=True)
   b=relay.Broker();local=relay.server(('127.0.0.1',0),b,'s'*32);remote=relay.server(('127.0.0.1',0),b,'k'*32,True)
   tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(d/'cert.pem',d/'key.pem');remote.tls=tls
   for s in (local,remote):threading.Thread(target=s.serve_forever,daemon=True).start()
   worker=subprocess.Popen([str(d/'driver')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   quit=threading.Event();ready=threading.Event();failures=[]
   def keyboard():
    ack=None
    try:
     while not quit.is_set():
      body={'device':'d'*32}
      if ack:body['ack']=ack
      c=http.client.HTTPSConnection('localhost',remote.server_port,context=ssl.create_default_context(cafile=str(d/'cert.pem')),timeout=5)
      c.request('POST','/poll',json.dumps(body),{'Authorization':'Bearer '+'k'*32});r=c.getresponse();command=json.loads(r.read());c.close();ready.set()
      if command:
       worker.stdin.write(json.dumps(command)+'\n');worker.stdin.flush();reply=json.loads(worker.stdout.readline());ack={'id':command['id'],'reply':reply}
    except Exception as e:failures.append(e)
   thread=threading.Thread(target=keyboard,daemon=True);thread.start();self.assertTrue(ready.wait(5))
   def send(path,**data):
    data['client_id']='c'*32;c=http.client.HTTPConnection('127.0.0.1',local.server_port,timeout=6);c.request('POST',path,json.dumps(data),{'Authorization':'Bearer '+'s'*32});r=c.getresponse();reply=json.loads(r.read());c.close();self.assertEqual(r.status,200,reply);return reply
   try:
    self.assertIn('remote_arm',send('/connect')['features']);send('/arm');session=send('/begin')['session']
    for char in 'A  B\nC':send('/key',session=session,char=char)
    send('/corrected_key',session=session,wrong='x',char='d')
    self.assertEqual(send('/stop',session=session)['fixture_output'],'A  B\nCd')
    send('/disconnect');self.assertFalse(failures)
    # A client without trust in the test CA must reject the endpoint.
    with self.assertRaises(ssl.SSLCertVerificationError):
     c=http.client.HTTPSConnection('localhost',remote.server_port);c.request('POST','/poll','{}')
   finally:
    quit.set();thread.join(3);worker.terminate();worker.wait();worker.stdin.close();worker.stdout.close()
    for s in (local,remote):s.shutdown();s.server_close()
if __name__=='__main__':unittest.main()
