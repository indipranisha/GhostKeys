from pathlib import Path
import socket
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler
from urllib.request import build_opener,ProxyHandler
from receiver_settings import Listener,load,validate,DEFAULTS
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        self.send_response(200);self.end_headers();self.wfile.write(b'listening')
class ReceiverSettingsTests(unittest.TestCase):
    def test_validates_ports(self):
        for value in ('0','65536','22.0','abc','-1'):
            with self.assertRaises(ValueError):validate({'receiver_port':value,'ssh_port':'22'})
        self.assertEqual(validate({'receiver_port':'9000','ssh_port':'2222'})['ssh_port'],2222)
    def test_live_port_change_persists_and_collision_keeps_old_listener(self):
        listener=Listener(0,Handler,{'ip':'127.0.0.1'});self.addCleanup(listener.close)
        opener=build_opener(ProxyHandler({}))
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'preferences.json'
            with socket.socket() as probe:probe.bind(('127.0.0.1',0));new_port=probe.getsockname()[1]
            listener.apply({'receiver_port':new_port,'ssh_port':2222},path)
            self.assertEqual(load(path),{'receiver_port':new_port,'ssh_port':2222,'auto_disarm_minutes':0,'ssh_username':DEFAULTS['ssh_username'],'pairing_ip':''})
            with opener.open(f'http://127.0.0.1:{new_port}') as response:self.assertEqual(response.read(),b'listening')
            with socket.socket() as occupied:
                occupied.bind(('127.0.0.1',0));occupied.listen()
                with self.assertRaises(OSError):listener.apply({'receiver_port':occupied.getsockname()[1],'ssh_port':22},path)
            self.assertEqual(listener.port,new_port);self.assertEqual(load(path)['ssh_port'],2222)
            with opener.open(f'http://127.0.0.1:{new_port}') as response:self.assertEqual(response.status,200)
if __name__=='__main__':unittest.main()

class PairingPreferenceTests(unittest.TestCase):
 def test_manual_ipv4_persists_without_changing_ssh_ports(self):
  import tempfile
  from pathlib import Path
  from receiver_settings import DEFAULTS,save,load,validate
  values={**DEFAULTS,'pairing_ip':'192.168.1.22'}
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'settings.json';save(values,path)
   self.assertEqual(load(path)['pairing_ip'],'192.168.1.22')
   self.assertEqual(load(path)['ssh_port'],22)
  with self.assertRaisesRegex(ValueError,'IPv4 LAN'):validate({**values,'pairing_ip':'2001:db8::1'})
