"""Mac-side paced batch jobs. No queue, retries, credentials, or GUI operations."""
import random
import secrets
import string
import threading
import time
from .common import normalize, settings
from .diagnostics import diagnostic

FEATURE = 'humanised_batch_v2'


def validate_options(options):
    if not isinstance(options, dict):
        raise ValueError('Batch timing options are required')
    required = {'wpm', 'frequency', 'pause_min', 'pause_max', 'random_pauses', 'mistakes', 'mistake_rate'}
    if set(options) != required:
        raise ValueError('Invalid batch timing options')
    if any(type(options[k]) is not int for k in ('frequency', 'pause_min', 'pause_max', 'mistake_rate')):
        raise ValueError('Batch intervals, milliseconds and rate must be integers')
    if any(type(options[k]) is not bool for k in ('random_pauses', 'mistakes')):
        raise ValueError('Invalid humanisation switches')
    if isinstance(options['wpm'], bool) or not isinstance(options['wpm'], (int, float)):
        raise ValueError('Invalid typing speed')
    settings(options['wpm'], options['frequency'], options['pause_min']/1000, options['pause_max']/1000)
    if not 0 <= options['mistake_rate'] <= 100:
        raise ValueError('Mistake rate must be 0–100 percent')
    return options.copy()


class BatchPlayer:
    def __init__(self, gate):
        self.gate = gate
        self.job = None
        self.begin()

    def begin(self):
        self.cancel()
        self.job = None
        self.options = None
        self.paused = False
        self.next_pause = None
        self.pause_rng = random.Random()
        self.mistake_rng = random.Random()

    def cancel(self):
        if self.job and self.job['state'] not in ('done', 'error', 'cancelled'):
            self.job['state'] = 'cancelled'
        self.paused = False

    def _interval(self):
        n = self.options['frequency']
        return self.pause_rng.randint(1, n) if self.options['random_pauses'] else n

    def submit(self, session, index, text, options, final):
        # Caller holds gate.lock and has authenticated/touched the sender.
        options = validate_options(options)
        if (type(index) is not int or index < 0 or not isinstance(text, str)
                or not 1 <= len(text) <= 128 or normalize(text) != text or type(final) is not bool):
            raise ValueError('Expected 1–128 supported characters and a valid cursor')
        g = self.gate
        if not g.armed or not g.session or session != g.session or index != g.batch_cursor:
            raise ValueError('Invalid batch cursor or session; do not replay')
        if g.batch_busy or (self.job and self.job['state'] != 'done'):
            raise ValueError('Previous batch is unfinished; do not replay')
        if self.options is not None and options != self.options:
            raise ValueError('Timing cannot change within a typing session')
        if self.options is None:
            self.options = options
            self.next_pause = self._interval() if options['frequency'] else None
        job = {'id': secrets.token_hex(16), 'session': session, 'index': index,
               'applied': 0, 'text': text, 'state': 'running', 'final': final}
        self.job = job
        g.batch_busy = True
        threading.Thread(target=self._run, args=(job,), daemon=True).start()
        return self.snapshot(session, job['id'])

    def snapshot(self, session, job_id):
        job = self.job
        if not job or job['session'] != session or job['id'] != job_id:
            raise ValueError('Unknown batch; inspect destination before restarting')
        result = {k: job[k] for k in ('id', 'index', 'applied', 'state')}
        result.update(next_index=job['index']+job['applied'], complete=job['state']=='done',
                      paused=self.paused, transfer=self.gate.transfer.snapshot())
        if 'error' in job:
            result['error'] = diagnostic(job['error'])
        return result

    def control(self, session, paused):
        if not self.gate.session or session != self.gate.session or type(paused) is not bool:
            raise ValueError('Invalid session or pause state')
        self.paused = paused
        return {'paused': paused}

    def _check(self, job):
        g = self.gate
        g.expire()  # Only authenticated requests renew the owner lease, never this worker.
        if (self.job is not job or job['state'] == 'cancelled'
                or not g.armed or g.session != job['session']):
            raise ValueError('Session ended; inspect acknowledged text before restarting')

    def _wait(self, job, seconds):
        remaining = seconds
        last = time.perf_counter()
        while True:
            with self.gate.lock:
                self._check(job)
                paused = self.paused
                now = time.perf_counter()
                if not paused:
                    remaining -= now-last
                if not paused and remaining <= 0:
                    return
                last = now
            time.sleep(min(.02, max(.001, remaining)) if not paused else .02)

    def _run(self, job):
        g = self.gate
        options = self.options
        try:
            for char in job['text']:
                while True:
                    self._wait(job, 0)
                    with g.lock:
                        self._check(job)
                        if self.paused:
                            continue
                        started = time.perf_counter()
                        wrong = None
                        if (options['mistakes'] and char in string.ascii_letters
                                and self.mistake_rng.random()*100 < options['mistake_rate']):
                            alphabet = string.ascii_uppercase if char.isupper() else string.ascii_lowercase
                            wrong = self.mistake_rng.choice(alphabet.replace(char, ''))
                        if wrong is None:
                            g.key(job['session'], char)
                        else:
                            # Existing atomic wrong/backspace/correct operation; controls wait at most
                            # its two short correction sleeps, and focus is checked at each emission.
                            g.corrected_key(job['session'], char, wrong)
                        job['applied'] += 1
                        g.batch_cursor += 1
                        final_char = job['final'] and job['applied'] == len(job['text'])
                        delay = max(0, 60/(5*options['wpm'])-(time.perf_counter()-started))
                        if self.next_pause is not None and g.batch_cursor == self.next_pause:
                            delay += self.pause_rng.uniform(options['pause_min'], options['pause_max'])/1000
                            self.next_pause += self._interval()
                    break
                if not final_char:
                    self._wait(job, delay)
            with g.lock:
                self._check(job)
                job['state'] = 'done'
                g.batch_busy = False
        except Exception as error:
            with g.lock:
                job['error'] = str(error)
                if job['state'] != 'cancelled':
                    job['state'] = 'error'
        finally:
            with g.lock:
                if self.job is job:
                    g.batch_busy = False
