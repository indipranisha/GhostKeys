import ctypes
import os
import sys
import unittest
from unittest.mock import patch

class PlatformTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform=='win32','Windows ABI requires Windows')
    def test_windows_sendinput_abi(self):
        from ghostkeys_cli_receiver.backends.windows import INPUT
        self.assertEqual(ctypes.sizeof(INPUT),40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)
    @unittest.skipUnless(sys.platform.startswith('linux'),'Linux session guard requires Linux')
    def test_wayland_rejected_explicitly(self):
        from ghostkeys_cli_receiver.backends.linux import Backend
        with patch.dict(os.environ,{'XDG_SESSION_TYPE':'wayland','DISPLAY':':999'}):
            with self.assertRaisesRegex(ValueError,'X11'):Backend()
    def test_no_tk_dependency(self):
        import ghostkeys_cli_receiver.cli
        self.assertNotIn('tkinter',sys.modules)
