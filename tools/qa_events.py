"""Isolated fixture event recorder; never imported into an application build."""
import json,os,time
from pathlib import Path

def capture(char,session):
    root=Path(os.environ.get('GK_QA_OUTPUT_DIR','/tmp'));root.mkdir(parents=True,exist_ok=True)
    with (root/'ghostkeys-keys.jsonl').open('a') as file:file.write(json.dumps(char)+'\n')
    with (root/'ghostkeys-sessions.jsonl').open('a') as file:
        file.write(json.dumps({'session':session,'char':char,'time_ns':time.monotonic_ns()})+'\n')

def verify(root):
    from collections import defaultdict
    groups=defaultdict(str)
    for line in (Path(root)/'ghostkeys-sessions.jsonl').read_text().splitlines():
        event=json.loads(line);groups[event['session']]+=event['char']
    assert sorted(groups.values())==sorted(['x\ba  b\n😀','ab  cd\n😀'+' abcdefghijklmnopqrstuvwxyz'*3]),groups
    print('Both exact key sessions verified, including correction, spaces, Return, emoji and UI pause/resume.')

if __name__=='__main__':
    import sys
    verify(sys.argv[1] if len(sys.argv)>1 else '/tmp')
