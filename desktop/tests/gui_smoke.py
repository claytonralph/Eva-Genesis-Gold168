import tkinter as tk, tempfile, json, time, argparse
from pathlib import Path
from unittest.mock import patch
from app.model import Lab,EVIDENCE,ROOT
from app.output_paths import new_output_dir
from app.ui import App
parser=argparse.ArgumentParser(description='GUI smoke test; output outside source tree')
parser.add_argument('--output',type=Path,help='New output directory; default is a new temporary directory')
args=parser.parse_args()
output=new_output_dir(args.output,ROOT) if args.output else Path(tempfile.mkdtemp(prefix='gold168-smoke-'))
print('OUTPUT',output,flush=True)
prefs=tempfile.TemporaryDirectory(); r=tk.Tk(); lab=Lab(); a=App(r,lab,Path(prefs.name)/'prefs.json'); r.update();
def check(cond,msg):
    if not cond:raise RuntimeError(msg)
    print('PASS',msg,flush=True)
def shot(name):
    # Optional screenshot capture, only in the qualification environment.
    try:
        from PIL import ImageGrab
        r.update(); ImageGrab.grab(bbox=(r.winfo_rootx(),r.winfo_rooty(),r.winfo_rootx()+r.winfo_width(),r.winfo_rooty()+r.winfo_height())).save(output/name)
    except ImportError:pass
try:
    check(a.page=='Fixtures','startup and fixture page')
    for p in ('G12','G20','G24'):
        a.profile.set(p); a.select_profile();a.run_selected();check(lab.results[a.fixture_id.get()].passed,p+' selected verification')
    check(all(str(w.cget('state'))=='readonly' for w in a.fixture_card.winfo_children() if isinstance(w,tk.Entry)),'all fixture fields read-only');shot('fixtures-linux.png')
    a.show('Qualification');a.start(lab.ids());r.update();a.cancel();check(not a.busy,'cancel suite');
    a.start(lab.ids()); end=time.monotonic()+60
    while a.busy and time.monotonic()<end:r.update();time.sleep(.001)
    check(not a.busy and len(lab.results)==900 and all(x.passed for x in lab.results.values()),'GUI full suite 900/900');shot('qualification-linux.png')
    with tempfile.TemporaryDirectory() as t:
        out=Path(t)/'out.json'
        with patch('app.ui.filedialog.asksaveasfilename',return_value=str(out)):a.export()
        check(json.loads(out.read_text())['passed']==900,'GUI metadata export')
    a.show('Evidence')
    for k in EVIDENCE:a.evidence_choice.set(k);a.render_evidence();check(str(a.doc.cget('state'))=='disabled' and len(a.doc.get('1.0','end'))>100,'evidence '+k)
    a.evidence_choice.set('Formal proofs');a.render_evidence();shot('evidence-linux.png')
    a.show('Settings');a.scale.set('Large');a.apply_scale();check(a.base.cget('size')==13,'large text setting');a.wrap.set(False);a.show('Evidence');check(a.doc.cget('wrap')=='none','wrap setting');a.show('Settings');shot('settings-linux.png')
    (output/'gui-results.json').write_text(lab.export(),encoding='utf-8')
finally:r.destroy();prefs.cleanup()
