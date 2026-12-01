"""Test-only receiver: real protocol, isolated event capture, no OS input."""
import sys
from pathlib import Path
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path('receiver-source').resolve()))
from receiver import Gate,handler
class Backend:
    def check(self):pass
    def focus(self):return 1
    def emit(self,char):
        with open('/tmp/ghostkeys-keys.jsonl','a') as file:file.write(__import__('json').dumps(char)+'\n')
gate=Gate(Backend())
server=ThreadingHTTPServer(('127.0.0.1',8765),handler(gate,'fixture-'+'a'*40))
server.info={'ip':'127.0.0.1'}
server.serve_forever()
