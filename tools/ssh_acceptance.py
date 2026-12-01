"""Real Paramiko/OpenSSH acceptance on disposable CI; never emits OS input."""
import base64,json,subprocess,sys,tempfile,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import connection,paramiko

expected=subprocess.check_output(['ssh-keygen','-lf','/tmp/gk-ssh/host.pub','-E','sha256'],text=True).split()[1]
with tempfile.TemporaryDirectory(prefix='ghostkeys-ssh-acceptance-') as directory:
    connection.CONFIG_DIR=Path(directory)
    prompts=[]
    config={**connection.DEFAULTS,'host':'127.0.0.1','ssh_port':2222,'username':'gk-fixture','local_port':0}
    token='fixture-'+'a'*40
    def approve(host,fingerprint):
        prompts.append(fingerprint)
        return fingerprint==expected
    for key,password in [('', 'ephemeral-fixture-password'),('/tmp/gk-ssh/client','fixture-passphrase')]:
        tunnel=connection.Tunnel()
        try:
            tunnel.connect({**config,'key_file':key},password,approve)
            assert tunnel.sender_ip=='127.0.0.1' and tunnel.receiver_ip=='127.0.0.1'
            client=connection.ReceiverClient(tunnel.server.server_address[1],token,uuid.uuid4().hex,tunnel)
            assert client.request('connect',{'peer':{'ip':'127.0.0.1'}})['online']
            assert client.request('heartbeat')['online']
            client.request('disconnect')
        finally:tunnel.close()
    assert prompts==[expected],'Known-host reconnect must not ask for approval again'
    known=connection.CONFIG_DIR/'known_hosts'
    parts=known.read_text().strip().split();blob=bytearray(base64.b64decode(parts[2]));blob[-1]^=1
    known.write_text(parts[0]+' '+parts[1]+' '+base64.b64encode(blob).decode()+'\n')
    changed=connection.Tunnel()
    try:
        changed.connect(config,'ephemeral-fixture-password',lambda *args:False)
        raise AssertionError('Changed host key was accepted')
    except paramiko.BadHostKeyException:pass
    finally:changed.close()
    events=Path('/tmp/ghostkeys-keys.jsonl');assert not events.exists() or not events.read_text().strip()
print('PASS: modern OpenSSH password/encrypted-key authentication, fingerprint approval, trusted reconnect, changed-host rejection and receiver forwarding; no input emitted.')
