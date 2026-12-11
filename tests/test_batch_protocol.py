import json
import threading
import time
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from ghostkeys_cli_receiver.protocol import Gate,handler
from test_batch_playback import Backend,OPTIONS

class AsyncProtocolTests(unittest.TestCase):
    def setUp(self):
        self.backend=Backend();self.gate=Gate(self.backend)
        self.server=ThreadingHTTPServer(('127.0.0.1',0),handler(self.gate,'test-token'));self.server.info={}
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.connection=HTTPConnection('127.0.0.1',self.server.server_port,timeout=.2)
        self.request('connect');self.request('arm');self.session=self.request('begin')['session']
    def tearDown(self):
        self.gate.disarm();self.connection.close();self.server.shutdown();self.server.server_close()
    def request(self,path,data=None,owner='a'*32,token='test-token'):
        body=json.dumps({'client_id':owner,**(data or {})})
        self.connection.request('POST','/'+path,body,{'Authorization':'Bearer '+token})
        response=self.connection.getresponse();reply=json.loads(response.read())
        if response.status!=200:raise ValueError(reply['error'])
        return reply
    def test_long_pause_returns_immediately_and_stop_cancels(self):
        start=time.monotonic()
        job=self.request('batch_submit',{'session':self.session,'index':0,'text':'ab','options':{**OPTIONS,'frequency':1,'pause_min':30000,'pause_max':30000},'final':True})
        self.assertLess(time.monotonic()-start,.2)
        self.assertTrue(self.backend.first.wait(1))
        result=self.request('batch_status',{'session':self.session,'id':job['id']})
        self.assertEqual(result['applied'],1);self.assertEqual(result['state'],'running')
        self.request('stop',{'session':self.session})
        result=self.request('batch_status',{'session':self.session,'id':job['id']})
        self.assertEqual(result['state'],'cancelled');time.sleep(.04);self.assertEqual(self.backend.output,'a')
    def test_each_job_route_requires_current_owner_and_token(self):
        for route in ('batch_submit','batch_status','batch_control'):
            with self.assertRaises(ValueError):self.request(route,owner='b'*32)
            with self.assertRaises(ValueError):self.request(route,token='invalid')
        self.assertEqual(self.backend.output,'')
    def test_options_cannot_change_mid_session_and_cursor_cannot_replay(self):
        job=self.request('batch_submit',{'session':self.session,'index':0,'text':'a','options':OPTIONS,'final':False})
        deadline=time.monotonic()+5
        while True:
            state=self.request('batch_status',{'session':self.session,'id':job['id']})['state']
            if state!='running' or time.monotonic()>deadline:break
            time.sleep(.01)
        self.assertEqual(state,'done')
        for index,options in [(0,OPTIONS),(1,{**OPTIONS,'wpm':400})]:
            with self.assertRaises(ValueError):self.request('batch_submit',{'session':self.session,'index':index,'text':'x','options':options,'final':True})
        self.assertEqual(self.backend.output,'a')
