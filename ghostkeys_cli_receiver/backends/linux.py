"""Linux X11 backend using xdotool and python-xlib."""
import os
import subprocess
from Xlib import display, XK

class Backend:
    def __init__(self):
        if os.environ.get('XDG_SESSION_TYPE') == 'wayland' or not os.environ.get('DISPLAY'):
            raise ValueError('Log in to an X11 session; this receiver does not support Wayland')
        self.display = display.Display()
        self.escape_code = self.display.keysym_to_keycode(XK.string_to_keysym('Escape'))

    def check(self):
        if not self.focus():
            raise ValueError('No focused X11 window is available')

    def focus(self):
        return subprocess.check_output(['xdotool', 'getwindowfocus'], text=True, timeout=2).strip()

    def escape(self):
        keys = self.display.query_keymap()
        code = self.escape_code
        return bool(code and keys[code // 8] & (1 << (code % 8)))

    def emit(self, char):
        if char in (' ', '\n', '\b'):
            command = ['xdotool', 'key', '--clearmodifiers', {' ': 'space', '\n': 'Return', '\b': 'BackSpace'}[char]]
        else:
            command = ['xdotool', 'type', '--clearmodifiers', '--delay', '0', '--', char]
        subprocess.run(command, check=True, timeout=3, stdout=subprocess.DEVNULL)
