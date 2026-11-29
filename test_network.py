import unittest
from unittest.mock import patch
import socket
from network import resolve_address,display_ip,details
class NetworkTests(unittest.TestCase):
 def test_ip_families(self):
  self.assertEqual(resolve_address('192.168.1.2','IPv4'),'192.168.1.2')
  self.assertEqual(resolve_address('2001:db8::1','IPv6'),'2001:db8::1')
  with patch('network.socket.getaddrinfo',return_value=[(socket.AF_INET,None,None,None,('192.0.2.3',0))]):self.assertEqual(resolve_address('fixture.local'),'192.0.2.3')
 def test_status_labels(self):
  text=details('192.0.2.1','2001:db8::2',8765,8766,22)
  for label in ('Sender IP:','Receiver IP:','Local Port: 8765','Receiver Port: 8766'):self.assertIn(label,text)
  self.assertNotIn('MAC',text);self.assertEqual(display_ip('hostname.local'),'—')
if __name__=='__main__':unittest.main()
