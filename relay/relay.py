"""Single-keyboard test relay. Sender HTTP is loopback-only; keyboard HTTP requires TLS."""
import argparse, collections, hmac, http.server, json, os, ssl, threading, time, uuid

class Broker:
    def __init__(self):
        self.condition = threading.Condition()
        self.keyboard = None
        self.seen = 0
        self.pending = None
    def poll(self, device, ack=None):
        with self.condition:
            now = time.monotonic()
            if self.keyboard not in (None, device) and now-self.seen < 5:
                raise ValueError('Another keyboard is active')
            self.keyboard, self.seen = device, now
            if ack is not None and (not isinstance(ack,dict) or not isinstance(ack.get('reply'),dict)):
                raise ValueError('Invalid acknowledgement')
            if ack is not None and self.pending and ack.get('id') == self.pending['id']:
                self.pending['reply'] = ack['reply']
                self.condition.notify_all()
            self.condition.wait_for(lambda: self.pending is not None and 'reply' not in self.pending, timeout=1)
            self.seen = time.monotonic()
            if self.pending and 'reply' not in self.pending:
                return {k:v for k,v in self.pending.items() if k != 'reply'}
            return {}
    def request(self, path, data):
        with self.condition:
            if self.keyboard is None or time.monotonic()-self.seen >= 5:
                raise ValueError('iOS keyboard unavailable; select it and enable remote input')
            if not self.condition.wait_for(lambda: self.pending is None, timeout=2):
                raise ValueError('Receiver busy; stop and reconnect')
            item = {'id':uuid.uuid4().hex,'path':path,'data':data,'expires':time.time()+3}
            self.pending = item
            self.condition.notify_all()
            try:
                if not self.condition.wait_for(lambda:'reply' in item, timeout=4):
                    raise ValueError('Acknowledgement lost; review target text before restarting. No automatic retry.')
                return item['reply']
            finally:
                self.pending = None
                self.condition.notify_all()

class Handler(http.server.BaseHTTPRequestHandler):
    def setup(self):
        super().setup(); self.connection.settimeout(6)
    def log_message(self,*args): pass  # Never log tokens or text.
    def do_POST(self):
        self.connection.settimeout(6)
        try:
            if not hmac.compare_digest(self.headers.get('Authorization',''), 'Bearer '+self.server.token):
                return self.reply(401,{'error':'Invalid token'})
            n=int(self.headers.get('Content-Length','0'))
            if not 1 <= n <= 8192: raise ValueError('Invalid request size')
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):raise ValueError('Invalid request')
            if self.server.keyboard_side:
                if self.path == '/health':return self.reply(200,{'ready':True})
                if self.path != '/poll':raise ValueError('Unknown operation')
                device=data.get('device','')
                if not isinstance(device,str) or not 16<=len(device)<=128:raise ValueError('Invalid keyboard identity')
                result=self.server.broker.poll(device,data.get('ack'))
            else:
                if self.path not in ('/connect','/heartbeat','/arm','/disarm','/begin','/key','/corrected_key','/stop','/disconnect','/batch_submit','/batch_status','/batch_control'):raise ValueError('Unknown operation')
                result=self.server.broker.request(self.path,data)
                if self.path in ('/connect','/heartbeat') and 'error' not in result:result['port']=self.server.server_port
            self.reply(400 if 'error' in result else 200,result)
        except (ValueError,KeyError,TypeError,TimeoutError):self.reply(400,{'error':'Receiver request failed; reconnect and review the target text'})
        except (BrokenPipeError,ConnectionResetError):pass
    def reply(self,status,data):
        body=json.dumps(data).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.send_header('Connection','close');self.end_headers();self.wfile.write(body)

class RelayServer(http.server.ThreadingHTTPServer):
    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(6)
        try:
            if getattr(self, 'tls', None): connection = self.tls.wrap_socket(connection, server_side=True)
            return connection, address
        except Exception:
            connection.close()
            raise

def server(address, broker, token, keyboard=False):
    value=RelayServer(address,Handler)
    value.daemon_threads=True;value.broker=broker;value.token=token;value.keyboard_side=keyboard
    return value

def main():
    p=argparse.ArgumentParser();p.add_argument('--cert',required=True);p.add_argument('--key',required=True);p.add_argument('--token-file',required=True);p.add_argument('--keyboard-token-file',required=True);p.add_argument('--keyboard-bind',default='0.0.0.0');p.add_argument('--keyboard-port',type=int,default=8766);p.add_argument('--sender-port',type=int,default=8765);a=p.parse_args()
    with open(a.token_file) as f:token=f.read().strip()
    if len(token)<32:raise SystemExit('Token must have at least 32 characters')
    with open(a.keyboard_token_file) as f:keyboard_token=f.read().strip()
    if len(keyboard_token)<32 or hmac.compare_digest(token,keyboard_token):raise SystemExit('Use distinct sender and keyboard tokens, each 32+ characters')
    broker=Broker();local=server(('127.0.0.1',a.sender_port),broker,token);remote=server((a.keyboard_bind,a.keyboard_port),broker,keyboard_token,True)
    tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.minimum_version=ssl.TLSVersion.TLSv1_2;tls.load_cert_chain(a.cert,a.key);remote.tls=tls
    threading.Thread(target=local.serve_forever,daemon=True).start()
    try:remote.serve_forever()
    finally:local.shutdown();remote.server_close();local.server_close()
if __name__=='__main__':main()
