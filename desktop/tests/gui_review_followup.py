"""Focused real-Tk regression checks for the independent GUI review."""
import tempfile, time, threading, tkinter as tk
from pathlib import Path
from unittest.mock import patch
from app.model import Lab
from app.ui import App, MUTED
from app.file_vault import Cancelled
from tests.gui_regression import check

def main():
    with tempfile.TemporaryDirectory() as t:
        root=tk.Tk(); app=App(root,Lab(),Path(t)/'prefs');app.show('Files');root.update()
        release=threading.Event()
        def fill(pw='a sufficiently long password',confirm=None):
            app.file_src.set('input');app.file_dst.set('output');app.file_password.set(pw);app.file_confirm.set(pw if confirm is None else confirm)
        def wait():
            deadline=time.monotonic()+5
            while app.busy and time.monotonic()<deadline:root.update();time.sleep(.01)
            assert not app.busy
        def unlocked():
            return not app.busy and app.file_worker is None and all('disabled' not in w.state() for w in app.file_controls) and all(b.cget('state')=='normal' for b in app.nav.values()) and 'disabled' not in app.file_start.state() and 'disabled' in app.file_stop.state()
        try:
            for pw in ('','x'):
                fill(pw)
                with patch('app.file_workspace.process') as process:
                    app.file_start.invoke();check(not app.busy and not process.called and '12 characters' in app.file_status.cget('text'),'reject weak password before worker')
            fill(confirm='mismatch');app.file_start.invoke();check(not app.busy and 'confirm' in app.file_status.cget('text'),'mismatched password rejected')
            fill()
            with patch('app.file_workspace.threading.Thread.start',side_effect=RuntimeError('injected startup failure')):
                app.file_start.invoke();check(unlocked() and 'injected startup failure' in app.file_status.cget('text'),'startup failure restores controls and nav')
            def worker(*a,**kw):
                release.wait(5);kw['progress'](1,2);raise Cancelled()
            fill()
            with patch('app.file_workspace.process',worker):
                app.file_start.invoke();root.update();app.file_stop.invoke();check(app.file_cancel.is_set() and 'disabled' in app.file_stop.state() and app.file_status.cget('text')=='Cancelling…','cancel feedback immediate')
                release.set();wait();check(unlocked() and 'Cancelled' in app.file_status.cget('text') and app.file_status.cget('fg')==MUTED,'message-less cancel neutral and restores nav')
            for result in ({},None,{'output':123}, {'output':''}):
                fill()
                with patch('app.file_workspace.process',return_value=result):
                    app.file_start.invoke();wait()
                    check(unlocked() and 'Unexpected operation result' in app.file_status.cget('text') and float(app.file_progress['value'])!=100,'malformed backend result restores controls without false success')
            release.clear();fill()
            with patch('app.file_workspace.process',worker):
                app.file_start.invoke();app.close();check(app.file_cancel.is_set() and root.winfo_exists() and 'disabled' in app.file_stop.state(),'close requests cancellation without destroying UI');release.set();wait()
            check(unlocked(),'close cancellation restores controls')
        finally:release.set();root.destroy()
if __name__=='__main__':main()
