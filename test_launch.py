"""Native splash lifetime: borderless animation must release the usable main window."""
import time
import tkinter as tk
import unittest
import launch
class LaunchTests(unittest.TestCase):
    def test_launcher_releases_main_window(self):
        root=tk.Tk()
        try:
            root.geometry('640x420');root.withdraw();root.update()
            splash=launch.show(root)
            if splash is None:
                root.update()
                self.assertTrue(root.winfo_viewable());return
            self.assertTrue(splash.overrideredirect())
            deadline=time.monotonic()+3
            while splash.winfo_exists() and time.monotonic()<deadline:root.update();time.sleep(.01)
            self.assertFalse(splash.winfo_exists());self.assertTrue(root.winfo_viewable())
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
