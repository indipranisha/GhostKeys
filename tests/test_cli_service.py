import json
from http.client import HTTPConnection
from pathlib import Path
import tempfile
import unittest
from ghostkeys_cli_receiver.cli import Service, InstanceLock
from ghostkeys_cli_receiver.support import Store

class ServiceTests(unittest.TestCase):
    def test_private_loopback_dry_run_and_token_revocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store('receiver',tmp);record=Path(tmp)/'record.txt';service=Service(store,0,True,record).start()
            conn=HTTPConnection('127.0.0.1',service.port,timeout=2);owner='a'*32;old=store.token()
            def req(path,extra=None,token=old):
                conn.request('POST','/'+path,json.dumps({'client_id':owner,**(extra or {})}),{'Authorization':'Bearer '+token})
                reply=conn.getresponse();data=json.loads(reply.read());return reply.status,data
            try:
                self.assertEqual(service.server.server_address[0],'127.0.0.1')
                self.assertEqual(req('connect')[0],200);self.assertEqual(req('begin')[0],400)
                req('connect');req('arm');_,session=req('begin');req('key',{'session':session['session'],'char':'✓'})
                self.assertEqual(record.read_text(encoding='utf8'),'✓')
                new=service.rotate();self.assertNotEqual(new,old);self.assertTrue(service.gate.armed)
                self.assertEqual(req('connect')[0],400);self.assertEqual(req('connect',token=new)[0],200)
                with self.assertRaises(ValueError):
                    with InstanceLock(store.directory):pass
            finally:conn.close();service.close()
            with InstanceLock(store.directory):pass
    def test_record_file_requires_explicit_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):Service(Store('receiver',tmp),0,False,Path(tmp)/'x')

class RedactionTests(unittest.TestCase):
    def test_batch_reply_does_not_expose_backend_exception_text(self):
        import time
        from ghostkeys_cli_receiver.cli import RecordingBackend
        from ghostkeys_cli_receiver.protocol import Gate
        class Broken(RecordingBackend):
            def emit(self,char):raise RuntimeError('private target text must not escape')
        gate=Gate(Broken());gate.connect('a'*32,{});gate.arm();session=gate.begin()
        options=dict(wpm=800,frequency=0,pause_min=0,pause_max=0,random_pauses=False,mistakes=False,mistake_rate=0)
        with gate.lock:job=gate.batch_player.submit(session,0,'x',options,True)
        until=time.monotonic()+2
        while time.monotonic()<until:
            with gate.lock:reply=gate.batch_player.snapshot(session,job['id'])
            if reply['state']=='error':break
            time.sleep(.01)
        self.assertEqual(reply['state'],'error');self.assertNotIn('private target text',reply['error']);self.assertIn('GK-',reply['error'])
        gate.shutdown()
