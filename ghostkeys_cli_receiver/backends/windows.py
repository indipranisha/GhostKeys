"""Windows SendInput backend. Requires an interactive desktop session."""
import ctypes
from ctypes import wintypes

ULONG_PTR = ctypes.c_size_t
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_SPACE = 0x20
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B
INPUT_KEYBOARD = 1

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD),
                ('dwExtraInfo', ULONG_PTR)]

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD), ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]

class INPUT_UNION(ctypes.Union):
    _fields_ = [('ki', KEYBDINPUT), ('mi', MOUSEINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [('type', wintypes.DWORD), ('u', INPUT_UNION)]

class Backend:
    def __init__(self):
        self.user32 = ctypes.WinDLL('user32', use_last_error=True)
        self.user32.GetForegroundWindow.restype = wintypes.HWND
        self.user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
        self.user32.GetAsyncKeyState.restype = ctypes.c_short
        self.user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
        self.user32.SendInput.restype = wintypes.UINT

    def check(self):
        if not self.focus():
            raise ValueError('No foreground window is available')

    def focus(self):
        return self.user32.GetForegroundWindow()

    def escape(self):
        return bool(self.user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000)

    def emit(self, char):
        if char in (' ', '\n', '\b'):
            pairs = [({' ': VK_SPACE, '\n': VK_RETURN, '\b': 0x08}[char], 0)]
        else:
            data = char.encode('utf-16-le')
            pairs = [(0, int.from_bytes(data[i:i+2], 'little')) for i in range(0, len(data), 2)]
        events = []
        for vk, scan in pairs:
            flags = KEYEVENTF_UNICODE if not vk else 0
            events.append(INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(vk, scan, flags, 0, 0))))
            events.append(INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(vk, scan, flags | KEYEVENTF_KEYUP, 0, 0))))
        array = (INPUT * len(events))(*events)
        sent = self.user32.SendInput(len(events), array, ctypes.sizeof(INPUT))
        if sent != len(events):
            raise ValueError('Windows rejected synthetic input; check application privilege and focus')
