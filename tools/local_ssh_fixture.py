"""Local-only, unprivileged SSH/receiver QA fixture. No OS users, SSH service or keyboard access."""
import argparse,hmac,json,select,signal,socket,subprocess,sys,threading
from pathlib import Path
import paramiko
from qa_events import capture
from http.server import ThreadingHTTPServer

p=argparse.ArgumentParser();p.add_argument('--receiver-source',required=True);p.add_argument('--state-dir',required=True)
args=p.parse_args();state=Path(args.state_dir);state.mkdir(mode=0o700,parents=True,exist_ok=True)
sys.path.insert(0,str(Path(args.receiver_source).resolve()))
from receiver import Gate,handler
for name,password in [('host',''),('client','fixture-passphrase')]:
    if not (state/name).exists():
        subprocess.run(['ssh-keygen','-q','-t','ed25519','-N',password,'-f',str(state/name)],check=True)
host=paramiko.Ed25519Key.from_private_key_file(str(state/'host'))
client=paramiko.Ed25519Key.from_private_key_file(str(state/'client'),password='fixture-passphrase')
stop=threading.Event();transports=[]
class Backend:
    def check(self):pass
    def focus(self):return 1
    def emit(self,char):capture(char,gate.session)
gate=Gate(Backend())
http=ThreadingHTTPServer(('127.0.0.1',18766),handler(gate,'fixture-'+'a'*40));http.info={'ip':'127.0.0.1'}
threading.Thread(target=http.serve_forever,daemon=True).start()
class Auth(paramiko.ServerInterface):
    def get_allowed_auths(self,username):return 'publickey,password'
    def check_auth_password(self,username,password):
        return paramiko.AUTH_SUCCESSFUL if username=='gk-fixture' and hmac.compare_digest(password,'ephemeral-fixture-password') else paramiko.AUTH_FAILED
    def check_auth_publickey(self,username,key):
        return paramiko.AUTH_SUCCESSFUL if username=='gk-fixture' and key==client else paramiko.AUTH_FAILED
    def check_channel_direct_tcpip_request(self,chanid,origin,destination):
        return paramiko.OPEN_SUCCEEDED if destination==('127.0.0.1',8765) else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
def bridge(channel):
    target=socket.create_connection(('127.0.0.1',18766),timeout=5)
    try:
        while not stop.is_set():
            ready,_,_=select.select([channel,target],[],[],1)
            for source in ready:
                data=source.recv(65536)
                if not data:return
                (target if source is channel else channel).sendall(data)
    except (OSError,EOFError):pass
    finally:channel.close();target.close()
def connection(sock):
    transport=paramiko.Transport(sock);transports.append(transport)
    try:
        transport.add_server_key(host);transport.start_server(server=Auth())
        while transport.is_active() and not stop.is_set():
            channel=transport.accept(1)
            if channel:threading.Thread(target=bridge,args=(channel,),daemon=True).start()
    except (paramiko.SSHException,OSError,EOFError):pass
    finally:transport.close()
listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',2222));listener.listen();listener.settimeout(1)
def shutdown(*_):stop.set()
signal.signal(signal.SIGTERM,shutdown);signal.signal(signal.SIGINT,shutdown)
print(json.dumps({'ready':True,'ssh':'127.0.0.1:2222','recording_receiver':'127.0.0.1:18766','os_input':False}),flush=True)
try:
    while not stop.is_set():
        try:sock,_=listener.accept()
        except socket.timeout:continue
        threading.Thread(target=connection,args=(sock,),daemon=True).start()
finally:
    for transport in transports:transport.close()
    listener.close();http.shutdown();http.server_close()
