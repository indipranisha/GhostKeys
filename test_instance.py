import queue
import tempfile
import unittest
from app_instance import Instance
class InstanceTests(unittest.TestCase):
 def test_relaunch_restores_existing_and_restart_releases_lock(self):
  events=queue.Queue()
  with tempfile.TemporaryDirectory() as directory:
   first=Instance('receiver',lambda:events.put('show'),directory);self.assertTrue(first.acquire())
   try:
    second=Instance('receiver',lambda:None,directory);self.assertFalse(second.acquire())
    self.assertEqual(events.get(timeout=1),'show');second.close()
   finally:first.close()
   third=Instance('receiver',lambda:None,directory)
   try:self.assertTrue(third.acquire())
   finally:third.close()
 def test_sender_and_receiver_instances_are_separate(self):
  with tempfile.TemporaryDirectory() as directory:
   a=Instance('receiver',lambda:None,directory);b=Instance('sender',lambda:None,directory)
   try:self.assertTrue(a.acquire());self.assertTrue(b.acquire())
   finally:a.close();b.close()
if __name__=='__main__':unittest.main()
