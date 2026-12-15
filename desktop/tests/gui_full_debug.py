import tempfile, time, threading, tkinter as tk
from pathlib import Path
from unittest.mock import patch
from app.model import Lab
from app.ui import App
from tests.gui_regression import check

def main():
    with tempfile.TemporaryDirectory() as d:
        root=tk.Tk(); app=App(root,Lab(),Path(d)/'prefs'); app.show('Files');root.update(); release=threading.Event()
        def work(*a,**kw):
            release.wait(5);return {'output':'test'}
        try:
            app.file_src.set('input');app.file_dst.set('output');app.file_password.set('long password test');app.file_confirm.set('long password test')
            with patch('app.file_workspace.process',work):
                app.file_start.invoke(); root.update()
                check(app.busy and all('disabled' in w.state() for w in app.file_controls),'all file controls locked during operation')
                release.set();deadline=time.monotonic()+10
                while app.busy and time.monotonic()<deadline:root.update();time.sleep(.01)
                check(not app.busy and all('disabled' not in w.state() for w in app.file_controls),'file controls restored on completion')
        finally:release.set();root.destroy()
if __name__=='__main__':main()
