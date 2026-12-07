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

class PairingAddressTests(unittest.TestCase):
 def test_rejects_unusable_or_ipv6_with_actionable_error(self):
  from network import pairing_ipv4
  for value in ('-','—',None,'2409:40c0:104e:b2b5:1c67:7d27:4113:bc15','127.0.0.1','192.0.0.3','0.0.0.0','169.254.1.2'):
   with self.subTest(value=value),self.assertRaisesRegex(ValueError,'IPv4 LAN'):pairing_ipv4(value)
  self.assertEqual(pairing_ipv4('192.168.1.22'),'192.168.1.22')
 def test_route_fallback_when_hostname_has_no_address(self):
  from network import machine_info
  with patch('network.socket.getaddrinfo',side_effect=OSError),patch('network.socket.socket') as sock:
   sock.return_value.__enter__.return_value.getsockname.return_value=('192.168.1.22',0)
   self.assertEqual(machine_info(),{'ip':'192.168.1.22'})
 def test_ipv4_preferred_when_hostname_only_has_ipv6(self):
  from network import machine_info
  with patch('network.socket.getaddrinfo',return_value=[(socket.AF_INET6,None,None,None,('2001:db8::1',0,0,0))]),patch('network.socket.socket') as sock:
   sock.return_value.__enter__.return_value.getsockname.return_value=('192.168.1.22',0)
   self.assertEqual(machine_info(),{'ip':'192.168.1.22'})
