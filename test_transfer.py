import unittest
from common import TransferStats,valid_transfer
from network import transfer_details
class TransferTests(unittest.TestCase):
 def test_words_and_utf8_totals_across_chunks_and_sends(self):
  stats=TransferStats()
  for text in ['hel','lo','  wor','ld\n','🙂 ']:stats.add(text)
  self.assertEqual(stats.snapshot(),{'words':3,'characters':len('hello  world\n🙂 '),'bytes':len('hello  world\n🙂 '.encode())})
  self.assertTrue(valid_transfer(stats.snapshot()))
 def test_invalid_telemetry_is_rejected_and_summary_has_no_connection_state(self):
  for value in (None,{}, {'words':-1,'characters':1,'bytes':1},{'words':2,'characters':1,'bytes':1},{'words':0,'characters':'1','bytes':1}):self.assertFalse(valid_transfer(value))
  text=transfer_details({'words':12,'characters':1234,'bytes':1300},150)
  self.assertIn('12 words · 1,234 characters · 1,300 bytes',text)
  self.assertIn('150 B/s',text);self.assertNotIn('Connected',text);self.assertNotIn('Disconnected',text)
if __name__=='__main__':unittest.main()
