"""WSGI collector: TLS reverse proxy required. Keep stream secrets OUTSIDE webroot.
Start only after configuring ten verified reporting streams and a privacy notice.
"""
import hashlib,json,os,re,threading,time
from urllib.parse import urlencode
from urllib.request import Request,urlopen
BRANCHES={f'{role}-{platform}' for role in ('sender','receiver') for platform in ('android','ios','macos','linux','windows')}
ERROR_CODES={'GK-UPDATE-1008', 'GK-INTERNAL-1099', 'GK-NET-1003', 'GK-BATCH-1007', 'GK-SESSION-1013', 'GK-SESSION-1012', 'GK-NET-1001', 'GK-AUTH-1002', 'GK-PROFILE-1011', 'GK-INPUT-1010', 'GK-TOKEN-1005', 'GK-PORT-1004', 'GK-FOCUS-1006', 'GK-STORE-1009'}
EVENTS={'app_open','connected','disconnected','armed','disarmed','typing_complete','coded_failure'}

def validate(data):
    if not isinstance(data,dict) or set(data)-{'branch','id','event','code'}:raise ValueError('Unexpected payload')
    if data.get('branch') not in BRANCHES or data.get('event') not in EVENTS:raise ValueError('Unexpected event')
    if not isinstance(data.get('id'),str) or not re.fullmatch('[a-f0-9]{32}',data['id']):raise ValueError('Invalid identity')
    if data['event']=='coded_failure':
        if not isinstance(data.get('code'),str) or data['code'] not in ERROR_CODES:raise ValueError('Invalid code')
    elif 'code' in data:raise ValueError('Unexpected code')
    return data

def google_client_id(identity):
    """Stable random app ID in Google's positive numeric-pair format; no cookie join."""
    if not isinstance(identity,str) or not re.fullmatch('[a-f0-9]{32}',identity):raise ValueError('Invalid identity')
    digest=hashlib.sha256(identity.encode('ascii')).hexdigest()
    return str(int(digest[:8],16)+1)+'.'+str(int(digest[8:16],16)+1)

class Collector:
    def __init__(self,streams,send=None,clock=time.monotonic):
        self.streams=streams;self.send=send or self._google;self.clock=clock
        self.lock=threading.Lock();self.window=0;self.counts={};self.total=0;self.salt=os.urandom(32)
    def _quota(self,address,identity):
        with self.lock:
            window=int(self.clock()//60)
            if window!=self.window:self.window=window;self.counts={};self.total=0
            # Short-lived keyed digests, not IP addresses; never written to disk/logs.
            keys=[hashlib.sha256(self.salt+str(v).encode()).digest() for v in (address,identity)]
            if self.total>=1000 or any(self.counts.get(k,0)>=20 for k in keys):return False
            for k in keys:self.counts[k]=self.counts.get(k,0)+1
            self.total+=1;return True
    def __call__(self,environ,start_response):
        status='204 No Content'
        try:
            if environ.get('REQUEST_METHOD')!='POST':raise ValueError('POST required')
            length=int(environ.get('CONTENT_LENGTH','0'))
            if not 1<=length<=1024:raise ValueError('Payload too large')
            data=validate(json.loads(environ['wsgi.input'].read(length)))
            if not self._quota(environ.get('REMOTE_ADDR','unknown'),data['id']):status='429 Too Many Requests'
            elif data['branch'] in self.streams:
                cfg=self.streams[data['branch']]
                if not re.fullmatch('G-[A-Z0-9]+',cfg['measurement_id']):raise ValueError('Stream configuration invalid')
                self.send(cfg,data)
        except (ValueError,KeyError,TypeError,UnicodeError):status='400 Bad Request'
        except Exception:pass # A failed upstream event is dropped, never replayed.
        start_response(status,[('Content-Length','0'),('Cache-Control','no-store')]);return [b'']
    @staticmethod
    def _google(config,data):
        query=urlencode({'measurement_id':config['measurement_id'],'api_secret':config['api_secret']})
        params={'branch':data['branch']}
        if 'code' in data:params['error_code']=data['code']
        body={'client_id':google_client_id(data['id']),'consent':{'ad_user_data':'DENIED','ad_personalization':'DENIED'},'events':[{'name':data['event'],'params':params}]}
        request=Request('https://www.google-analytics.com/mp/collect?'+query,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'},method='POST')
        with urlopen(request,timeout=1) as response:response.read(32)

def create_application():
    # This environment variable is a FILE path, never a token or public URL.
    with open(os.environ['GHOSTKEYS_METRICS_PRIVATE_CONFIG']) as f:streams=json.load(f)
    if set(streams)-BRANCHES:raise ValueError('Unknown branch configuration')
    return Collector(streams)
