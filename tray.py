"""Tray callbacks enqueue actions; Tk is accessed only from its main thread."""
import sys
import threading

class Tray:
    def __init__(self,commands):
        self.ready=threading.Event();self.commands=commands;self.icon=None;self.available=False;self.error=''
    def start(self):
        try:
            import pystray
            from PIL import Image,ImageDraw
            image=Image.new('RGBA',(64,64),(0,0,0,0));draw=ImageDraw.Draw(image)
            draw.rounded_rectangle((4,14,60,50),radius=5,fill='#2475b8')
            for y in (23,33):
                for x in range(12,54,10):draw.rectangle((x,y,x+5,y+4),fill='white')
            draw.rectangle((19,43,46,46),fill='white')
            def action(name): return lambda *args:self.commands.put(name)
            self.icon=pystray.Icon('SSH HID Keyboard',image,'SSH HID Keyboard',pystray.Menu(
                pystray.MenuItem('Show receiver',action('show'),default=True),
                pystray.MenuItem('Disarm receiver',action('disarm')),
                pystray.MenuItem('Quit',action('quit'))))
            def setup(icon):
                icon.visible=True
                self.ready.set()
            if sys.platform=='darwin': self.icon.run_detached(setup=setup)
            else:
                def run():
                    try: self.icon.run(setup=setup)
                    except Exception as error: self.error=f'Tray unavailable: {error}'
                threading.Thread(target=run,daemon=True).start()
            # Wait for pystray readiness without blocking Tk or hiding a window prematurely.
            self.available=True
        except Exception as error:
            self.error=f'Tray unavailable; window minimizes to taskbar/Dock. {error}'
    def close(self):
        if self.icon: self.icon.stop()
