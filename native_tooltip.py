"""Use OS tooltip controls without changing the application's button theme."""
import sys


class MacTooltip:
    kind = 'AppKit'

    def __init__(self, widget, text):
        from Foundation import NSString
        self.widget = widget
        # AppKit holds the owner weakly; keep this string alive until removal.
        self.owner = NSString.stringWithString_(text)
        self.view = self.tag = self.rect = None

    @property
    def ready(self):
        return self.tag is not None

    def update(self):
        from AppKit import NSApplication, NSMakeRect
        top = self.widget.winfo_toplevel()
        windows = NSApplication.sharedApplication().windows()
        window = next((w for w in windows if w.isVisible() and str(w.title()) == top.title()), None)
        if window is None:
            return False
        view = window.contentView()
        x = self.widget.winfo_rootx() - top.winfo_rootx()
        y = self.widget.winfo_rooty() - top.winfo_rooty()
        width, height = self.widget.winfo_width(), self.widget.winfo_height()
        if not view.isFlipped():
            y = view.bounds().size.height - y - height
        rect = (x, y, width, height)
        if self.ready and self.view == view and self.rect == rect:
            return True
        self._remove()
        self.view, self.rect = view, rect
        self.tag = view.addToolTipRect_owner_userData_(NSMakeRect(*rect), self.owner, None)
        return True

    def hide(self):
        # AppKit handles hover delay and dismissal, including clicks/unmapping.
        pass

    def _remove(self):
        if self.ready:
            self.view.removeToolTip_(self.tag)
        self.view = self.tag = self.rect = None

    def close(self):
        self._remove()
        self.widget = self.owner = None


class WindowsTooltip:
    kind = 'Windows'

    def __init__(self, widget, text):
        import ctypes as c
        from ctypes import wintypes as w
        self.c, self.widget = c, widget
        self.hwnd = None
        class ToolInfo(c.Structure):
            _fields_ = [('cbSize', w.UINT), ('uFlags', w.UINT), ('hwnd', w.HWND),
                        ('uId', c.c_size_t), ('rect', w.RECT), ('hinst', w.HINSTANCE),
                        ('lpszText', w.LPWSTR), ('lParam', c.c_ssize_t), ('lpReserved', c.c_void_p)]
        class InitControls(c.Structure):
            _fields_ = [('dwSize', w.DWORD), ('dwICC', w.DWORD)]
        self.user = c.WinDLL('user32', use_last_error=True)
        controls = c.WinDLL('comctl32', use_last_error=True)
        controls.InitCommonControlsEx.argtypes = [c.POINTER(InitControls)]
        controls.InitCommonControlsEx.restype = w.BOOL
        init = InitControls(c.sizeof(InitControls), 0xff)
        if not controls.InitCommonControlsEx(c.byref(init)):
            raise OSError('Windows common controls unavailable')
        self.user.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
                                             c.c_int, c.c_int, c.c_int, c.c_int,
                                             w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p]
        self.user.CreateWindowExW.restype = w.HWND
        self.user.SendMessageW.argtypes = [w.HWND, w.UINT, c.c_size_t, c.c_ssize_t]
        self.user.SendMessageW.restype = c.c_ssize_t
        self.user.DestroyWindow.argtypes = [w.HWND]
        self.user.DestroyWindow.restype = w.BOOL
        self.user.IsWindow.argtypes = [w.HWND]
        self.user.IsWindow.restype = w.BOOL
        self.user.SetWindowPos.argtypes = [w.HWND, w.HWND, c.c_int, c.c_int, c.c_int, c.c_int, w.UINT]
        self.user.SetWindowPos.restype = w.BOOL
        self.buffer = c.create_unicode_buffer(text)
        self.info = ToolInfo()
        self.info.cbSize = c.sizeof(ToolInfo)
        self.info.uFlags = 0x01 | 0x10  # TTF_IDISHWND | TTF_SUBCLASS
        self.info.hwnd = widget.winfo_toplevel().winfo_id()
        self.info.uId = widget.winfo_id()
        self.info.lpszText = c.cast(self.buffer, w.LPWSTR)

    @property
    def ready(self):
        return bool(self.hwnd)

    def update(self):
        if self.ready:
            return True
        if not self.user.IsWindow(self.info.uId):
            return False
        # Standard rectangular OS tooltip: no balloon, custom colors or font.
        self.hwnd = self.user.CreateWindowExW(0x08000088, 'tooltips_class32', None,
                                             0x80000003, 0, 0, 0, 0,
                                             self.info.hwnd, None, None, None)
        if not self.hwnd:
            raise OSError('Windows tooltip could not be created')
        self.user.SetWindowPos(self.hwnd, -1, 0, 0, 0, 0, 0x13)
        if not self.user.SendMessageW(self.hwnd, 0x400 + 50, 0, self.c.addressof(self.info)):
            self.close()
            raise OSError('Windows tooltip could not be registered')
        return True

    def hide(self):
        if self.ready:
            self.user.SendMessageW(self.hwnd, 0x400 + 28, 0, 0)  # TTM_POP

    def close(self):
        if self.ready and self.user.IsWindow(self.hwnd):
            self.user.DestroyWindow(self.hwnd)
        self.hwnd = self.widget = self.info = self.buffer = None


def create_tooltip(widget, text):
    if sys.platform == 'darwin':
        return MacTooltip(widget, text)
    if sys.platform == 'win32':
        return WindowsTooltip(widget, text)
    return None
