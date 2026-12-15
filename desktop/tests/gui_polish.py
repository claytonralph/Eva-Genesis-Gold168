"""New UI checks: actual Tk, exact source evidence, official mark and simulated scaling."""
import tkinter as tk
import tempfile
from pathlib import Path
from app.model import Lab, EVIDENCE, evidence_text
from app.ui import App
from tests.gui_regression import check

def visible(w,root):
    return w.winfo_ismapped() and w.winfo_height()>=w.winfo_reqheight() and w.winfo_width()>=w.winfo_reqwidth() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height() and w.winfo_rootx()+w.winfo_width()<=root.winfo_rootx()+root.winfo_width()

def main():
    with tempfile.TemporaryDirectory() as t:
        r=tk.Tk(); a=App(r,Lab(),Path(t)/'prefs.json'); r.update()
        try:
            check(a.brand.cget('image') in tuple(str(x) for x in a.brand_images.values()),'official mark used by sidebar')
            a.show('Evidence'); r.update()
            for name in EVIDENCE:
                a.evidence_choice.set(name); a.render_evidence(); check(a.doc.get('1.0','end-1c')==evidence_text(name),'evidence text preserved: '+name)
            a.evidence_choice.set('Frozen specification'); a.render_evidence(); a.search.set('profile'); a.find_evidence(); check(bool(a.doc.tag_ranges('match')),'search locates case-insensitive literal')
            first=a.search_cursor; a.find_evidence(); check(first!=a.search_cursor,'find next advances')
            a.search.set('zzzz-no-such-token-123');a.find_evidence(); check('No matching' in a.search_status.cget('text') and not a.doc.tag_ranges('match'),'search missing term clears match')
            a.clear_find();check(not a.search.get() and a.search_cursor=='1.0','clear search resets cursor')
            a.show('Fixtures'); r.geometry('900x600');r.update(); check(a.brand_size==64,'compact logo at laptop window height')
            a.show('Qualification');r.update();check(a.percent.cget('text')=='0%' and a.metric['Session coverage'].cget('text')=='0/900','dashboard empty state')
            # Simulated Tk point scaling (not native Windows DPI qualification).
            base=float(r.tk.call('tk','scaling'))
            for factor,size in ((1.25,'1160x790'),(1.5,'1400x950')):
                r.tk.call('tk','scaling',base*factor); r.geometry(size); a.show('Settings');a.scale.set('Large');a.apply_scale();a.show('Fixtures');r.update(); check(visible(a.verify_button,r),f'simulated {factor:.0%} scaling verify action visible at {size}'); a.show('Qualification');r.update();check(all(visible(w,r) for w in (a.run_all,a.run_profile,a.stop,a.export_button)),f'simulated {factor:.0%} scaling qualification controls visible at {size}'); check(all(visible(w,r) for w in a.nav.values()),f'simulated {factor:.0%} scaling navigation visible')
            r.geometry('900x600');r.update();a.apply_scale();r.update()
            check(all(visible(w,r) for w in a.nav.values()),'high scaling compact window navigation visible')
            check(a.base.cget('size')==13,'compact navigation retains selected Large font')
            r.tk.call('tk','scaling',base);r.geometry('1160x790');a.apply_scale();r.update()
            check(all(visible(w,r) for w in a.nav.values()),'navigation visible after restoring normal scaling')
        finally:r.destroy()
if __name__=='__main__':main()
