"""SSH forwarding, protected configuration and authenticated receiver requests."""
import base64
import hashlib
import json
import os
from pathlib import Path
import select
import socket
import socketserver
import threading
import time
import weakref
from network import machine_info, resolve_address
from http.client import HTTPConnection

CONFIG_DIR = Path(os.environ.get('APPDATA', Path.home() / '.config')) / 'ssh-hid-keyboard'
DEFAULTS = dict(host='', ssh_port=22, username='', key_file='', local_port=8765,
                receiver_port=8765, wpm=60, frequency=40, pause_min=1000,
                pause_max=2000, countdown=5000, random_pauses=False, mistakes=False, mistake_rate=2, typing_mode='char', batch_size=16)

def load_config():
    try:
        data = json.loads((CONFIG_DIR / 'sender.json').read_text())
        config={**DEFAULTS, **{k:v for k,v in data.items() if k in DEFAULTS}}
        if 'typing_mode' not in data:
            # Preserve the previous automatic fast-path choice when migrating saved settings.
            config['typing_mode']='batch' if not config['frequency'] and not config['mistakes'] and float(config['wpm'])>=240 else 'char'
        return config
    except (OSError, ValueError, TypeError):
        return DEFAULTS.copy()

def credential_id(config):
    return f"{config['username']}@{config['host']}:{config['ssh_port']}"

def secrets_for(config):
    import keyring
    account = credential_id(config)
    return (keyring.get_password('SSH HID Keyboard password', account) or '',
            keyring.get_password('SSH HID Keyboard token', account) or '')

def save_config(config, password, token, remember):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if remember:
        import keyring
        # Fail explicitly if no OS credential store is available; never fall back to plaintext.
        account = credential_id(config)
        keyring.set_password('SSH HID Keyboard password', account, password)
        keyring.set_password('SSH HID Keyboard token', account, token)
    else:
        import keyring
        for service in ('SSH HID Keyboard password', 'SSH HID Keyboard token'):
            try: keyring.delete_password(service, credential_id(config))
            except Exception: pass
    save_preferences(config)

def save_preferences(config):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    temp = CONFIG_DIR / 'sender.tmp'
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as file:
        json.dump({k: config.get(k,DEFAULTS[k]) for k in DEFAULTS}, file, indent=2)
    os.chmod(temp, 0o600)
    os.replace(temp, CONFIG_DIR / 'sender.json')

class Tunnel:
    def __init__(self):
        self.client = self.server = None
        self.closed = threading.Event()
        self.forward_error = None

    def connect(self, config, password, confirm):
        import paramiko
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        known = CONFIG_DIR / 'known_hosts'
        client = self.client = paramiko.SSHClient()
        client.load_system_host_keys()
        if known.exists(): client.load_host_keys(str(known))
        class Verify(paramiko.MissingHostKeyPolicy):
            def missing_host_key(self, ssh, hostname, key):
                fingerprint = 'SHA256:' + base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip('=')
                if not confirm(hostname, fingerprint):
                    raise ValueError('SSH host key was not accepted')
                ssh.get_host_keys().add(hostname, key.get_name(), key)
                ssh.save_host_keys(str(known))
        client.set_missing_host_key_policy(Verify())
        client.connect(config['host'], port=config['ssh_port'], username=config['username'],
                       password=password or None, passphrase=password or None, key_filename=config['key_file'] or None,
                       timeout=8, banner_timeout=8, auth_timeout=8)
        transport = client.get_transport()
        transport.set_keepalive(10)
        self.sender_ip=transport.sock.getsockname()[0]
        self.receiver_ip=transport.sock.getpeername()[0]
        def channel_error(error):
            return (f'SSH forwarding to Receiver Port: {config["receiver_port"]} failed: {error}. '
                    'Check that the receiver app is running on that port and that the SSH server allows TCP forwarding; then reconnect.')
        try:
            probe=transport.open_channel('direct-tcpip', ('127.0.0.1', config['receiver_port']), ('127.0.0.1', 0), timeout=5)
            if probe is None:raise paramiko.SSHException('No channel returned')
            probe.close()
        except (paramiko.SSHException, OSError, EOFError) as error:
            self.forward_error=channel_error(error)
            client.close()
            raise ConnectionError(self.forward_error) from error
        closed = self.closed
        tunnel = self
        class Forward(socketserver.BaseRequestHandler):
            def handle(self):
                channel = None
                try:
                    if closed.is_set() or tunnel.forward_error:return
                    self.request.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                    channel = transport.open_channel('direct-tcpip', ('127.0.0.1', config['receiver_port']), self.request.getpeername(), timeout=5)
                    if channel is None:raise paramiko.SSHException('No channel returned')
                    while not closed.is_set():
                        ready, _, _ = select.select([self.request, channel], [], [], .2)
                        for source in ready:
                            data = source.recv(65536)
                            if not data: return
                            (channel if source is self.request else self.request).sendall(data)
                except (paramiko.SSHException, ValueError) as error:
                    # Opening/using an SSH channel may fail during normal peer shutdown.
                    # Surface it through the authenticated client, never socketserver stderr.
                    if not closed.is_set():tunnel.forward_error=channel_error(error)
                except (OSError, EOFError): pass
                finally:
                    if channel:
                        try:channel.close()
                        except (paramiko.SSHException, OSError, EOFError):pass
        class Server(socketserver.ThreadingTCPServer):
            daemon_threads = True
            allow_reuse_address = True
        self.server = Server(('127.0.0.1', config['local_port']), Forward)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.closed.set()
        if self.client: self.client.close()
        if self.server:
            self.server.shutdown()
            self.server.server_close()

class ReceiverClient:
    """Separate persistent sockets for playback and control; never retry ambiguous writes."""
    def __init__(self, port, token, identity, tunnel=None):
        self.port,self.token,self.identity,self.tunnel=port,token,identity,tunnel
        self.local=threading.local();self.lock=threading.Lock();self.connections=weakref.WeakSet()
        self.features=set();self.active_session=None
    def close(self):
        with self.lock:
            for connection in self.connections:connection.close()
            self.connections.clear()
    def cancel_session(self):
        session=self.active_session
        if session and self.features.intersection({'paced_batch_v1','humanised_batch_v2'}):
            self.request('stop',{'session':session})
    def request(self,path,data=None):
        if self.tunnel and self.tunnel.forward_error:raise ConnectionError(self.tunnel.forward_error)
        connection=getattr(self.local,'connection',None)
        if connection is not None and time.monotonic()-getattr(self.local,'last_used',0)>2:
            connection.close()
            with self.lock:self.connections.discard(connection)
            connection=None  # Proactive idle expiry, before sending anything; never a retry.
        if connection is None:
            connection=HTTPConnection('127.0.0.1',self.port,timeout=3)
            self.local.connection=connection
            with self.lock:self.connections.add(connection)
        try:
            connection.request('POST','/'+path,json.dumps({**(data or {}),'client_id':self.identity}).encode(),
                               {'Authorization':'Bearer '+self.token,'Content-Type':'application/json'})
            response=connection.getresponse()
            body=response.read(65537)
            if len(body)>65536:raise ValueError('Receiver response too large')
            self.local.last_used=time.monotonic()
            reply=json.loads(body)
            if response.status!=200:raise ValueError(reply.get('error','Receiver rejected request'))
            if path in ('connect','heartbeat'):self.features=set(reply.get('features',[]))
            if path=='begin':self.active_session=reply['session']
            if path in ('stop','disconnect'):self.active_session=None
            return reply
        except Exception as error:
            connection.close();self.local.connection=None
            with self.lock:self.connections.discard(connection)
            if self.tunnel and self.tunnel.forward_error:raise ConnectionError(self.tunnel.forward_error) from error
            raise
