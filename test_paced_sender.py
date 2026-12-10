import unittest
from linux_sender import transmit,Playback
from connection import DEFAULTS
from batch_sender import batch_settings

class Client:
    features={'humanised_batch_v2','paced_batch_v1'}
    def __init__(self,fail=None,playback=None):self.calls=[];self.fail=fail;self.job=None;self.playback=playback;self.paused_once=False;self.remote_paused=False
    def request(self,path,data=None):
        self.calls.append((path,data))
        if path=='begin':return {'session':'test'}
        if path=='batch_control':
            self.remote_paused=data['paused']
            if data['paused']:self.playback.paused.clear();self.paused_once=True
            return {'paused':data['paused']}
        if path=='batch_submit':
            if self.fail=='lost':raise OSError('lost acknowledgement')
            self.job=data
            if self.playback:self.playback.paused.set()
            return {'id':str(data['index']),'index':data['index'],'applied':0,'next_index':data['index'],'state':'running','complete':False}
        if path=='batch_status':
            index=self.job['index'];n=len(self.job['text']);state='done'
            if self.fail=='partial':n=2;state='error'
            if self.remote_paused:n=0;state='running'
            return {'id':str(index),'index':index,'applied':n,'next_index':index+n,'state':state,'complete':state=='done'}
        return {}

class PacedSenderTests(unittest.TestCase):
    def send(self,client,text='a'*35,playback=None,**changes):
        config={**DEFAULTS,'countdown':0,'frequency':0,'wpm':800,'typing_mode':'batch','batch_size':16,**changes}
        transmit(client,text,config,playback or Playback(),lambda m:None)
    def test_capability_chunks_and_exact_order(self):
        client=Client();self.send(client,' a  b\n'+('x'*35))
        chunks=[d for p,d in client.calls if p=='batch_submit']
        self.assertEqual(''.join(d['text'] for d in chunks),' a  b\n'+('x'*35))
        self.assertEqual([d['index'] for d in chunks],[0,16,32]);self.assertTrue(chunks[-1]['final'])
    def test_ambiguous_ack_is_never_replayed(self):
        client=Client('lost')
        with self.assertRaises(OSError):self.send(client)
        self.assertEqual([p for p,d in client.calls],['begin','batch_submit','stop'])
    def test_partial_error_is_never_replayed(self):
        client=Client('partial')
        with self.assertRaises(ValueError):self.send(client)
        self.assertEqual(sum(p=='batch_submit' for p,d in client.calls),1)
        self.assertEqual(client.calls[-1][0],'stop')
    def test_humanisation_and_low_speed_are_forwarded_to_mac(self):
        client=Client();self.send(client,'a',wpm=100,frequency=2,mistakes=True,mistake_rate=70,random_pauses=True)
        options=next(d['options'] for p,d in client.calls if p=='batch_submit')
        self.assertEqual(options['wpm'],100);self.assertEqual(options['frequency'],2)
        self.assertTrue(options['mistakes']);self.assertTrue(options['random_pauses'])
        self.assertNotIn('key',[p for p,d in client.calls])
    def test_explicit_character_mode_never_batches(self):
        client=Client();self.send(client,'a',typing_mode='char')
        self.assertEqual([p for p,d in client.calls],['begin','key','stop'])
    def test_size_bounds_and_short_final_chunk(self):
        for size in (2,64,128):
            client=Client();self.send(client,'abc',batch_size=size)
            self.assertTrue(all(len(d['text'])<=size for p,d in client.calls if p=='batch_submit'))
        for size in (1,129,True,2.5):
            with self.assertRaises(ValueError):batch_settings('batch',size)
    def test_extended_capability_and_legacy_limit(self):
        for extended,expected in ((True,[128,2]),(False,[64,64,2])):
            client=Client();client.features=set(client.features)
            if extended:client.features.add('batch_128_v1')
            text='a  b\n'+('x'*125)
            self.send(client,text,batch_size=128)
            chunks=[d['text'] for p,d in client.calls if p=='batch_submit']
            self.assertEqual(list(map(len,chunks)),expected)
            self.assertEqual(''.join(chunks),text)

    def test_pause_resume_keeps_the_in_flight_job(self):
        playback=Playback();client=Client(playback=playback)
        self.send(client,'abc',playback)
        controls=[d['paused'] for p,d in client.calls if p=='batch_control']
        self.assertEqual(controls,[True,False]);self.assertEqual(sum(p=='batch_submit' for p,d in client.calls),1)
    def test_old_receiver_rejected_before_submitting_text(self):
        client=Client();client.features={'paced_batch_v1'}
        with self.assertRaises(ValueError):self.send(client)
        self.assertNotIn('batch_submit',[p for p,d in client.calls])

class BatchPreferenceTests(unittest.TestCase):
    def test_preferences_roundtrip_without_secrets(self):
        import tempfile,json
        from pathlib import Path
        from unittest.mock import patch
        import connection
        with tempfile.TemporaryDirectory() as directory,patch.object(connection,'CONFIG_DIR',Path(directory)):
            config={**DEFAULTS,'typing_mode':'batch','batch_size':64,'password':'not-for-config','token':'not-for-config'}
            connection.save_preferences(config)
            saved=json.loads((Path(directory)/'sender.json').read_text())
            self.assertEqual(saved['batch_size'],64);self.assertEqual(connection.load_config()['typing_mode'],'batch')
            self.assertNotIn('password',saved);self.assertNotIn('token',saved)
    def test_legacy_fast_path_preference_migrates_to_batch(self):
        import tempfile,json
        from pathlib import Path
        from unittest.mock import patch
        import connection
        with tempfile.TemporaryDirectory() as directory,patch.object(connection,'CONFIG_DIR',Path(directory)):
            config={k:v for k,v in DEFAULTS.items() if k not in ('typing_mode','batch_size')}
            config.update(wpm=800,frequency=0,mistakes=False)
            (Path(directory)/'sender.json').write_text(json.dumps(config))
            self.assertEqual(connection.load_config()['typing_mode'],'batch')
            config['mistakes']=True;(Path(directory)/'sender.json').write_text(json.dumps(config))
            self.assertEqual(connection.load_config()['typing_mode'],'char')
