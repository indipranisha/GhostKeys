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
class ConfigurationTests(unittest.TestCase):
    def test_secrets_stay_out_of_config(self):
        import tempfile,json
        from pathlib import Path
        import connection
        import keyring
        config={**connection.DEFAULTS,'host':'test-host','username':'test-user'}
        with tempfile.TemporaryDirectory() as directory,patch.object(connection,'CONFIG_DIR',Path(directory)),patch.object(keyring,'set_password') as store:
            connection.save_config(config,'fixture-password','fixture-token',True)
            payload=(Path(directory)/'sender.json').read_text()
            self.assertNotIn('fixture-password',payload);self.assertNotIn('fixture-token',payload)
            self.assertEqual(store.call_count,2)
            self.assertEqual(connection.load_config()['host'],'test-host')

class MistakeTests(unittest.TestCase):
    def test_mistakes_only_for_letters_and_pause_between_operations(self):
        calls=[]
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'test'}
                calls.append((path,data));return {}
        config={**DEFAULTS,'countdown':0,'wpm':400,'frequency':0,'mistakes':True,'mistake_rate':100}
        with patch('linux_sender.random.choice',return_value='x'):
            transmit(Client(),'a \n',config,Playback(),lambda message:None)
        self.assertEqual([call[0] for call in calls],['corrected_key','key','key','stop'])
        self.assertEqual(calls[0][1]['char'],'a');self.assertEqual(calls[0][1]['wrong'],'x')

class ProgressTests(unittest.TestCase):
    def test_unacknowledged_character_is_not_marked_sent(self):
        events=[]
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'fixture'}
                if path=='key' and data['char']=='b':raise OSError('lost acknowledgement')
                return {}
        with self.assertRaises(OSError):
            transmit(Client(),'ab',{**DEFAULTS,'countdown':0,'wpm':400,'frequency':0},Playback(),lambda message:None,lambda *event:events.append(event))
        self.assertEqual(events,[('sending',0,1),('sent',0,1),('sending',1,2)])

if __name__=='__main__':unittest.main()
