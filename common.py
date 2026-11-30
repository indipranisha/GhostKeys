"""Shared validation and timing; no platform dependencies."""
import random
import math

# Application heartbeat; an SSH daemon alone is not a live GhostKeys peer.
HEARTBEAT_SECONDS = 1.0
STATUS_TIMEOUT_SECONDS = 4.0
LEASE_SECONDS = 5.0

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
    if not 1 <= wpm <= 400 or not 0 <= frequency <= 10000 or not 0 <= low <= high <= 30:
        raise ValueError('WPM: 1–400; pause every: 0–10000 characters; pause: 0–30 seconds')
    return wpm, frequency, low, high

def normalize(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    if any(ord(c) < 32 and c != '\n' or ord(c) == 127 for c in text):
        raise ValueError('Tabs and control characters are unsupported; replace tabs explicitly with spaces')
    return text

def delay(index, config, rng=random):
    wpm, frequency, low, high = config
    return 60 / (5 * wpm) + (rng.uniform(low, high) if frequency and index % frequency == 0 else 0)
