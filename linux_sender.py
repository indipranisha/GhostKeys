#!/usr/bin/env python3
"""Linux GUI. Connect to the localhost end of an SSH tunnel."""
import json
import threading
import queue
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
from urllib.request import Request, build_opener, ProxyHandler
from common import settings, normalize, delay

class Sender:
    def __init__(self, root):
        self.root = root
        version = (Path(__file__).with_name('VERSION')).read_text().strip()
        root.title(f'SSH HID Keyboard {version} — Sender')
        self.stop = threading.Event()
        self.events = queue.Queue()
        self.running = False
        frame = ttk.Frame(root, padding=12)
        frame.pack(fill='both', expand=True)
        self.values = {}
        for row, (label, value) in enumerate([('Local tunnel port', '8765'), ('Session token', ''), ('Words per minute', '60'), ('Pause every N characters (0 = off)', '40'), ('Minimum pause seconds', '1'), ('Maximum pause seconds', '2'), ('Start countdown seconds', '5')]):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky='w')
            var = tk.StringVar(value=value)
            self.values[label] = var
            ttk.Entry(frame, textvariable=var, show='*' if label == 'Session token' else '').grid(row=row, column=1, sticky='ew')
        self.text = tk.Text(frame, width=75, height=18, wrap='none', undo=True)
        self.text.grid(row=7, column=0, columnspan=2, sticky='nsew', pady=10)
        self.start_button = ttk.Button(frame, text='Start', command=self.start)
        self.start_button.grid(row=8, column=0)
        ttk.Button(frame, text='STOP (Esc)', command=self.stop.set).grid(row=8, column=1)
        self.status = tk.StringVar(value='Arm the receiver, then start. Text goes to its focused application.')
        ttk.Label(frame, textvariable=self.status, wraplength=650).grid(row=9, column=0, columnspan=2)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(7, weight=1)
        root.bind('<Escape>', lambda e: self.stop.set())
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.after(100, self.poll)

    def close(self):
        self.stop.set()
        self.root.destroy()

    def poll(self):
        try:
            while True:
                kind, text = self.events.get_nowait()
                self.status.set(text)
                if kind == 'done':
                    self.running = False
                    self.start_button.state(['!disabled'])
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def start(self):
        if self.running:
            return
        try:
            v = [var.get() for var in self.values.values()]
            port = int(v[0])
            if not 1 <= port <= 65535 or not v[1]:
                raise ValueError('Enter a port and the receiver session token')
            config = settings(*v[2:6])
            countdown = int(v[6])
            if not 3 <= countdown <= 60:
                raise ValueError('Countdown must be 3–60 seconds')
            text = normalize(self.text.get('1.0', 'end-1c'))
            if not text or len(text) > 100000:
                raise ValueError('Enter 1–100000 characters')
        except ValueError as e:
            messagebox.showerror('Check input', str(e))
            return
        self.stop.clear()
        self.running = True
        self.start_button.state(['disabled'])
        threading.Thread(target=self.run, args=(port, v[1], text, config, countdown), daemon=True).start()

    def run(self, port, token, text, config, countdown):
        opener = build_opener(ProxyHandler({}))
        def request(path, data):
            req = Request(f'http://127.0.0.1:{port}/{path}', json.dumps(data).encode(), {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
            with opener.open(req, timeout=2) as response:
                return json.load(response)
        result = 'Stopped'
        try:
            for remaining in range(countdown, 0, -1):
                self.events.put(('status', f'Starts in {remaining}s — focus the destination on the receiver'))
                if self.stop.wait(1):
                    return
            session = request('begin', {})['session']
            for i, char in enumerate(text, 1):
                if self.stop.is_set():
                    break
                request('key', {'session': session, 'char': char})
                self.events.put(('status', f'Sent {i}/{len(text)} characters'))
                if i < len(text) and self.stop.wait(delay(i, config)):
                    break
            else:
                result = 'Completed'
        except Exception as e:
            result = f'Stopped: {e}. No automatic retry; inspect the destination before restarting.'
        finally:
            try:
                request('stop', {})
            except Exception:
                pass
            self.events.put(('done', result))

if __name__ == '__main__':
    root = tk.Tk()
    Sender(root)
    root.mainloop()
