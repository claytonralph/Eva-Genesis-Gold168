"""Real Tk regression tests; simulated results isolate GUI state, not cipher qualification."""
import tkinter as tk, tempfile, json
from pathlib import Path
from unittest.mock import patch
from app.model import Lab, Result
from app.ui import App
from app.preferences import load

def check(cond,msg):
    if not cond: raise AssertionError(msg)
    print('PASS',msg,flush=True)

def run():
    with tempfile.TemporaryDirectory() as temp:
        prefs=Path(temp)/'prefs.json'; root=tk.Tk(); lab=Lab(); a=App(root,lab,prefs); root.update()
        def fake(k):
            f=lab.fixture(k); r=Result(k,f.profile,True,True,True,f.output); lab.results[k]=r; return r
        def step():
            if a.pending is not None: root.after_cancel(a.pending); a.pending=None
            a.tick()
        def visible(w):
            return (w.winfo_ismapped() and w.winfo_height()>=w.winfo_reqheight() and w.winfo_width()>=w.winfo_reqwidth() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() and w.winfo_rootx()+w.winfo_width()<=root.winfo_rootx()+root.winfo_width())
        try:
            with patch.object(lab,'run',side_effect=fake):
                a.show('Qualification'); a.start(lab.ids())
                while a.busy: step()
                check(float(a.progress['value'])==900 and len(lab.results)==900,'first full simulated run completed')
                a.start(lab.ids()); check(float(a.progress['value'])==0 and float(a.progress['maximum'])==900,'BUG-001 reset on repeated suite')
                for _ in range(4):step()
                check(float(a.progress['value'])==48 and '48 / 900' in a.current.cget('text') and '900 / 900' in a.summary.cget('text'),'BUG-001 48/900 current and 900/900 cumulative separated')
                a.cancel(); status=a.batch_status.cget('text'); a.show('Settings'); a.show('Qualification')
                check(a.batch_status.cget('text')==status and 'Stopped by user' in status and float(a.progress['value'])==48,'BUG-003 cancellation retained after navigation')
                a.start(lab.ids('G20')); check(float(a.progress['maximum'])==300 and float(a.progress['value'])==0,'profile run has correct denominator')
                while a.busy:step()
                status=a.batch_status.cget('text'); a.show('About'); a.show('Qualification')
                check(a.batch_status.cget('text')==status and 'Completed' in status and float(a.progress['value'])==300,'BUG-003 completion retained after navigation')
                with patch.object(lab,'run',side_effect=RuntimeError('simulated test failure')):
                    a.start(lab.ids('G12'));step();status=a.batch_status.cget('text');a.show('Evidence');a.show('Qualification')
                    check('ERROR' in status and a.batch_status.cget('text')==status and not a.busy,'error status retained; controls unlocked')
            for size in ('1000x770','900x600','1160x790'):
                root.geometry(size);a.show('Settings');a.scale.set('Large');a.apply_scale();a.show('Fixtures');root.update()
                check(visible(a.verify_button),f'BUG-002 verification button fully visible at {size} Large')
                a.scroll.yview_moveto(1);root.update();check(visible(a.verify_button),f'fixed action remains visible after scrolling {size}')
                a.show('Qualification');root.update();check(all(visible(w) for w in (a.run_all,a.run_profile,a.stop,a.export_button)),f'qualification actions visible at {size}')
            a.show('Settings');a.wrap.set(False);a.persist_preferences();check(load(prefs)=={'scale':'Large','wrap':False},'only display preferences persisted')
            a.show('About');root.update();check(a.page=='About','About navigation')
        finally:root.destroy()
        r=tk.Tk(); b=App(r,Lab(),prefs);r.update()
        try:check(b.scale.get()=='Large' and b.base.cget('size')==13 and not b.wrap.get() and len(b.lab.results)==0,'restart restores preferences but not test results')
        finally:r.destroy()
        prefs.write_text('{bad',encoding='utf-8');check(load(prefs)=={'scale':'Standard','wrap':True},'invalid preferences recover safely')
if __name__=='__main__':run()
