"""Linux XEmbed host fixture exercises real tray events and the Tk popup."""
import queue
import sys
import time
import tkinter as tk
import unittest
from unittest.mock import patch
from tray import Tray
from ui import show_window

class NativeXorgTrayTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform=='linux','Requires Linux X11')
    def test_real_tray_right_click_menu_and_left_click_restore(self):
        from Xlib import display,X
        from Xlib.ext import xtest
        import pystray
        from pystray._xorg import Icon
        bus=display.Display();screen=bus.screen()
        selection=bus.intern_atom('_NET_SYSTEM_TRAY_S'+str(bus.get_default_screen()))
        if bus.get_selection_owner(selection):
            bus.close();self.skipTest('Do not replace an existing desktop tray host')
        host=screen.root.create_window(0,0,32,32,0,screen.root_depth)
        host.set_selection_owner(selection,X.CurrentTime);bus.sync()
        root=tk.Tk();events=queue.Queue();tray=Tray(events,'sender')
        try:
            with patch.object(pystray,'Icon',Icon):tray.start()
            self.assertTrue(tray.ready.wait(3),tray.error)
            root.update();self.assertTrue(tray.minimize(root));root.update()
            self.assertEqual(root.state(),'withdrawn')
            # Embed/map the icon, then inject native pointer input through XTest.
            window=bus.create_resource_object('window',tray.icon._window.id)
            window.reparent(host,0,0);window.configure(width=24,height=24)
            window.map();host.map();host.configure(stack_mode=X.Above);bus.sync()
            self.assertTrue(window.get_attributes().all_event_masks & X.ButtonPressMask)
            def click(button):
                host.configure(stack_mode=X.Above);bus.sync()
                xtest.fake_input(bus,X.MotionNotify,x=10,y=10)
                xtest.fake_input(bus,X.ButtonPress,button)
                xtest.fake_input(bus,X.ButtonRelease,button);bus.sync()
            tray.icon._assert_icon_data(24,24)
            click(3);self.assertEqual(events.get(timeout=3),('window','menu'))
            tray.popup(root);root.update()
            self.assertTrue(tray._popup.winfo_ismapped())
            tray._popup.invoke(0);self.assertEqual(events.get(timeout=1),('window','show'))
            show_window(root);root.update();self.assertEqual(root.state(),'normal')
            tray._popup.unpost()
            tray.minimize(root);root.update()
            click(1);self.assertEqual(events.get(timeout=3),('window','show'))
            show_window(root);root.update();self.assertTrue(root.winfo_viewable())
        finally:
            tray.close();root.destroy();host.destroy();bus.sync();bus.close()

if __name__=='__main__':unittest.main()
