"""A real local SSH handshake/forwarding test; no external host or credentials."""
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import select
import socket
import tempfile
import threading
import unittest
from unittest.mock import patch
import paramiko
import connection

class SSHServer(paramiko.ServerInterface):
    def __init__(self):self.destinations={}
    def check_auth_password(self,username,password):return paramiko.AUTH_SUCCESSFUL if (username,password)==('tester','fixture') else paramiko.AUTH_FAILED
    def get_allowed_auths(self,username):return 'password'
    def check_channel_direct_tcpip_request(self,channel_id,origin,destination):
        self.destinations[channel_id]=destination;return paramiko.OPEN_SUCCEEDED

class TransportTests(unittest.TestCase):
    def test_verified_ssh_forward_and_token_request(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                if self.headers.get('Authorization')!='Bearer fixture-token':self.send_error(403);return
                body=json.dumps({'owner':data['client_id'],'forwarded':True}).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        http=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
        listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen();listener.settimeout(.2)
        stopped=threading.Event();transports=[];key=paramiko.RSAKey.generate(2048)
        def forward(channel,destination):
            try:
                with socket.create_connection(destination) as remote:
                    while not stopped.is_set():
                        ready,_,_=select.select([channel,remote],[],[],.1)
                        for source in ready:
                            data=source.recv(65536)
                            if not data:return
                            (remote if source is channel else channel).sendall(data)
            except (OSError,EOFError):pass
            finally:channel.close()
        def serve():
            while not stopped.is_set():
                try:client,_=listener.accept()
                except socket.timeout:continue
                except OSError:return
                transport=paramiko.Transport(client);transports.append(transport);transport.add_server_key(key);server=SSHServer()
                try:
                    transport.start_server(server=server)
                    while not stopped.is_set() and transport.is_active():
                        channel=transport.accept(.1)
                        if channel:threading.Thread(target=forward,args=(channel,server.destinations[channel.get_id()]),daemon=True).start()
                except (OSError,EOFError,paramiko.SSHException):pass
        threading.Thread(target=serve,daemon=True).start()
        with socket.socket() as probe:probe.bind(('127.0.0.1',0));local_port=probe.getsockname()[1]
        config={**connection.DEFAULTS,'host':'127.0.0.1','username':'tester','ssh_port':listener.getsockname()[1],'receiver_port':http.server_port,'local_port':local_port}
        tunnel=connection.Tunnel();fingerprints=[]
        try:
            with tempfile.TemporaryDirectory() as directory,patch.object(connection,'CONFIG_DIR',Path(directory)):
                tunnel.connect(config,'fixture',lambda host,fingerprint:fingerprints.append(fingerprint) or True)
                reply=connection.ReceiverClient(local_port,'fixture-token','fixture-client').request('heartbeat')
                self.assertTrue(reply['forwarded']);self.assertEqual(reply['owner'],'fixture-client')
                self.assertTrue(fingerprints[0].startswith('SHA256:'))
                self.assertTrue((Path(directory)/'known_hosts').exists())
        finally:
            tunnel.close();stopped.set();listener.close()
            for transport in transports:transport.close()
            http.shutdown();http.server_close()

if __name__=='__main__':unittest.main()
