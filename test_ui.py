import tkinter as tk
from tkinter import ttk
import unittest
from ui import bind_clipboard,clipboard

class ClipboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:cls.root=tk.Tk();cls.root.withdraw()
        except tk.TclError as error:raise unittest.SkipTest('Desktop unavailable: '+str(error))
        try:cls.previous=cls.root.clipboard_get()
        except tk.TclError:cls.previous=None
    @classmethod
    def tearDownClass(cls):
        cls.root.clipboard_clear()
        if cls.previous is not None:cls.root.clipboard_append(cls.previous)
        cls.root.destroy()
    def test_text_copy_paste_and_undo(self):
        widget=tk.Text(self.root,undo=True);bind_clipboard(widget)
        widget.insert('1.0',' a  b\n\nc ');clipboard(widget,'select_all');clipboard(widget,'copy')
        self.assertEqual(self.root.clipboard_get(),' a  b\n\nc ')
        clipboard(widget,'clear');clipboard(widget,'paste')
        self.assertEqual(widget.get('1.0','end-1c'),' a  b\n\nc ')
        clipboard(widget,'undo');self.assertEqual(widget.get('1.0','end-1c'),'')
        self.assertTrue(widget.bind('<Control-v>'));self.assertTrue(widget.bind('<Button-3>'))
        widget.destroy()
    def test_entry_selected_text_and_readonly(self):
        widget=ttk.Entry(self.root);bind_clipboard(widget);widget.insert(0,'left-token-right')
        widget.selection_range(5,10);clipboard(widget,'copy');self.assertEqual(self.root.clipboard_get(),'token')
        widget.selection_range(0,'end');clipboard(widget,'paste');self.assertEqual(widget.get(),'token')
        widget.configure(state='readonly');self.root.clipboard_clear();self.root.clipboard_append('replace')
        clipboard(widget,'paste');self.assertEqual(widget.get(),'token')
        clipboard(widget,'select_all');clipboard(widget,'copy');self.assertEqual(self.root.clipboard_get(),'token')
        widget.destroy()
    def test_disabled_editor_allows_copy_not_edits(self):
        widget=tk.Text(self.root);bind_clipboard(widget);widget.insert('1.0','snapshot');widget.configure(state='disabled')
        clipboard(widget,'select_all');clipboard(widget,'cut');self.assertEqual(self.root.clipboard_get(),'snapshot')
        clipboard(widget,'paste');self.assertEqual(widget.get('1.0','end-1c'),'snapshot');widget.destroy()
if __name__=='__main__':unittest.main()
