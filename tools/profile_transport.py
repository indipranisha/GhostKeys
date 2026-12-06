import argparse,sys,threading,time,socket,select,tempfile,importlib.util,json,statistics,hashlib,base64
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
import paramiko
import os
SENDER=Path(os.environ['GHOSTKEYS_SENDER_SOURCE']);RECEIVER=Path(os.environ['GHOSTKEYS_RECEIVER_SOURCE'])
sys.path.insert(0,str(SENDER))
import connection
from linux_sender import transmit,Playback
sys.path.append(str(RECEIVER))
spec=importlib.util.spec_from_file_location('mac_receiver_profile',RECEIVER/'receiver.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
p=argparse.ArgumentParser();p.add_argument('--channel-ms',type=float,default=0);p.add_argument('--request-ms',type=float,default=0);p.add_argument('--emit-ms',type=float,default=0);p.add_argument('--words',type=int,default=100);p.add_argument('--output',required=True);p.add_argument('--batch-size',type=int,default=16);p.add_argument('--wpm',type=float,default=800);p.add_argument('--frequency',type=int,default=0);p.add_argument('--pause-min-ms',type=int,default=0);p.add_argument('--pause-max-ms',type=int,default=0);p.add_argument('--mistakes',action='store_true');p.add_argument('--mistake-rate',type=int,default=2);p.add_argument('--random-pauses',action='store_true');a=p.parse_args()
text=' '.join(['word']*65+['key']*35) if a.words==100 else ' '.join(['word']*a.words)
class Backend:
 def __init__(self):self.output='';self.times=[];self.emissions=[]
 def check(self):pass
 def focus(self):return 1
 def emit(self,char):
  start=time.perf_counter()
  if a.emit_ms:time.sleep(a.emit_ms/1000)
  self.output=self.output[:-1] if char=='\b' else self.output+char;self.times.append(time.perf_counter());self.emissions.append(time.perf_counter()-start)
backend=Backend();gate=module.Gate(backend);base_handler=module.handler(gate,'profile-token');request_times=[]
class Handler(base_handler):
 def do_POST(self):
  start=time.perf_counter()
  if a.request_ms:time.sleep(a.request_ms/1000)
  try:super().do_POST()
  finally:request_times.append(time.perf_counter()-start)
http=ThreadingHTTPServer(('127.0.0.1',0),Handler);http.info={'ip':'127.0.0.1'};threading.Thread(target=http.serve_forever,daemon=True).start()
listener=socket.socket();listener.bind(('127.0.0.1',0));listener.listen();listener.settimeout(.1);stopped=threading.Event();transports=[];channels=[];key=paramiko.RSAKey.generate(2048)
class Server(paramiko.ServerInterface):
 def __init__(self):self.destinations={}
 def check_auth_password(self,u,p):return paramiko.AUTH_SUCCESSFUL if(u,p)==('profile','profile-password')else paramiko.AUTH_FAILED
 def get_allowed_auths(self,u):return 'password'
 def check_channel_direct_tcpip_request(self,id,origin,dest):
  if a.channel_ms:time.sleep(a.channel_ms/1000)
  self.destinations[id]=dest;return paramiko.OPEN_SUCCEEDED

def forward(ch,dest):
 try:
  with socket.create_connection(dest) as remote:
   while not stopped.is_set():
    ready,_,_=select.select([ch,remote],[],[],.1)
    for s in ready:
     data=s.recv(65536)
     if not data:return
     (remote if s is ch else ch).sendall(data)
 except (OSError,EOFError,paramiko.SSHException):pass
 finally:ch.close()
def serve():
 while not stopped.is_set():
  try:sock,_=listener.accept()
  except socket.timeout:continue
  except OSError:return
  t=paramiko.Transport(sock);transports.append(t);t.add_server_key(key);server=Server()
  try:
   t.start_server(server=server)
   while t.is_active() and not stopped.is_set():
    ch=t.accept(.1)
    if ch:channels.append(ch);threading.Thread(target=forward,args=(ch,server.destinations[ch.get_id()]),daemon=True).start()
  except (OSError,EOFError,paramiko.SSHException):pass
threading.Thread(target=serve,daemon=True).start()
with socket.socket() as s:s.bind(('127.0.0.1',0));local=s.getsockname()[1]
config={**connection.DEFAULTS,'host':'127.0.0.1','ssh_port':listener.getsockname()[1],'username':'profile','receiver_port':http.server_port,'local_port':local,'countdown':0,'typing_mode':'batch','batch_size':a.batch_size,'wpm':a.wpm,'frequency':a.frequency,'pause_min':a.pause_min_ms,'pause_max':a.pause_max_ms,'mistakes':a.mistakes,'mistake_rate':a.mistake_rate,'random_pauses':a.random_pauses}
tunnel=connection.Tunnel();client=None;opening=[];roundtrips=[]
try:
 with tempfile.TemporaryDirectory() as d,patch.object(connection,'CONFIG_DIR',Path(d)):
  expected='SHA256:'+base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip('=')
  setup=time.perf_counter();tunnel.connect(config,'profile-password',lambda h,f:f==expected);setup=time.perf_counter()-setup
  transport=tunnel.client.get_transport();original=transport.open_channel
  def measured(*args,**kwargs):
   start=time.perf_counter()
   try:return original(*args,**kwargs)
   finally:opening.append(time.perf_counter()-start)
  transport.open_channel=measured
  client=connection.ReceiverClient(local,'profile-token','profile-sender-0001',tunnel=tunnel)
  raw=client.request
  def request(path,data=None):
   start=time.perf_counter()
   try:return raw(path,data)
   finally:roundtrips.append({'path':path,'seconds':time.perf_counter()-start})
  client.request=request;client.request('connect');client.request('arm')
  begin=time.perf_counter();transmit(client,text,config,Playback(),lambda m:None);elapsed=time.perf_counter()-begin
  assert backend.output==text,(len(backend.output),len(text))
  span=backend.times[-1]-backend.times[0]
  result={'kind':'isolated loopback SSH + actual Gate/HTTP handler + recording backend; injected delays are simulated, not Cloudflare','characters':len(text),'words':len(text.split()),'text_sha256':hashlib.sha256(text.encode()).hexdigest(),'wpm':a.wpm,'batch_size':a.batch_size,'frequency':a.frequency,'pause_min_ms':a.pause_min_ms,'pause_max_ms':a.pause_max_ms,'random_pauses':a.random_pauses,'mistakes':a.mistakes,'mistake_rate':a.mistake_rate,'channel_delay_ms':a.channel_ms,'request_delay_ms':a.request_ms,'fake_emission_delay_ms':a.emit_ms,'ssh_setup_seconds':setup,'transmit_seconds':elapsed,'receiver_emission_span_seconds':span,'exact_text':True,'http_requests':len(roundtrips),'ssh_channels_opened':len(channels),'channel_setup_mean_ms':statistics.mean(opening)*1000,'http_request_mean_ms':statistics.mean(x['seconds'] for x in roundtrips)*1000,'receiver_handler_mean_ms':statistics.mean(request_times)*1000,'backend_emit_mean_ms':statistics.mean(backend.emissions)*1000,'requests_by_path':{path:sum(x['path']==path for x in roundtrips) for path in set(x['path'] for x in roundtrips)}}
  Path(a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
finally:
 if client:
  try:client.request('disconnect')
  except Exception:pass
  closer=getattr(client,'close',None)
  if closer:closer()
 tunnel.close();stopped.set();listener.close()
 for t in transports:t.close()
 http.shutdown();http.server_close()
