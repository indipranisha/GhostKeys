"""macOS Quartz synthetic key events."""
class Backend:
    def __init__(self):
        import Quartz
        import ApplicationServices
        from AppKit import NSWorkspace
        self.q = Quartz
        self.accessibility = ApplicationServices
        self.workspace = NSWorkspace.sharedWorkspace()

    def check(self):
        if not self.accessibility.AXIsProcessTrusted():
            raise ValueError('On the Mac receiver: grant Accessibility permission to its Python application, then quit and reopen the receiver')

    def focus(self):
        return self.workspace.frontmostApplication().processIdentifier()

    def escape(self):
        return self.q.CGEventSourceKeyState(self.q.kCGEventSourceStateCombinedSessionState, 53)

    def emit(self, char):
        q = self.q
        code = {' ': 49, '\n': 36, '\b': 51}.get(char, 0)
        for down in (True, False):
            event = q.CGEventCreateKeyboardEvent(None, code, down)
            if event is None:
                raise ValueError('Could not create keyboard event')
            q.CGEventSetFlags(event, 0)
            if char not in (' ', '\n', '\b'):
                q.CGEventKeyboardSetUnicodeString(event, len(char.encode('utf-16-le')) // 2, char)
            q.CGEventPost(q.kCGHIDEventTap, event)
