"""Regression checks for editable drafts, accessible controls and diagnostic copying."""
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch
from ui import theme, Button, ToggleSwitch, RoundedChoice, SelectableDetails, StatusMessage, clipboard

class UiImprovementTests(unittest.TestCase):
    def setUp(self):
        self.root=tk.Tk();theme(self.root)
        try:self.clip=self.root.clipboard_get()
        except tk.TclError:self.clip=None
    def tearDown(self):
        self.root.clipboard_clear()
        if self.clip is not None:self.root.clipboard_append(self.clip)
        self.root.destroy()
    def test_switch_state_and_disabled_semantics(self):
        value=tk.BooleanVar(value=False);switch=ToggleSwitch(self.root,text='Random pause interval',variable=value);switch.pack();self.root.update()
        switch.invoke();self.assertTrue(value.get())
        switch.state(['disabled']);switch.invoke();self.assertTrue(value.get())
        switch.state(['!disabled']);switch.invoke();self.assertFalse(value.get())
    def test_details_copy_selection_and_all_and_update(self):
        value=tk.StringVar(value='Sender IP: 192.0.2.1\nReceiver Port: 8765');details=SelectableDetails(self.root,value);details.pack();self.root.update()
        details.tag_add('sel','1.11','1.end');clipboard(details,'copy');self.assertEqual(self.root.clipboard_get(),'192.0.2.1')
        clipboard(details,'select_all');clipboard(details,'copy');self.assertEqual(self.root.clipboard_get(),value.get())
        clipboard(details,'clear');self.assertEqual(details.get('1.0','end-1c'),value.get())
        value.set('Disconnected');self.assertEqual(details.get('1.0','end-1c'),'Disconnected')
    def test_full_multiline_status_copy_and_update_dot(self):
        status=tk.StringVar(value='SSH failure\nFull details');panel=StatusMessage(self.root,status);panel.pack();self.root.update()
        button=next(w for w in panel.winfo_children() if isinstance(w,Button));button.invoke();self.assertEqual(self.root.clipboard_get(),status.get())
        status.set('Connected');button.invoke();self.assertEqual(self.root.clipboard_get(),'Connected')
        about=Button(self.root,text='',icon='about');about.pack();about.set_update_available(True);self.root.update()
        self.assertTrue(about._update_dot.winfo_ismapped());about.set_update_available(False);self.assertFalse(about._update_dot.winfo_ismapped())
    def test_rounded_choice_preserves_selection(self):
        style=ttk.Style(self.root);style.configure('BatchMode.Toolbutton',background='#e8f1f1');style.map('BatchMode.Toolbutton',background=[('selected','#087e74')])
        value=tk.StringVar(value='char');a=RoundedChoice(self.root,text='Character',variable=value,value='char');b=RoundedChoice(self.root,text='Batch',variable=value,value='batch');a.pack();b.pack();self.root.update()
        b.invoke();self.assertEqual(value.get(),'batch');self.assertIn('selected',b.state());self.assertNotIn('selected',a.state())

if __name__=='__main__':unittest.main()
