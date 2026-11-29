import threading
import time
import unittest
from unittest.mock import patch
from linux_sender import Playback,transmit
from common import settings,normalize
from connection import DEFAULTS
class SenderTests(unittest.TestCase):
    def test_validation(self):
        self.assertEqual(settings(400,0,0,0)[0],400)
        for value in (401,float('nan')):
            with self.assertRaises(ValueError):settings(value,40,1,2)
        self.assertEqual(normalize(' a  b\r\n\r\n '),' a  b\n\n ')
    def test_pause_preserves_next_character(self):
        playback=Playback();output=[];first=threading.Event()
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'test'}
                if path=='key':
                    output.append(data['char'])
                    if len(output)==1:playback.paused.set();first.set()
                return {}
        config={**DEFAULTS,'countdown':0,'wpm':400,'frequency':0}
        worker=threading.Thread(target=transmit,args=(Client(),' a\n ',config,playback,lambda message:None));worker.start()
        self.assertTrue(first.wait(1));time.sleep(.08);self.assertEqual(output,[' '])
        playback.paused.clear();worker.join(2);self.assertFalse(worker.is_alive());self.assertEqual(''.join(output),' a\n ')
    def test_failed_ack_is_not_retried(self):
        calls=[]
        class Client:
            def request(self,path,data=None):
                calls.append(path)
                if path=='begin':return {'session':'test'}
                if path=='key':raise OSError('lost acknowledgement')
        with self.assertRaises(OSError):transmit(Client(),'abc',{**DEFAULTS,'countdown':0},Playback(),lambda message:None)
        self.assertEqual(calls,['begin','key','stop'])
    def test_stop_interrupts_pause(self):
        p=Playback();p.paused.set();result=[]
        worker=threading.Thread(target=lambda:result.append(p.wait(1)));worker.start();p.stopped.set();worker.join(1)
        self.assertEqual(result,[False])
if __name__=='__main__':unittest.main()
