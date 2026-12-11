"""Mac timing and cancellation for asynchronous humanised jobs."""
import random
import threading
import time
import unittest
from ghostkeys_cli_receiver.protocol import Gate

OPTIONS=dict(wpm=800,frequency=0,pause_min=0,pause_max=0,random_pauses=False,mistakes=False,mistake_rate=0)

class Backend:
    def __init__(self):self.output='';self.events=[];self.target=1;self.first=threading.Event()
    def check(self):pass
    def focus(self):return self.target
    def emit(self,char):
        self.events.append((char,time.perf_counter()));self.first.set()
        self.output=self.output[:-1] if char=='\b' else self.output+char

class JobTests(unittest.TestCase):
    def setUp(self):
        self.backend=Backend();self.gate=Gate(self.backend);self.owner='a'*32
        self.gate.connect(self.owner,{});self.gate.arm();self.session=self.gate.begin()
    def submit(self,text,index=0,final=True,**options):
        with self.gate.lock:return self.gate.batch_player.submit(self.session,index,text,{**OPTIONS,**options},final)
    def status(self,job):
        with self.gate.lock:
            self.gate.touch(self.owner)
            return self.gate.batch_player.snapshot(self.session,job['id'])
    def finish(self,job,timeout=15):
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            result=self.status(job)
            if result['state'] in ('done','error','cancelled'):return result
            time.sleep(.005)
        self.fail('Batch did not finish')
    def tearDown(self):self.gate.disarm()
    def test_128_chars_exact_with_progress_and_no_duplicate(self):
        text='a  b\n'+('x'*123);job=self.submit(text)
        self.assertEqual(job['applied'],0)
        with self.assertRaises(ValueError):self.submit(text)
        result=self.finish(job)
        self.assertEqual(result['state'],'done');self.assertEqual(result['applied'],128)
        self.assertEqual(self.backend.output,text)
        with self.assertRaises(ValueError):self.submit(text)
    def test_invalid_job_is_rejected_before_typing(self):
        for text,options in [('x'*129,{}),('a',{'pause_min':True}),('a',{'wpm':float('nan')}),('a',{'mistake_rate':101}),('a',{'frequency':10001}),('a',{'pause_max':30001})]:
            with self.assertRaises(ValueError):self.submit(text,**options)
        self.assertEqual(self.backend.output,'')
    def test_fixed_pause_crosses_batch_boundary(self):
        first=self.submit('ab',final=False,frequency=2,pause_min=70,pause_max=70)
        self.assertEqual(self.finish(first)['state'],'done')
        second=self.submit('cd',index=2,frequency=2,pause_min=70,pause_max=70)
        self.finish(second)
        self.assertEqual(self.backend.output,'abcd')
        times=[t for c,t in self.backend.events]
        self.assertGreaterEqual(times[2]-times[1],.08)
    def test_corrected_mistakes_and_random_pauses_together(self):
        player=self.gate.batch_player
        player.pause_rng=random.Random(29);player.mistake_rng=random.Random(7)
        job=self.submit('a b\nC',frequency=2,pause_min=35,pause_max=35,random_pauses=True,mistakes=True,mistake_rate=100)
        result=self.finish(job)
        self.assertEqual(result['state'],'done');self.assertEqual(self.backend.output,'a b\nC')
        self.assertEqual(sum(c=='\b' for c,t in self.backend.events),3)
        self.assertEqual(result['transfer']['characters'],5)
        # Spaces/newlines are emitted literally, never chosen for correction.
        self.assertEqual(sum(c==' ' for c,t in self.backend.events),1)
    def test_pause_resume_freezes_cursor_and_remaining_delay(self):
        job=self.submit('abc',frequency=1,pause_min=200,pause_max=200)
        self.assertTrue(self.backend.first.wait(1))
        with self.gate.lock:self.gate.batch_player.control(self.session,True)
        before=self.status(job)['applied'];time.sleep(.25)
        self.assertEqual(self.status(job)['applied'],before)
        with self.gate.lock:self.gate.batch_player.control(self.session,False)
        self.assertEqual(self.finish(job)['state'],'done');self.assertEqual(self.backend.output,'abc')
    def test_long_pause_does_not_block_stop_disarm_disconnect_or_expiry(self):
        for operation in ('end_session','disarm','disconnect','expire'):
            with self.subTest(operation=operation):
                self.setUp();job=self.submit('abc',frequency=1,pause_min=30000,pause_max=30000)
                self.assertTrue(self.backend.first.wait(1));started=time.monotonic()
                with self.gate.lock:
                    if operation=='expire':self.gate.last_seen=time.monotonic()-6
                    getattr(self.gate,operation)()
                self.assertLess(time.monotonic()-started,.1)
                time.sleep(.05);self.assertEqual(self.backend.output,'a')
                self.assertEqual(self.gate.batch_player.snapshot(self.session,job['id'])['state'],'cancelled')
    def test_focus_change_stops_next_character(self):
        job=self.submit('abc',frequency=1,pause_min=50,pause_max=50)
        self.assertTrue(self.backend.first.wait(1));self.backend.target=2
        result=self.finish(job)
        self.assertEqual(result['state'],'cancelled');self.assertEqual(self.backend.output,'a')
    def test_lost_old_worker_does_not_reset_new_session(self):
        job=self.submit('ab',frequency=1,pause_min=30000,pause_max=30000)
        self.assertTrue(self.backend.first.wait(1))
        with self.gate.lock:
            self.gate.end_session();self.session=self.gate.begin()
        new=self.submit('Z');self.assertEqual(self.finish(new)['state'],'done')
        time.sleep(.04);self.assertEqual(self.backend.output,'aZ')
        self.assertEqual(self.gate.batch_cursor,1)
