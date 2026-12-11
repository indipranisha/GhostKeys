import json
import socket
import threading
import unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from ghostkeys_cli_sender.connection import ReceiverClient

class PersistentClientTests(unittest.TestCase):
    def test_socket_reuse_idle_expiry_and_no_replay(self):
        connections=[];requests=[]
        class Handler(BaseHTTPRequestHandler):
            protocol_version='HTTP/1.1'
            def log_message(self,*args):pass
            def do_POST(self):
                self.rfile.read(int(self.headers['Content-Length']))
                connections.append(self.client_address);requests.append(self.path)
                if self.path=='/lost':
                    self.connection.shutdown(socket.SHUT_RDWR);self.close_connection=True;return
                body=b'{}';self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        client=ReceiverClient(server.server_port,'secret','a'*32)
        try:
            client.request('first');client.request('second');self.assertEqual(connections[0],connections[1])
            client.local.last_used-=3;client.request('after-idle');self.assertNotEqual(connections[1],connections[2])
            with self.assertRaises(Exception):client.request('lost')
            self.assertEqual(requests.count('/lost'),1)
        finally:client.close();server.shutdown();server.server_close()

    def test_cancel_works_with_v2_only_receivers(self):
        client=ReceiverClient(1,'test','a'*32);client.features={'humanised_batch_v2'};client.active_session='session'
        calls=[];client.request=lambda path,data:calls.append((path,data))
        client.cancel_session();self.assertEqual(calls,[('stop',{'session':'session'})])
