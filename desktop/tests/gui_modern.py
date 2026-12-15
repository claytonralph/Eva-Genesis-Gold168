"""Real Tk presentation checks; fixed public fixture data only."""
import argparse
import tempfile
from pathlib import Path
import tkinter as tk
from app.model import Lab, ROOT
from app.ui import App
from app.output_paths import new_output_dir
from tests.gui_polish import visible
from tests.gui_regression import check


def main(output=None):
    with tempfile.TemporaryDirectory() as temp:
        root=tk.Tk(); app=App(root,Lab(),Path(temp)/'prefs.json'); root.update()
        def shot(name):
            if output is None: return
            from PIL import ImageGrab
            root.update(); x,y=root.winfo_rootx(),root.winfo_rooty()
            ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height())).save(output/name)
        try:
            check(all(b.cget('image') for b in app.nav.values()),'all five navigation icons loaded')
            check(app.brand.cget('image') in tuple(str(x) for x in app.brand_images.values()),'official emblem loaded')
            for p in ('G12','G20','G24'):
                app.profile_tabs[p].invoke();root.update()
                check(app.profile.get()==p and app.fixture_id.get()==app.lab.ids(p)[0],p+' tab selects correct frozen fixture list')
                check(app.profile_tabs[p].cget('style')=='ProfileActive.TButton' and sum(b.cget('style')=='ProfileActive.TButton' for b in app.profile_tabs.values())==1,p+' active tab exclusive')
            app.verify_button.invoke();root.update();check('PASS' in app.fixture_status.cget('text') and visible(app.fixture_status,root),'verified result fixed and visible')
            shot('fixtures-desktop.png')
            for size in ('900x600','1000x770','1160x790'):
                root.geometry(size);app.scale.set('Large');app.apply_scale();app.show('Fixtures');root.update()
                check(all(visible(b,root) for b in app.profile_tabs.values()) and visible(app.fixture_combo,root),size+' Large: profile controls visible')
                app.scroll.yview_moveto(1);root.update();check(visible(app.fixture_status,root) and visible(app.verify_button,root),size+' Large: result and verification fixed while scrolling')
                if size=='900x600':shot('fixtures-compact-large.png')
                app.show('Qualification');root.update();check(all(visible(b,root) for b in (app.run_all,app.run_profile,app.stop,app.export_button)),size+' Large: suite controls visible')
                check(visible(app.nav['About'],root),size+' Large: complete navigation visible')
            app.scale.set('Standard');app.apply_scale();root.geometry('1160x790');app.show('About');root.update();shot('about-desktop.png')
            app.show('Settings');root.update();shot('settings-desktop.png')
            app.show('Evidence');root.update();check(app.doc.cget('state')=='disabled','evidence remains read only');shot('evidence-desktop.png')
        finally:root.destroy()
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args(); main(new_output_dir(args.output,ROOT) if args.output else None)
