"""Safety regression tests for receiver-paced bounded transport."""
import threading
import time
import unittest
from receiver import Gate

class Backend:
    def __init__(self):self.output='';self.target=1;self.emitted=threading.Event();self.times=[]
    def check(self):pass
    def focus(self):return self.target
    def emit(self,char):self.output+=char;self.times.append(time.perf_counter());self.emitted.set()

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.backend=Backend();self.gate=Gate(self.backend);self.owner='a'*32
        self.gate.connect(self.owner,{});self.gate.arm();self.session=self.gate.begin()
    def batch(self,text='a  b\nC',index=0,wpm=800):
        return self.gate.batch(self.owner,self.session,index,text,wpm)
    def test_exact_order_and_duplicate_rejected(self):
        result=self.batch();self.assertTrue(result['complete']);self.assertEqual(result['next_index'],6)
        self.assertEqual(self.backend.output,'a  b\nC')
        with self.assertRaises(ValueError):self.batch()
        self.assertEqual(self.backend.output,'a  b\nC')
    def test_invalid_entire_batch_emits_nothing(self):
        for text,index,wpm in [('x'*17,0,800),('x',True,800),('x',0,float('nan')),('x'*16,0,240),('\r',0,800)]:
            with self.assertRaises(ValueError):self.batch(text,index,wpm)
        self.assertEqual(self.backend.output,'')
    def test_focus_checked_before_each_character(self):
        original=self.backend.emit
        def emit(char):original(char);self.backend.target=2
        self.backend.emit=emit
        result=self.batch('abc');self.assertEqual(result['applied'],1);self.assertFalse(result['complete'])
        self.assertEqual(self.backend.output,'a');self.assertIsNone(self.gate.session)
    def test_stop_and_disarm_interrupt_without_waiting_for_batch_lock(self):
        for action in ('end_session','disarm','disconnect'):
            self.setUp();results=[]
            worker=threading.Thread(target=lambda:results.append(self.batch('x'*16)))
            worker.start();self.assertTrue(self.backend.emitted.wait(1))
            start=time.monotonic();getattr(self.gate,action)();elapsed=time.monotonic()-start
            worker.join(1);self.assertFalse(worker.is_alive());self.assertLess(elapsed,.1)
            self.assertLess(results[0]['applied'],16)
            count=len(self.backend.output);time.sleep(.025);self.assertEqual(len(self.backend.output),count)
    def test_concurrent_batch_rejected_and_pacing_preserved(self):
        results=[]
        worker=threading.Thread(target=lambda:results.append(self.batch('x'*16)));worker.start()
        self.assertTrue(self.backend.emitted.wait(1))
        with self.assertRaises(ValueError):self.batch('z')
        worker.join(5);self.assertFalse(worker.is_alive())
        result=results[0]
        self.assertEqual(self.backend.output,'x'*result['applied'])
        if result['complete']:self.assertEqual(result['applied'],16)
        else:
            self.assertEqual(result['error'],'Batch deadline exceeded')
            self.assertTrue(0<result['applied']<16)
        self.assertTrue(all(b-a>=.012 for a,b in zip(self.backend.times,self.backend.times[1:])))
    def test_slow_backend_returns_a_bounded_prefix_without_replay(self):
        original=self.backend.emit
        def slow(char):time.sleep(.1);original(char)
        self.backend.emit=slow
        result=self.batch('x'*16)
        self.assertFalse(result['complete']);self.assertEqual(result['error'],'Batch deadline exceeded')
        self.assertEqual(self.backend.output,'x'*result['applied'])
        self.assertTrue(0<result['applied']<16)
        before=self.backend.output
        with self.assertRaises(ValueError):self.batch('x'*16)
        self.assertEqual(self.backend.output,before)
    def test_slow_first_emission_does_not_compress_next_key_gap(self):
        original=self.backend.emit
        def delayed(char):
            if not self.backend.times:time.sleep(.04)
            original(char)
        self.backend.emit=delayed
        result=self.batch('abc')
        self.assertTrue(result['complete'])
        self.assertTrue(all(b-a>=.012 for a,b in zip(self.backend.times,self.backend.times[1:])))
    def test_wrong_owner_or_token_emits_nothing(self):
        with self.assertRaises(ValueError):self.gate.batch('b'*32,self.session,0,'x',800)
        self.gate.token='secret'
        with self.assertRaises(ValueError):self.gate.batch(self.owner,self.session,0,'x',800,'Bearer wrong')
        self.assertEqual(self.backend.output,'')

class PersistentProtocolTests(unittest.TestCase):
    def test_authentication_is_checked_on_each_reused_connection(self):
        from http.client import HTTPConnection
        from http.server import ThreadingHTTPServer
        from receiver import handler
        import json
        gate=Gate(Backend());server=ThreadingHTTPServer(('127.0.0.1',0),handler(gate,'secret'));server.info={}
        threading.Thread(target=server.serve_forever,daemon=True).start()
        client=HTTPConnection('127.0.0.1',server.server_port,timeout=1)
        try:
            body=json.dumps({'client_id':'a'*32})
            client.request('POST','/connect',body,{'Authorization':'Bearer secret'})
            response=client.getresponse();response.read();self.assertEqual(response.status,200)
            original=client.sock
            client.request('POST','/arm',body,{'Authorization':'Bearer wrong'})
            self.assertIs(client.sock,original)
            response=client.getresponse();response.read();self.assertEqual(response.status,400)
            self.assertFalse(gate.armed)
        finally:client.close();server.shutdown();server.server_close()
