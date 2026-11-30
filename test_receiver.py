import json
import threading
import time
import unittest
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
from receiver import Gate,handler,ThreadingHTTPServer,LEASE_SECONDS
class Backend:
    def __init__(self):self.output='';self.focus_id=1;self.esc=False
    def check(self):pass
    def focus(self):return self.focus_id
    def escape(self):return self.esc
    def emit(self,char):self.output+=char
class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.backend=Backend();self.gate=Gate(self.backend)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),handler(self.gate,'secret'));self.server.info={'ip':'test','mac':'test'}
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
    def tearDown(self):self.server.shutdown();self.server.server_close()
    def request(self,path,data=None,token='secret',owner='a'*32):
        request=Request(f'http://127.0.0.1:{self.server.server_port}/{path}',json.dumps({'client_id':owner,**(data or {})}).encode(),{'Authorization':'Bearer '+token})
        with build_opener(ProxyHandler({})).open(request) as response:return json.load(response)
    def test_auth_owner_and_expiration(self):
        with self.assertRaises(HTTPError):self.request('connect',token='wrong')
        self.request('connect')
        with self.assertRaises(HTTPError):self.request('connect',owner='b'*32)
        with self.assertRaises(HTTPError):self.request('begin')
        self.gate.arm();self.request('begin')
        self.gate.last_seen=time.monotonic()-LEASE_SECONDS-1;self.gate.expire()
        self.assertIsNone(self.gate.owner);self.assertTrue(self.gate.armed)
    def test_exact_text_focus_stop_and_disconnect(self):
        self.request('connect');self.gate.arm();session=self.request('begin')['session']
        text=' a  b\n\nC '
        for char in text:self.request('key',{'session':session,'char':char})
        self.assertEqual(self.backend.output,text)
        self.assertEqual(self.request('heartbeat')['bytes'],len(text.encode()))
        self.backend.focus_id=2
        self.request('key',{'session':session,'char':'x'})
        self.assertTrue(self.gate.armed)
        self.request('stop',{'session':session});self.assertTrue(self.gate.armed)
        session=self.request('begin')['session']
        self.request('disconnect');self.assertIsNone(self.gate.owner);self.assertTrue(self.gate.armed)
        self.gate.stop();self.assertFalse(self.gate.armed)
    def test_escape_and_invalid_session(self):
        self.request('connect');self.gate.arm();session=self.request('begin')['session']
        with self.assertRaises(HTTPError):self.request('key',{'session':'wrong','char':'x'})
        self.backend.esc=True
        self.request('key',{'session':session,'char':'x'})
        self.assertEqual(self.backend.output,'x');self.assertTrue(self.gate.armed)
    def test_correction_and_session_message_preserve_arm(self):
        self.request('connect');self.gate.arm();session=self.request('begin')['session']
        self.request('corrected_key',{'session':session,'char':'a','wrong':'x'})
        self.assertEqual(self.backend.output,'x\ba')
        try:self.request('begin')
        except HTTPError as error:self.assertIn('already active',json.load(error)['error'])
        self.assertTrue(self.gate.armed)
        self.request('stop',{'session':session});self.assertTrue(self.gate.armed)
        with self.assertRaises(HTTPError):self.request('corrected_key',{'session':session,'char':'a','wrong':'x'})
        self.gate.disarm();self.assertFalse(self.gate.armed)

    def test_remote_arm_controls_are_authenticated_and_versioned(self):
        self.request('connect')
        with self.assertRaises(HTTPError):self.request('arm',token='wrong')
        with self.assertRaises(HTTPError):self.request('arm',owner='b'*32)
        reply=self.request('arm');self.assertTrue(reply['armed']);revision=reply['state_revision']
        session=self.request('begin')['session']
        self.request('key',{'session':session,'char':'a'})
        reply=self.request('disarm');self.assertFalse(reply['armed']);self.assertGreater(reply['state_revision'],revision)
        with self.assertRaises(HTTPError):self.request('key',{'session':session,'char':'b'})
        self.assertEqual(self.backend.output,'a')
    def test_repeated_sessions_remain_armed(self):
        self.gate.arm()
        for _ in range(30):
            session=self.gate.begin()
            for char in ' a  b\n\nC ':self.gate.key(session,char)
            self.gate.end_session();self.assertTrue(self.gate.armed)
        self.assertEqual(self.backend.output,' a  b\n\nC '*30)

    def test_receiver_quit_clears_peer_and_rejects_late_heartbeat(self):
        self.request('connect');self.request('arm')
        self.assertTrue(self.request('heartbeat')['online'])
        self.gate.shutdown()
        self.assertFalse(self.gate.armed);self.assertIsNone(self.gate.owner)
        with self.assertRaises(HTTPError):self.request('heartbeat')
        with self.assertRaises(HTTPError):self.request('connect')
        self.gate.arm();self.assertFalse(self.gate.armed)

    def test_sender_quit_and_abrupt_loss_clear_connection_without_disarming(self):
        self.request('connect');self.request('arm');self.request('disconnect')
        self.assertIsNone(self.gate.owner);self.assertEqual(self.gate.peer,{})
        self.assertTrue(self.gate.armed)
        self.request('connect',{'peer':{'ip':'192.0.2.1'}})
        self.gate.last_seen=time.monotonic()-LEASE_SECONDS-.01
        self.gate.expire()
        self.assertIsNone(self.gate.owner);self.assertEqual(self.gate.peer,{})
        self.assertTrue(self.gate.armed)
        with self.assertRaises(HTTPError):self.request('heartbeat')

if __name__=='__main__':unittest.main()
