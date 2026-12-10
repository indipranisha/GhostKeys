"""Native splash lifetime: borderless animation must release the usable main window."""
import time
import sys
import tkinter as tk
import unittest
import launch
class LaunchTests(unittest.TestCase):
    def test_launcher_releases_main_window(self):
        root=tk.Tk()
        try:
            root.geometry('640x420');root.withdraw();root.update()
            splash=launch.show(root)
            if sys.platform=='darwin':self.assertIsNotNone(splash,'Supported Mac splash must not silently fall back')
            if splash is None:
                root.update()
                self.assertTrue(root.winfo_viewable());return
            if sys.platform=='darwin':
                self.assertIsInstance(splash,launch.MacSplash)
                self.assertFalse(splash.window.isOpaque());self.assertFalse(splash.window.hasShadow());self.assertFalse(splash.view.isOpaque())
                self.assertEqual(splash.window.styleMask(),0)
                self.assertEqual(splash.window.backgroundColor().alphaComponent(),0)
                deadline=time.monotonic()+3
                while not splash.closed and time.monotonic()<deadline:root.update();time.sleep(.01)
                self.assertTrue(splash.closed)
            else:
                self.assertTrue(splash.overrideredirect())
                deadline=time.monotonic()+3
                while splash.winfo_exists() and time.monotonic()<deadline:root.update();time.sleep(.01)
                self.assertFalse(splash.winfo_exists())
            self.assertTrue(root.winfo_viewable())
        finally:root.destroy()

    @unittest.skipUnless(__import__('sys').platform.startswith('linux'),'X11-only transparency check')
    def test_x11_compositor_has_no_square_fallback(self):
        import shutil,subprocess
        if not shutil.which('picom'):self.skipTest('picom fixture unavailable')
        compositor=subprocess.Popen(['picom','--backend','xrender','--config','/dev/null'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        root=tk.Tk()
        try:
            deadline=time.monotonic()+2
            while not launch.supported(root) and time.monotonic()<deadline:root.update();time.sleep(.02)
            self.assertTrue(launch.supported(root))
            root.update();splash=launch.show(root);self.assertIsNotNone(splash)
            self.assertTrue(splash.winfo_exists());self.assertFalse(root.winfo_viewable())
            deadline=time.monotonic()+3
            while splash.winfo_exists() and time.monotonic()<deadline:root.update();time.sleep(.01)
            self.assertFalse(splash.winfo_exists());self.assertTrue(root.winfo_viewable())
        finally:
            root.destroy();compositor.terminate();compositor.wait(timeout=3)
