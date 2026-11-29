#!/usr/bin/env python3
"""Linux GUI. Connect to the localhost end of an SSH tunnel."""
import json
import threading
import queue
import random
import time
import os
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
        self.paused = threading.Event()
        frame = ttk.Frame(root, padding=12)
        frame.pack(fill='both', expand=True)
        self.values = {}
        for row, (label, value) in enumerate([('Local tunnel port', '8765'), ('Session token', ''), ('Words per minute', '60'), ('Pause every N characters (0 = off)', '40'), ('Minimum pause milliseconds', '1000'), ('Maximum pause milliseconds', '2000'), ('Start countdown milliseconds', '5000')]):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky='w')
            var = tk.StringVar(value=value)
            self.values[label] = var
            ttk.Entry(frame, textvariable=var, show='*' if label == 'Session token' else '').grid(row=row, column=1, sticky='ew')
        self.config_path = Path.home() / '.config' / 'ssh-hid-keyboard' / 'sender.json'
        try:
            saved = json.loads(self.config_path.read_text())
            for key, value in saved.items():
                if key in self.values: self.values[key].set(value)
        except (OSError, ValueError): pass
        menu = tk.Menu(root)
        menu.add_command(label='Settings: save configuration', command=self.save_config)
        root.config(menu=menu)
        self.random_pauses = tk.BooleanVar()
        ttk.Checkbutton(frame, text='Random character pauses (otherwise every N characters)', variable=self.random_pauses).grid(row=10, column=0, columnspan=2)
        ttk.Button(frame, text='Pause / Resume', command=self.toggle_pause).grid(row=11, column=0)
        self.connection = tk.StringVar(value='Disconnected')
        ttk.Label(frame, textvariable=self.connection).grid(row=12, column=0, columnspan=2)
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

    def save_config(self):
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.config_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w') as file:
            json.dump({key: value.get() for key, value in self.values.items()}, file)

    def toggle_pause(self):
        if self.running:
            if self.paused.is_set(): self.paused.clear()
            else: self.paused.set()

    def close(self):
        self.stop.set()
        self.root.destroy()

    def poll(self):
        try:
            while True:
                kind, text = self.events.get_nowait()
                if kind == 'connection': self.connection.set(text)
                else: self.status.set(text)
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
            config = settings(v[2], v[3], float(v[4])/1000, float(v[5])/1000)
            countdown = int(v[6])
            if not 0 <= countdown <= 60000:
                raise ValueError('Countdown must be 0–60000 milliseconds')
            text = normalize(self.text.get('1.0', 'end-1c'))
            if not text or len(text) > 100000:
                raise ValueError('Enter 1–100000 characters')
        except ValueError as e:
            messagebox.showerror('Check input', str(e))
            return
        self.stop.clear()
        self.paused.clear()
        self.use_random = self.random_pauses.get()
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
            for remaining in range(countdown, 0, -50):
                self.events.put(('status', f'Starts in {remaining} ms — focus the destination on the receiver'))
                if self.stop.wait(min(50, remaining)/1000):
                    return
            info = request('status', {})
            self.events.put(('connection', f"Connected | IP {info['ip']} | MAC {info['mac']} | receiver port {info['port']} | local port {port}"))
            session = request('begin', {})['session']
            started = time.monotonic()
            transferred = 0
            for i, char in enumerate(text, 1):
                if self.stop.is_set():
                    break
                while self.paused.is_set() and not self.stop.wait(0.05):
                    self.events.put(('status', f'Paused at {i-1}/{len(text)} characters'))
                if self.stop.is_set(): break
                request('key', {'session': session, 'char': char})
                transferred += len(char.encode())
                self.events.put(('status', f'Sent {i}/{len(text)} characters | {transferred/max(0.001,time.monotonic()-started):.1f} bytes/s'))
                if i < len(text) and self.stop.wait(delay((config[1] if random.randrange(max(1,config[1])) == 0 else 1) if self.use_random and config[1] > 1 else i, config)):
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
