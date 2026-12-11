"""Shared validation and timing; no platform dependencies."""
import random
import math

# Application heartbeat; an SSH daemon alone is not a live GhostKeys peer.
HEARTBEAT_SECONDS = 1.0
STATUS_TIMEOUT_SECONDS = 4.0
LEASE_SECONDS = 5.0

class TransferStats:
    """Intended receiver-applied text, without storing the text itself."""
    def __init__(self):
        self.characters=self.words=self.bytes=0;self.in_word=False
    def add(self,text):
        self.characters+=len(text);self.bytes+=len(text.encode('utf-8'))
        for char in text:
            if char.isspace():self.in_word=False
            else:
                if not self.in_word:self.words+=1
                self.in_word=True
    def snapshot(self):
        return {'characters':self.characters,'words':self.words,'bytes':self.bytes}

def valid_transfer(stats):
    return isinstance(stats,dict) and all(type(stats.get(key)) is int and stats[key]>=0 for key in ('characters','words','bytes')) and stats['words']<=stats['characters']<=stats['bytes']

class PeerHealth:
    def __init__(self):
        self.last_seen = None
    def seen(self, now):
        self.last_seen = now
    def clear(self):
        self.last_seen = None
    def fresh(self, now):
        return self.last_seen is not None and 0 <= now-self.last_seen < STATUS_TIMEOUT_SECONDS

def settings(wpm, frequency, low, high):
    wpm, frequency, low, high = float(wpm), int(frequency), float(low), float(high)
    if not all(math.isfinite(v) for v in (wpm, low, high)):
        raise ValueError('Settings must be finite numbers')
    if not 1 <= wpm <= 800 or not 0 <= frequency <= 10000 or not 0 <= low <= high <= 30:
        raise ValueError('WPM: 1–800; pause every: 0–10000 characters; pause: 0–30 seconds')
    return wpm, frequency, low, high

def normalize(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    if any(ord(c) < 32 and c != '\n' or ord(c) == 127 for c in text):
        raise ValueError('Tabs and control characters are unsupported; replace tabs explicitly with spaces')
    return text

def delay(index, config, rng=random):
    wpm, frequency, low, high = config
    return 60 / (5 * wpm) + (rng.uniform(low, high) if frequency and index % frequency == 0 else 0)


def text_counts(text):
    """UI counts: Unicode code points, literal spaces, punctuation-ended sentences."""
    import re
    return {'words':len(text.split()),'characters':len(text),'spaces':text.count(' '),
            'sentences':len(re.findall(r'[.!?。！？]+(?=\s|$)',text))}

class TransferRates:
    """Sample receiver-acknowledged text counters; never count transport overhead."""
    def __init__(self):self.previous=None;self.time=None
    def sample(self,stats,now):
        zero={key:0.0 for key in ('bytes','characters','words')}
        if not valid_transfer(stats):return zero
        result=zero
        if self.previous is not None and now>self.time and all(stats[k]>=self.previous[k] for k in zero):
            result={k:(stats[k]-self.previous[k])/(now-self.time) for k in zero}
        self.previous=dict(stats);self.time=now
        return result
