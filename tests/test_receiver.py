import json
import threading
import time
import unittest
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
from ghostkeys_cli_receiver.protocol import Gate,handler,ThreadingHTTPServer,LEASE_SECONDS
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
        with self.assertRaises(HTTPError):self.request('key',{'session':session,'char':'x'})
        self.assertEqual(self.backend.output,text)
        self.assertTrue(self.gate.armed)
        self.assertIsNone(self.gate.session);self.assertTrue(self.gate.armed)
        session=self.request('begin')['session']
        self.request('disconnect');self.assertIsNone(self.gate.owner);self.assertTrue(self.gate.armed)
        self.gate.stop();self.assertFalse(self.gate.armed)
    def test_escape_and_invalid_session(self):
        self.request('connect');self.gate.arm();session=self.request('begin')['session']
        with self.assertRaises(HTTPError):self.request('key',{'session':'wrong','char':'x'})
        self.backend.esc=True
        self.request('key',{'session':session,'char':'x'})
        self.assertEqual(self.backend.output,'x');self.assertTrue(self.gate.armed)
    def test_sender_metadata_is_sanitized_and_cleared(self):
        self.request('connect',{'peer':{'sender_os':'Android','sender_version':'2.0.1','sender_device':'Pixel\nsecret'}})
        self.assertEqual(self.gate.peer['sender_device'],'Pixelsecret')
        self.gate.disconnect();self.assertEqual(self.gate.peer,{})
    def test_pairing_payload_contains_only_three_connection_values(self):
        from ghostkeys_cli_receiver.support import pairing
        pairing_payload=lambda ip,user,token:json.dumps(pairing(ip,user,token))
        data=json.loads(pairing_payload('192.0.2.4','user','t'*43))
        self.assertEqual(data,{'type':'ghostkeys-ssh','version':1,'ip':'192.0.2.4','username':'user','token':'t'*43})
        with self.assertRaises(ValueError):pairing_payload('host.example','user','t'*43)
    def test_auto_disarm_only_when_enabled_and_idle(self):
        self.gate.arm();self.gate.auto_disarm_seconds=60
        self.gate.last_input=time.monotonic()-61
        self.gate.expire();self.assertFalse(self.gate.armed)
        self.gate.auto_disarm_seconds=0;self.gate.arm();self.gate.last_input=time.monotonic()-3600
        self.gate.expire();self.assertTrue(self.gate.armed)
    def test_focus_change_during_correction_stops_before_backspace(self):
        self.request('connect');self.gate.arm();session=self.request('begin')['session']
        original=self.backend.emit
        def change_focus(char):
            original(char);self.backend.focus_id=2
        self.backend.emit=change_focus
        with self.assertRaises(HTTPError):self.request('corrected_key',{'session':session,'char':'a','wrong':'x'})
        self.assertEqual(self.backend.output,'x')
        self.assertIsNone(self.gate.session)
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

    def test_receiver_disconnect_revokes_owner_and_retains_arming_and_totals(self):
        self.request('connect');self.request('arm');session=self.request('begin')['session']
        self.request('key',{'session':session,'char':'a'})
        self.gate.disconnect()
        self.assertIsNone(self.gate.owner);self.assertTrue(self.gate.armed)
        self.assertEqual(self.gate.transfer.snapshot(),{'words':1,'characters':1,'bytes':1})
        with self.assertRaises(HTTPError):self.request('key',{'session':session,'char':'b'})
        with self.assertRaises(HTTPError):self.request('heartbeat')
        self.assertEqual(self.request('connect',owner='b'*32)['transfer']['characters'],0)

    def test_token_rotation_invalidates_old_auth_and_persists_atomically(self):
        import tempfile
        from pathlib import Path
        from ghostkeys_cli_receiver.support import private_write
        save_token=lambda token,path:private_write(path,token+"\n")
        self.request('connect');self.request('arm')
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'receiver-token';save_token('secret',path)
            token=self.gate.rotate_token(lambda value:save_token(value,path))
            self.assertGreaterEqual(len(token),32);self.assertEqual(path.read_text().strip(),token)
            self.assertEqual(list(path.parent.glob('.receiver-token-*')),[])
        self.assertTrue(self.gate.armed);self.assertIsNone(self.gate.owner)
        with self.assertRaises(HTTPError):self.request('connect',token='secret')
        self.assertTrue(self.request('connect',token=token)['armed'])

    def test_rotation_write_failure_preserves_previous_auth_and_owner(self):
        self.request('connect')
        def fail(value):raise OSError('read-only destination')
        with self.assertRaises(OSError):self.gate.rotate_token(fail)
        self.assertEqual(self.gate.token,'secret');self.assertTrue(self.request('heartbeat')['online'])

    def test_transfer_counts_only_intended_text_and_reset_per_connection(self):
        self.request('connect');self.request('arm');session=self.request('begin')['session']
        text=' a  b\n🙂 '
        for char in text:
            if char=='a':reply=self.request('corrected_key',{'session':session,'char':'a','wrong':'x'})
            else:reply=self.request('key',{'session':session,'char':char})
        expected={'words':3,'characters':len(text),'bytes':len(text.encode())}
        self.assertEqual(reply['transfer'],expected)
        self.assertEqual(self.request('heartbeat')['transfer'],expected)
        self.assertEqual(self.request('connect')['transfer'],expected)
        self.request('disconnect')
        self.assertEqual(self.request('connect',owner='b'*32)['transfer'],{'words':0,'characters':0,'bytes':0})

if __name__=='__main__':unittest.main()
