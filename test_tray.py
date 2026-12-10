import queue
import sys
import tkinter as tk
import unittest
from unittest.mock import Mock,patch
from tray import Tray,desktop_supports_tray,interactive_icon_class
from ui import show_window,theme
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
 def test_tray_host_loss_restores_taskbar_access(self):
  root=Mock();root.state.return_value='withdrawn';tray=Tray(queue.Queue())
  tray.check(root);root.deiconify.assert_called_once();root.iconify.assert_called_once()
 def test_xorg_clicks_offer_show_and_popup_menu(self):
  class Base:
   __module__='pystray._xorg'
   def __call__(self):self.show()
  from types import SimpleNamespace
  with patch('tray.sys.platform','linux'):
   icon=interactive_icon_class(Base)();icon.show=Mock();icon.ghostkeys_menu=Mock()
   icon._on_button_press(SimpleNamespace(detail=1));icon.show.assert_called_once()
   icon._on_button_press(SimpleNamespace(detail=3));icon.ghostkeys_menu.assert_called_once()
 def test_popup_actions_are_available_while_window_hidden(self):
  root=tk.Tk();self.addCleanup(root.destroy);root.withdraw()
  events=queue.Queue();tray=Tray(events,'sender');self.addCleanup(tray.close)
  with patch.object(tk.Menu,'tk_popup') as popup:tray.popup(root);popup.assert_called_once()
  root.update()
  self.assertEqual(tray._popup.entrycget(0,'label'),'Show GhostKeys Sender')
  tray._popup.invoke(0);self.assertEqual(events.get_nowait(),('window','show'))
  show_window(root);root.update();self.assertEqual(root.state(),'normal')
  tray._popup.invoke(1);self.assertEqual(events.get_nowait(),('window','hide'))
  tray._popup.invoke(3);self.assertEqual(events.get_nowait(),('window','quit'))
 def test_mac_menu_restores_hidden_window(self):
  if sys.platform!='darwin':self.skipTest('Native Mac menu test')
  root=tk.Tk();theme(root);self.addCleanup(root.destroy);events=queue.Queue();tray=Tray(events)
  try:
   tray.start();self.assertTrue(tray.can_restore,tray.error)
   root.update();tray.minimize(root);root.update();self.assertEqual(root.state(),'withdrawn')
   tray._menu.performActionForItemAtIndex_(0)
   self.assertEqual(events.get(timeout=1),'show');show_window(root);root.update()
   self.assertEqual(root.state(),'normal');self.assertTrue(root.winfo_viewable())
   tray._menu.performActionForItemAtIndex_(1);self.assertEqual(events.get(timeout=1),'hide')
   for _ in range(3):
    tray.minimize(root);root.update();self.assertEqual(root.state(),'withdrawn')
    tray._menu.performActionForItemAtIndex_(0);self.assertEqual(events.get(timeout=1),'show')
    show_window(root);root.update();self.assertTrue(root.winfo_viewable())
   root.withdraw();root.tk.call('::tk::mac::ReopenApplication');root.update();self.assertTrue(root.winfo_viewable())
  finally:tray.close()
if __name__=='__main__':unittest.main()
