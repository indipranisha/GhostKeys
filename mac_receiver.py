#!/usr/bin/env python3
"""Mac receiver: loopback only, bearer token, local arming and focus lock."""
import argparse
import hmac
import json
import secrets
import threading
import time
import tkinter as tk
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from common import normalize

class Gate:
    def __init__(self, backend):
        self.backend = backend
        self.lock = threading.RLock()
        self.stop()

    def stop(self):
        with self.lock:
            self.deadline = 0
            self.session = None
            self.pid = None

    def arm(self):
        with self.lock:
            self.stop()
            self.deadline = time.monotonic() + 600

    def begin(self):
        with self.lock:
            if time.monotonic() >= self.deadline or self.session:
                raise ValueError('Receiver is disarmed or already has an active session')
            self.backend.check()
            self.pid = self.backend.focus()
            self.session = secrets.token_hex(16)
            return self.session

    def key(self, session, char):
        with self.lock:
            if time.monotonic() >= self.deadline or not self.session or session != self.session:
                raise ValueError('Session expired or stopped; arm locally again')
            if not isinstance(char, str) or len(char) != 1 or normalize(char) != char:
                raise ValueError('Expected one supported character')
            if self.backend.focus() != self.pid or self.backend.escape():
                self.stop()
                raise ValueError('Focus changed or Escape held; receiver disarmed')
            self.backend.check()
            self.backend.emit(char)

class Mac:
    def __init__(self):
        import Quartz
        from AppKit import NSWorkspace
        self.q = Quartz
        self.workspace = NSWorkspace.sharedWorkspace()

    def check(self):
        if not self.q.AXIsProcessTrusted():
            raise ValueError('Grant Accessibility permission to this Python/terminal process and restart')

    def focus(self):
        return self.workspace.frontmostApplication().processIdentifier()

    def escape(self):
        return self.q.CGEventSourceKeyState(self.q.kCGEventSourceStateCombinedSessionState, 53)

    def emit(self, char):
        q = self.q
        code = {' ': 49, '\n': 36}.get(char, 0)
        for down in (True, False):
            event = q.CGEventCreateKeyboardEvent(None, code, down)
            if event is None:
                raise ValueError('Could not create keyboard event')
            q.CGEventSetFlags(event, 0)
            if char not in (' ', '\n'):
                # Quartz length is UTF-16 code units, including surrogate pairs.
                q.CGEventKeyboardSetUnicodeString(event, len(char.encode('utf-16-le')) // 2, char)
            q.CGEventPost(q.kCGHIDEventTap, event)


def handler(gate, token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Never log pasted text or tokens.

        def do_POST(self):
            self.connection.settimeout(2)
            status, reply = 200, {}
            try:
                if not hmac.compare_digest(self.headers.get('Authorization', ''), 'Bearer ' + token):
                    raise ValueError('Invalid token')
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 4096:
                    raise ValueError('Invalid request size')
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError('Expected object')
                if self.path == '/begin':
                    reply = {'session': gate.begin()}
                elif self.path == '/key':
                    gate.key(data.get('session'), data.get('char'))
                elif self.path == '/stop':
                    gate.stop()
                else:
                    raise ValueError('Unknown operation')
            except Exception as e:
                status, reply = 400, {'error': str(e)}
            body = json.dumps(reply).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    backend = Mac()
    gate = Gate(backend)
    token = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler(gate, token))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    root = tk.Tk()
    version = (Path(__file__).with_name('VERSION')).read_text().strip()
    root.title(f'SSH HID Keyboard {version} — Mac receiver')
    tk.Label(root, text='Session token (copy to Linux):').pack(padx=15, pady=8)
    entry = tk.Entry(root, width=62)
    entry.insert(0, token)
    entry.configure(state='readonly')
    entry.pack(padx=15)
    status = tk.StringVar()
    tk.Label(root, textvariable=status).pack(padx=15, pady=10)
    tk.Button(root, text='Arm for 10 minutes', command=gate.arm).pack(pady=5)
    tk.Button(root, text='STOP / Disarm', command=gate.stop, fg='red').pack(pady=10)
    tk.Label(root, text='After arming, focus the destination app before Linux countdown ends.\nChanging apps stops typing. Hold Escape on the Mac to stop.').pack(padx=15, pady=8)
    def poll():
        with gate.lock:
            if backend.escape() or time.monotonic() >= gate.deadline:
                gate.stop()
            status.set(f'Armed: {max(0, int(gate.deadline - time.monotonic()))}s remaining' if gate.deadline else 'Disarmed')
        root.after(50, poll)
    def close():
        gate.stop()
        server.shutdown()
        root.destroy()
    root.bind('<Escape>', lambda e: gate.stop())
    root.protocol('WM_DELETE_WINDOW', close)
    poll()
    root.mainloop()

if __name__ == '__main__':
    main()
