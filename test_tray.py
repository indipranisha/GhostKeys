import queue
import sys
import tkinter as tk
import unittest
from unittest.mock import Mock,patch
from tray import Tray,desktop_supports_tray
from ui import show_window
class TrayTests(unittest.TestCase):
 def test_no_restore_backend_minimizes_to_taskbar(self):
  root=Mock();tray=Tray(queue.Queue());tray.minimize(root)
  root.iconify.assert_called_once();root.withdraw.assert_not_called()
 def test_confirmed_tray_backend_can_hide(self):
  root=Mock();tray=Tray(queue.Queue());tray.available=True;tray.can_restore=True;tray.ready.set();tray.minimize(root)
  root.withdraw.assert_called_once()
 def test_linux_without_tray_host_is_not_hidden(self):
  import types
  icon=type('Icon',(),{'__module__':'pystray._xorg'})()
  connection=Mock();connection.get_selection_owner.return_value=None
  fake=types.ModuleType('Xlib');fake.display=Mock();fake.display.Display.return_value=connection
  with patch('tray.sys.platform','linux'),patch.dict('sys.modules',{'Xlib':fake}):self.assertFalse(desktop_supports_tray(icon))
  connection.close.assert_called_once()
 def test_sender_show_routes_to_window_event(self):
  events=queue.Queue();Tray(events,'sender').emit('show');self.assertEqual(events.get_nowait(),('window','show'))
 def test_mac_menu_restores_hidden_window(self):
  if sys.platform!='darwin':self.skipTest('Native Mac menu test')
  root=tk.Tk();self.addCleanup(root.destroy);events=queue.Queue();tray=Tray(events)
  try:
   tray.start();self.assertTrue(tray.can_restore,tray.error)
   root.update();tray.minimize(root);root.update();self.assertEqual(root.state(),'withdrawn')
   tray._menu.performActionForItemAtIndex_(0)
   self.assertEqual(events.get(timeout=1),'show');show_window(root);root.update()
   self.assertEqual(root.state(),'normal');self.assertTrue(root.winfo_viewable())
  finally:tray.close()
if __name__=='__main__':unittest.main()
