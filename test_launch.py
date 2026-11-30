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
