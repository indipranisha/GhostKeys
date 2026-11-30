import unittest
from common import PeerHealth, STATUS_TIMEOUT_SECONDS, HEARTBEAT_SECONDS, LEASE_SECONDS

class HealthTests(unittest.TestCase):
    def test_only_recent_application_acknowledgements_are_live(self):
        health=PeerHealth()
        self.assertFalse(health.fresh(10))
        health.seen(10)
        self.assertTrue(health.fresh(10+HEARTBEAT_SECONDS))
        self.assertFalse(health.fresh(10+STATUS_TIMEOUT_SECONDS))
        health.seen(20);health.clear()
        self.assertFalse(health.fresh(20))
        self.assertLess(STATUS_TIMEOUT_SECONDS,LEASE_SECONDS)

if __name__=='__main__':unittest.main()
