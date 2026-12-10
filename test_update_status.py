"""A temporary network failure must not hide a previously confirmed update."""
import threading
import time
import unittest
from types import SimpleNamespace
import update_check


class UpdateStatusTests(unittest.TestCase):
    def setUp(self):
        # Collect destroyed GUI fixtures on the GUI thread before workers allocate.
        import gc
        gc.collect()
    def test_destroy_releases_gui_while_checker_is_still_running(self):
        import weakref,gc
        started=threading.Event();release=threading.Event()
        class Root:
            def bind(self,*a,**k):pass
            def after(self,*a):return 'scheduled'
            def after_cancel(self,*a):pass
        def checker(path):started.set();release.wait(3);return None
        root=Root();ref=weakref.ref(root)
        watcher=update_check.Watcher(root,object(),checker=checker)
        try:
            self.assertTrue(started.wait(1))
            watcher.destroy(SimpleNamespace(widget=root));del root;gc.collect()
            self.assertIsNone(ref(),'Background update must not retain a destroyed GUI')
            self.assertIsNone(watcher.root);self.assertIsNone(watcher.button)
        finally:release.set()

    def test_offline_retry_keeps_badge_then_success_can_clear_it(self):
        owner=threading.get_ident()
        class Value:
            def set(self,value):
                assert threading.get_ident()==owner
                self.value=value
        class Button:
            def configure(self,**options):
                assert threading.get_ident()==owner
                self.text=options['text']
        class Root:
            _available_update=None
            _update_status=Value()
            def bind(self,*args,**kwargs):pass
            def after(self,*args):return 'scheduled'
            def after_cancel(self,*args):pass
        calls=[]
        def checker(path):
            calls.append(path)
            if len(calls)==1:return '9.0.0'
            if len(calls)==2:raise OSError('Network unavailable')
            return None
        now=[0]
        root,button=Root(),Button()
        watcher=update_check.Watcher(root,button,checker=checker,clock=lambda:now[0])
        def complete():
            deadline=time.monotonic()+2
            while watcher.running and time.monotonic()<deadline:
                watcher.tick();time.sleep(.005)
            self.assertFalse(watcher.running)
        try:
            complete()
            self.assertEqual(root._available_update,'9.0.0');self.assertEqual(button.text,'About ●')
            now[0]=watcher.next_check;watcher.tick();complete()
            self.assertEqual(root._available_update,'9.0.0');self.assertEqual(button.text,'About ●')
            self.assertEqual(root._update_status.value,'Network unavailable')
            self.assertEqual(watcher.next_check,now[0]+update_check.RETRY)
            now[0]=watcher.next_check;watcher.tick();complete()
            self.assertIsNone(root._available_update);self.assertEqual(button.text,'About')
        finally:watcher.destroy(SimpleNamespace(widget=root))

    def test_icon_only_about_uses_visible_badge_instead_of_hidden_text(self):
        class Root:
            _available_update=None
            _update_status=SimpleNamespace(set=lambda value:None)
            def bind(self,*args,**kwargs):pass
            def after(self,*args):return 'pending'
            def after_cancel(self,*args):pass
        class IconButton:
            icon_only=True
            def set_update_available(self,value):self.badge=value
            def configure(self,**kwargs):raise AssertionError('Icon-only update state must not rely on hidden button text')
        root,button=Root(),IconButton()
        watcher=update_check.Watcher(root,button,checker=lambda path:'9.0.0',clock=lambda:0)
        deadline=time.monotonic()+2
        while watcher.running and time.monotonic()<deadline:
            watcher.tick();time.sleep(.005)
        self.assertFalse(watcher.running);self.assertTrue(button.badge)
        watcher.events.put((None,'Offline'));watcher.tick();self.assertTrue(button.badge)
        watcher.events.put((None,None));watcher.tick();self.assertFalse(button.badge)
        watcher.destroy(SimpleNamespace(widget=root))
