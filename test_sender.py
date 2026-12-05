import threading
import time
import unittest
from unittest.mock import patch
from linux_sender import Playback,transmit
from common import settings,normalize
from connection import DEFAULTS
class SenderTests(unittest.TestCase):
    def test_validation(self):
        self.assertEqual(settings(800,0,0,0)[0],800)
        for value in (801,float('nan')):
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

    def test_legacy_ipv6_and_sender_address_preferences_are_ignored(self):
        import tempfile,json
        from pathlib import Path
        import connection
        config={**DEFAULTS,'host':'192.0.2.10','ip_family':'IPv6','sender_ip':'2001:db8::1'}
        with tempfile.TemporaryDirectory() as directory,patch.object(connection,'CONFIG_DIR',Path(directory)):
            (Path(directory)/'sender.json').write_text(json.dumps(config))
            loaded=connection.load_config()
            self.assertEqual(loaded['host'],'192.0.2.10')
            self.assertNotIn('ip_family',loaded);self.assertNotIn('sender_ip',loaded)
            with patch('keyring.set_password'):
                connection.save_config(loaded,'fixture-password','fixture-token',True)
            saved=json.loads((Path(directory)/'sender.json').read_text())
            self.assertNotIn('ip_family',saved);self.assertNotIn('sender_ip',saved)

class MistakeTests(unittest.TestCase):
    def test_mistakes_only_for_letters_and_pause_between_operations(self):
        calls=[]
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'test'}
                calls.append((path,data));return {}
        config={**DEFAULTS,'countdown':0,'wpm':400,'frequency':0,'mistakes':True,'mistake_rate':100}
        import random
        transmit(Client(),'a \n',config,Playback(),lambda message:None,mistake_rng=random.Random(3))
        self.assertEqual([call[0] for call in calls],['corrected_key','key','key','stop'])
        self.assertEqual(calls[0][1]['char'],'a');self.assertNotEqual(calls[0][1]['wrong'],'a')

class CombinedTimingTests(unittest.TestCase):
    def record(self,random_pauses,mistakes,frequency=4,text='ab cd\nefg hij klmn opqr'):
        import random
        output=[];pauses=[];operations=[]
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'fixture'}
                if path in ('key','corrected_key'):
                    operations.append(path);output.append(data['char'])
                return {}
        class Clock:
            def wait(self,seconds,progress=None):
                if progress and seconds>0:
                    pauses.append((len(output),seconds));progress(round(seconds*1000))
                return True
        config={**DEFAULTS,'countdown':0,'frequency':frequency,'pause_min':1000,'pause_max':2000,'random_pauses':random_pauses,'mistakes':mistakes,'mistake_rate':100}
        reports=[]
        transmit(Client(),text,config,Clock(),reports.append,pause_rng=random.Random(29),mistake_rng=random.Random(7))
        self.assertEqual(''.join(output),text)
        return pauses,operations,reports

    def test_random_pauses_are_bounded_and_independent_of_mistakes(self):
        plain,_,_=self.record(True,False)
        corrected,operations,reports=self.record(True,True)
        self.assertEqual(plain,corrected)
        self.assertGreater(len(corrected),0);self.assertIn('corrected_key',operations)
        gaps=[b-a for a,b in zip([0]+[p[0] for p in corrected],[p[0] for p in corrected])]
        self.assertTrue(all(1<=gap<=4 for gap in gaps));self.assertGreater(len(set(gaps)),1)
        self.assertTrue(all(1<=duration<=2 for _,duration in corrected))
        self.assertTrue(any('Random pause' in text for text in reports))

    def test_fixed_frequency_and_disabled_pauses_with_mistakes(self):
        pauses,_,_=self.record(False,True)
        self.assertEqual([index for index,_ in pauses],[4,8,12,16,20])
        pauses,_,_=self.record(True,True,frequency=0)
        self.assertEqual(pauses,[])

    def test_pause_resume_preserves_random_wait_and_corrected_character(self):
        import random
        playback=Playback();paused=threading.Event();output=[]
        class Client:
            def request(self,path,data=None):
                if path=='begin':return {'session':'fixture'}
                if path=='corrected_key':output.append(data['char'])
                return {}
        def report(message):
            if message.startswith('Random pause') and not paused.is_set():
                playback.paused.set();paused.set()
        config={**DEFAULTS,'countdown':0,'frequency':1,'pause_min':80,'pause_max':80,'wpm':400,'random_pauses':True,'mistakes':True,'mistake_rate':100}
        worker=threading.Thread(target=lambda:transmit(Client(),'ab',config,playback,report,pause_rng=random.Random(1)))
        worker.start()
        try:
            self.assertTrue(paused.wait(1));time.sleep(.12);self.assertEqual(output,['a'])
            playback.paused.clear();worker.join(2)
            self.assertFalse(worker.is_alive());self.assertEqual(output,['a','b'])
        finally:playback.stopped.set();worker.join(2)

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
