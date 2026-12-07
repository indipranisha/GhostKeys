import unittest
from common import text_counts,TransferRates
from network import transfer_details
class ProductMetricsTests(unittest.TestCase):
 def test_unicode_spaces_and_sentence_counts(self):
  self.assertEqual(text_counts('Hi  🙂! Next?\n終。 '),{'words':4,'characters':16,'spaces':4,'sentences':3})
  self.assertEqual(text_counts('unfinished')['sentences'],0)
 def test_acknowledged_delta_rates_idle_and_counter_reset(self):
  s=TransferRates();a={'words':0,'characters':0,'bytes':0}
  self.assertEqual(s.sample(a,10),dict.fromkeys(a,0))
  rates=s.sample({'words':2,'characters':8,'bytes':12},12)
  self.assertEqual(rates,{'words':1,'characters':4,'bytes':6})
  summary=transfer_details({'words':2,'characters':8,'bytes':12},rates=rates)
  for unit in ['6 B/s','4.0 char/s','1.0 words/s','240 char/min','60 words/min']:self.assertIn(unit,summary)
  self.assertEqual(s.sample({'words':2,'characters':8,'bytes':12},13),dict.fromkeys(a,0))
  self.assertEqual(s.sample(a,14),dict.fromkeys(a,0))
