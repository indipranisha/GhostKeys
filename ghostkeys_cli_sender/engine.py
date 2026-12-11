import random, string, threading, time
from .common import settings, valid_transfer
from .batch_sender import transmit_batches

class Playback:
    """Cooperative pause/stop, preserving both the character cursor and remaining delay."""
    def __init__(self):
        self.stopped = threading.Event()
        self.paused = threading.Event()
    def wait(self, seconds, progress=None):
        remaining = seconds
        while remaining > 0 or self.paused.is_set():
            if self.stopped.is_set(): return False
            if self.paused.is_set():
                self.stopped.wait(.02)
                continue
            if progress: progress(max(0, round(remaining * 1000)))
            started = time.monotonic()
            self.stopped.wait(min(.02, remaining))
            remaining -= time.monotonic() - started
        return not self.stopped.is_set()

def transmit(client, text, config, playback, report, on_key=None, *, pause_rng=None, mistake_rng=None, on_transfer=None):
    session = None
    # Independent streams: adding corrected mistakes must not shift pause positions.
    pause_rng=random.Random() if pause_rng is None else pause_rng
    mistake_rng=random.Random() if mistake_rng is None else mistake_rng
    try:
        if not playback.wait(config['countdown']/1000, lambda ms: report(f'Starts in {ms} ms — focus destination')): return
        session = client.request('begin')['session']
        timing = settings(config['wpm'], config['frequency'], config['pause_min']/1000, config['pause_max']/1000)
        wpm, frequency, low, high = timing
        def interval():return pause_rng.randint(1,frequency) if config['random_pauses'] else frequency
        next_pause=interval() if frequency else None
        if config.get('typing_mode','char') == 'batch':
            transmit_batches(client,session,text,config,playback,report,on_key,on_transfer)
            return
        for index, char in enumerate(text, 1):
            if not playback.wait(0): return
            if on_key:on_key('sending',index-1,index)
            # Advance only after acknowledgement; never retry an uncertain key automatically.
            if config.get('mistakes') and char in string.ascii_letters and mistake_rng.random()*100 < config.get('mistake_rate',2):
                alphabet=string.ascii_uppercase if char.isupper() else string.ascii_lowercase
                wrong=mistake_rng.choice(alphabet.replace(char,''))
                reply=client.request('corrected_key', {'session':session,'char':char,'wrong':wrong})
            else:
                reply=client.request('key', {'session': session, 'char': char})
            if on_transfer and isinstance(reply,dict) and valid_transfer(reply.get('transfer')):on_transfer(reply['transfer'])
            if on_key:on_key('sent',index-1,index)
            report(f'Sent {index}/{len(text)} characters')
            if index < len(text):
                if not playback.wait(60/(5*wpm)):return
                if next_pause is not None and index==next_pause:
                    extra=pause_rng.uniform(low,high)
                    if not playback.wait(extra,lambda ms:report(f'Random pause · {ms} ms remaining' if config['random_pauses'] else f'Pause · {ms} ms remaining')):return
                    next_pause=index+interval()
        report('Completed')
    finally:
        if session:
            try: client.request('stop', {'session': session})
            except Exception: pass
