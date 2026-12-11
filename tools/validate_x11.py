#!/usr/bin/env python3
"""Linux native X11 event validation; explicitly isolated in Xvfb, no user apps."""
import argparse
import json
import os
from pathlib import Path
import time
from Xlib import X, XK, display
from ghostkeys_cli_receiver.backends.linux import Backend

p=argparse.ArgumentParser();p.add_argument('--report');args=p.parse_args()
if os.environ.get('GHOSTKEYS_XVFB_TEST')!='1':raise SystemExit('Run explicitly under xvfb-run with GHOSTKEYS_XVFB_TEST=1; never target a user desktop.')
d=display.Display();window=d.screen().root.create_window(10,10,200,100,0,d.screen().root_depth,event_mask=X.KeyPressMask|X.KeyReleaseMask)
backend=None
try:
    window.set_wm_name('GhostKeys disposable virtual-display test');window.map();window.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
    backend=Backend();backend.check();assert backend.focus()==str(window.id);assert not backend.escape()
    for char in ['a',' ','\n','\b']:
        assert backend.focus()==str(window.id)
        backend.emit(char)
    presses=[];releases=[];until=time.monotonic()+3
    while time.monotonic()<until and len(releases)<4:
        if not d.pending_events():time.sleep(.01);continue
        event=d.next_event()
        if event.type==X.KeyPress:presses.append(event.detail)
        if event.type==X.KeyRelease:releases.append(event.detail)
    expected=[d.keysym_to_keycode(XK.string_to_keysym(k)) for k in ['a','space','Return','BackSpace']]
    assert presses==expected and releases==expected,(presses,releases,expected)
    result={'platform':'Linux','display':'isolated Xvfb','backend':'native xdotool/python-xlib','native_keydown_up_order_exact':True,'keys':['a','Space','Return','Backspace'],'user_desktop_touched':False,'physical_hardware_or_application_text_certified':False}
finally:
    window.destroy();d.sync();d.close()
    if backend:backend.display.close()
print(json.dumps(result,indent=2))
if args.report:Path(args.report).write_text(json.dumps(result,indent=2)+'\n')
