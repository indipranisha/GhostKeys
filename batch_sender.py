"""One in-flight Mac-paced batch, with acknowledged progress and no replay."""
from common import valid_transfer

FEATURE = 'humanised_batch_v2'


def batch_settings(mode, size):
    if mode not in ('char', 'batch'):
        raise ValueError('Select Character or Batch mode')
    if type(size) is not int or not 2 <= size <= 128:
        raise ValueError('Batch size must be a whole number from 2 to 128 characters')
    return mode, size


def transmit_batches(client, session, text, config, playback, report, on_key, on_transfer):
    _, size = batch_settings(config['typing_mode'], config['batch_size'])
    if FEATURE not in getattr(client, 'features', ()):
        raise ValueError('Update and restart the Mac receiver to use humanised Batch mode')
    options = {key: config[key] for key in ('wpm', 'frequency', 'pause_min', 'pause_max',
                                           'random_pauses', 'mistakes', 'mistake_rate')}
    size=min(size,128 if 'batch_128_v1' in getattr(client,'features',()) else 64)
    cursor = 0
    job = None
    remote_paused = False
    acknowledged = 0
    chunk = ''
    while cursor < len(text):
        if playback.stopped.is_set():
            return
        paused = playback.paused.is_set()
        if paused != remote_paused:
            reply = client.request('batch_control', {'session': session, 'paused': paused})
            if reply.get('paused') is not paused:
                raise ValueError('Pause acknowledgement is ambiguous; inspect destination')
            remote_paused = paused
        if job is None:
            if paused:
                client.request('heartbeat')
                playback.stopped.wait(.1)
                continue
            chunk = text[cursor:cursor+size]
            if on_key:
                on_key('sending', cursor, cursor+len(chunk))
            reply = client.request('batch_submit', {'session': session, 'index': cursor,
                                   'text': chunk, 'options': options, 'final': cursor+len(chunk)==len(text)})
            job = reply.get('id')
            if not isinstance(job, str) or not job:
                raise ValueError('Missing batch acknowledgement; inspect destination before restarting')
            acknowledged = 0
        else:
            reply = client.request('batch_status', {'session': session, 'id': job})
        applied = reply.get('applied')
        state = reply.get('state')
        if (reply.get('id') != job or type(applied) is not int
                or not acknowledged <= applied <= len(chunk) or reply.get('index') != cursor
                or reply.get('next_index') != cursor+applied
                or state not in ('running', 'done', 'error', 'cancelled')
                or reply.get('complete') is not (state == 'done')
                or state == 'done' and applied != len(chunk)):
            raise ValueError('Ambiguous batch progress; inspect destination before restarting')
        if on_transfer and valid_transfer(reply.get('transfer')):
            on_transfer(reply['transfer'])
        if applied > acknowledged:
            if on_key:
                on_key('sent', cursor+acknowledged, cursor+applied)
            acknowledged = applied
        report(f'Sent {cursor+applied}/{len(text)} characters' + (' · Paused' if paused else ''))
        if state in ('error', 'cancelled'):
            if playback.stopped.is_set():
                return
            raise ValueError(reply.get('error', 'Session ended; inspect acknowledged text'))
        if state == 'done':
            cursor += applied
            job = None
        else:
            playback.stopped.wait(.1)
    report('Completed')
