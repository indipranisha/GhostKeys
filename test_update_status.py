"""A temporary network failure must not hide a previously confirmed update."""
import threading
import time
import unittest
from types import SimpleNamespace
import update_check


class UpdateStatusTests(unittest.TestCase):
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
