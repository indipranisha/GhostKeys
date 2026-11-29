#!/usr/bin/env python3
"""Receiver: loopback only, bearer token, local arming and focus lock."""
import argparse
import hmac
import json
import secrets
import socket
import uuid
import threading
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
            self.armed = False
            self.session = None
            self.pid = None

    def arm(self):
        with self.lock:
            self.stop()
            self.armed = True

    def begin(self):
        with self.lock:
            if not self.armed or self.session:
                raise ValueError('Receiver is disarmed or already has an active session')
            self.backend.check()
            self.pid = self.backend.focus()
            self.session = secrets.token_hex(16)
            return self.session

    def key(self, session, char):
        with self.lock:
            if not self.armed or not self.session or session != self.session:
                raise ValueError('Session stopped; arm locally again')
            if not isinstance(char, str) or len(char) != 1 or normalize(char) != char:
                raise ValueError('Expected one supported character')
            if self.backend.focus() != self.pid or self.backend.escape():
                self.stop()
                raise ValueError('Focus changed or Escape held; receiver disarmed')
            self.backend.check()
            self.backend.emit(char)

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
                if self.path == '/status':
                    reply = {'ip': socket.gethostbyname(socket.gethostname()), 'mac': ':'.join(f'{(uuid.getnode() >> shift) & 255:02x}' for shift in range(40,-1,-8)), 'port': self.server.server_address[1]}
                elif self.path == '/begin':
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
    from backend import Backend
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    backend = Backend()
    gate = Gate(backend)
    token = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler(gate, token))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    root = tk.Tk()
    version = (Path(__file__).with_name('VERSION')).read_text().strip()
    root.title(f'SSH HID Keyboard {version} — Receiver')
    tk.Label(root, text='Session token (copy to sender):').pack(padx=15, pady=8)
    entry = tk.Entry(root, width=62)
    entry.insert(0, token)
    entry.configure(state='readonly')
    entry.pack(padx=15)
    tk.Label(root, text=f'Host: {socket.gethostname()} | Port: {args.port} | SSH tunnel required').pack(pady=5)
    tk.Button(root, text='Minimize', command=root.iconify).pack()
    status = tk.StringVar()
    tk.Label(root, textvariable=status).pack(padx=15, pady=10)
    tk.Button(root, text='Arm receiver', command=gate.arm).pack(pady=5)
    tk.Button(root, text='STOP / Disarm', command=gate.stop, fg='red').pack(pady=10)
    tk.Label(root, text='After arming, focus the destination app before the sender countdown ends.\nChanging focus stops typing. Hold Escape here to stop.').pack(padx=15, pady=8)
    def poll():
        with gate.lock:
            if backend.escape():
                gate.stop()
            status.set('Armed' if gate.armed else 'Disarmed')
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
