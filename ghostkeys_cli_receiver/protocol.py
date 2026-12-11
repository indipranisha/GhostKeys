import hmac, math, json, secrets, socket, threading, time, string, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import __version__ as APP_VERSION
from .batch_playback import BatchPlayer, FEATURE as BATCH_FEATURE
from .common import normalize, TransferStats, LEASE_SECONDS
from .diagnostics import diagnostic

class Gate:
    def __init__(self,backend):
        self.backend=backend;self.lock=threading.RLock()
        self.owner=None;self.peer={};self.last_seen=0;self.bytes=0;self.maintenance=False;self.online=True
        self.auto_disarm_seconds=0;self.last_input=time.monotonic()
        self.state_revision=0;self.armed=False;self.transfer=TransferStats();self.token=None;self.batch_player=BatchPlayer(self);self.end_session()
    def disarm(self):
        with self.lock:
            if self.armed:self.state_revision+=1
            self.armed=False;self.end_session()
    stop=disarm  # Compatibility for callers; protocol /stop only ends the session.
    def end_session(self):
        with self.lock:
            self.batch_player.cancel()
            self.session=None;self.pid=None;self.batch_cursor=0;self.batch_busy=False
    def expire(self):
        with self.lock:
            if self.owner and time.monotonic()-self.last_seen > LEASE_SECONDS:
                self.disconnect()
            if self.armed and not self.session and self.auto_disarm_seconds and time.monotonic()-self.last_input>=self.auto_disarm_seconds:
                self.disarm()
    def disconnect(self):
        with self.lock:
            self.end_session();self.owner=None;self.peer={}
    def rotate_token(self,persist):
        with self.lock:
            token=secrets.token_urlsafe(32)
            persist(token)  # A failed write must leave the previous token/session usable.
            self.token=token;self.disconnect()
            return token
    def touch(self,owner):
        self.expire()
        if not self.online:raise ValueError('Receiver has quit')
        if not owner or owner != self.owner: raise ValueError('Sender disconnected; reconnect to continue')
        self.last_seen=time.monotonic()
    def connect(self,owner,peer):
        with self.lock:
            if not self.online:raise ValueError('Receiver has quit')
            if self.maintenance: raise ValueError('Receiver is updating; reconnect after restart')
            self.expire()
            if not isinstance(owner,str) or not 16 <= len(owner) <= 128: raise ValueError('Invalid sender identity')
            if self.owner and owner != self.owner: raise ValueError('Another sender is connected')
            if not isinstance(peer,dict): raise ValueError('Invalid peer metadata')
            if owner!=self.owner:self.transfer=TransferStats()
            self.peer={key:str(peer.get(key,''))[:160] for key in ('ip','ssh_port','local_port','receiver_host')}
            for key in ('sender_os','sender_version','sender_device'):
                value=peer.get(key,'')
                self.peer[key]=re.sub(r'[^\w .()/-]','',value)[:80] if isinstance(value,str) else ''
            self.owner=owner;self.last_seen=time.monotonic()
    def arm(self):
        with self.lock:
            if self.online and not self.maintenance and not self.armed:self.armed=True;self.state_revision+=1;self.last_input=time.monotonic()
    def shutdown(self):
        with self.lock:
            self.online=False;self.disarm();self.owner=None;self.peer={}
    def begin(self):
        with self.lock:
            if not self.armed: raise ValueError('Receiver is Disarmed. Click Arm receiver to accept input.')
            if self.session: raise ValueError('A typing session is already active. Stop or disconnect the sender before starting again.')
            self.backend.check();self.pid=self.backend.focus();self.batch_player.begin();self.session=secrets.token_hex(16)
            return self.session
    def _verify_focus(self):
        self.backend.check()
        if not self.pid or self.backend.focus()!=self.pid:
            self.end_session()
            raise ValueError('Typing stopped: destination focus changed. Confirm the target and start a new send.')
    def key(self,session,char,*,record=True):
        with self.lock:
            if not self.armed or not self.session or session != self.session: raise ValueError('Session ended; start a new send')
            if not isinstance(char,str) or len(char)!=1 or normalize(char)!=char: raise ValueError('Expected one supported character')
            self._verify_focus();self.backend.emit(char);self.bytes+=len(char.encode())
            self.last_input=time.monotonic()
            if record:self.transfer.add(char)

    def batch(self, owner, session, index, text, wpm, authorization=None):
        """One bounded, ordered operation; never replay a partially applied batch."""
        if (type(index) is not int or not isinstance(text,str) or not 1 <= len(text) <= 16
                or normalize(text)!=text or isinstance(wpm,bool) or not isinstance(wpm,(int,float))
                or not math.isfinite(wpm) or not 240 <= wpm <= 800
                or (len(text)-1)*60/(5*wpm) > .25):
            raise ValueError('Invalid paced batch')
        with self.lock:
            if authorization is not None and not hmac.compare_digest(authorization,'Bearer '+self.token):raise ValueError('Invalid token')
            self.touch(owner)
            if not self.session or session!=self.session or index!=self.batch_cursor or self.batch_busy:
                raise ValueError('Invalid batch cursor or session; do not replay')
            self.batch_busy=True
        applied=0;error=None;started=time.perf_counter();deadline=started
        try:
            for char in text:
                delay=deadline-time.perf_counter()
                if delay>0:time.sleep(delay)
                with self.lock:
                    self.touch(owner)
                    if time.perf_counter()-started>.75:raise ValueError('Batch deadline exceeded')
                    self.key(session,char)
                    # Pace from completed emission so a slow focus/backend call
                    # cannot compress the following key interval.
                    emitted=time.perf_counter()
                    applied+=1;self.batch_cursor+=1
                deadline=emitted+60/(5*wpm)
        except Exception as failure:
            error=diagnostic(failure)
        finally:
            with self.lock:
                # A new session must never inherit a previous operation's cursor.
                if self.session==session:self.batch_busy=False
                result={'index':index,'applied':applied,'next_index':index+applied,
                        'complete':applied==len(text),'transfer':self.transfer.snapshot()}
                if error:result['error']=error
        return result

    def corrected_key(self,session,char,wrong):
        with self.lock:
            if not isinstance(char,str) or char not in string.ascii_letters or len(char)!=1 or not isinstance(wrong,str) or len(wrong)!=1 or wrong not in string.ascii_letters or wrong==char:
                raise ValueError('Correction requires two different ASCII letters')
            # One acknowledged operation: pause/stop can only interrupt between complete corrections.
            self.key(session,wrong,record=False)
            time.sleep(.08)
            self._verify_focus();self.backend.emit('\b');self.bytes+=1
            time.sleep(.06)
            self.key(session,char,record=False);self.transfer.add(char)

def handler(gate,token):
    gate.token=token
    class Handler(BaseHTTPRequestHandler):
        protocol_version="HTTP/1.1"
        def setup(self):
            super().setup()
            self.connection.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        def log_message(self,*args): pass
        def do_POST(self):
            self.connection.settimeout(3)
            status,reply=200,{}
            try:
                if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length',[]))!=1:
                    raise ValueError('Invalid request framing')
                size=int(self.headers.get('Content-Length','0'))
                if not 0 < size <= 4096: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('Expected object')
                with gate.lock:
                    if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+gate.token): raise ValueError('Invalid token')
                if self.path=='/batch':
                    reply=gate.batch(data.get('client_id'),data.get('session'),data.get('index'),data.get('text'),data.get('wpm'),self.headers.get('Authorization',''))
                else:
                    with gate.lock:
                        if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+gate.token):raise ValueError('Invalid token')
                        if self.path in ('/key','/corrected_key') and gate.batch_busy:raise ValueError('Batch already active')
                        if self.path=='/connect': gate.connect(data.get('client_id'),data.get('peer',{}))
                        else:
                            gate.touch(data.get('client_id'))
                            if self.path=='/batch_submit':
                                reply=gate.batch_player.submit(data.get('session'),data.get('index'),data.get('text'),data.get('options'),data.get('final'))
                            elif self.path=='/batch_status':
                                reply=gate.batch_player.snapshot(data.get('session'),data.get('id'))
                            elif self.path=='/batch_control':
                                reply=gate.batch_player.control(data.get('session'),data.get('paused'))
                            elif self.path=='/heartbeat': pass
                            elif self.path=='/arm':
                                gate.arm();reply={'armed':gate.armed,'state_revision':gate.state_revision}
                            elif self.path=='/disarm':
                                gate.disarm();reply={'armed':gate.armed,'state_revision':gate.state_revision}
                            elif self.path=='/begin': reply={'session':gate.begin()}
                            elif self.path=='/corrected_key': gate.corrected_key(data.get('session'),data.get('char'),data.get('wrong'))
                            elif self.path=='/key': gate.key(data.get('session'),data.get('char'))
                            elif self.path=='/stop':
                                if data.get('session') != gate.session: raise ValueError('Invalid session')
                                gate.end_session()
                            elif self.path=='/disconnect': gate.disconnect()
                            else: raise ValueError('Unknown operation')
                        if self.path in ('/connect','/heartbeat'):
                            reply={**self.server.info,'port':self.server.server_port,'bytes':gate.bytes,'armed':gate.armed,'online':gate.online,'state_revision':gate.state_revision,'version':APP_VERSION,'features':['persistent_arming_v2','corrected_key','remote_arm','transfer_stats_v1','paced_batch_v1',BATCH_FEATURE,'batch_128_v1']}
                            reply['ip']=gate.peer.get('receiver_host') or self.server.info.get('ip','—')
                        reply['transfer']=gate.transfer.snapshot()
            except Exception as error:
                self.close_connection=True
                status,reply=400,{'error':diagnostic(error),'code':diagnostic(error).split(' ·')[0]}
            body=json.dumps(reply).encode()
            self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)))
            if self.close_connection:self.send_header('Connection','close')
            self.end_headers()
            try: self.wfile.write(body)
            except OSError: pass
    return Handler
