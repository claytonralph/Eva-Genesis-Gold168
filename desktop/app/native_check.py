"""Opt-in packaged GUI qualification. Fixed public fixtures and temporary generated file roundtrip."""
import json
import platform
import sys
import tempfile
import time
from pathlib import Path
import tkinter as tk
from .model import ROOT, Lab, EVIDENCE, evidence_text, MANIFEST_COUNT
from .ui import App, enable_windows_dpi


def qualify(path):
    target = Path(path).resolve()
    protected = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else ROOT.resolve()
    if target.suffix.lower() != '.json' or target == protected or protected in target.parents:
        raise ValueError('Qualification report must be a new JSON file outside the application directory')
    enable_windows_dpi()
    report = {'schema': 'gold168.local-gui-qualification.v1', 'platform': platform.platform(),
              'python': platform.python_version(), 'packaged': bool(getattr(sys, 'frozen', False)),
              'checks': [], 'status': 'FAIL', 'scope': 'fixed fixture GUI qualification and generated-file roundtrip; not security certification'}
    if not report['packaged'] and Path(sys.executable).resolve().parent.parent == ROOT.parent / 'runtime':
        report['runtime_kind'] = 'bundled-cpython'
        protected = ROOT.parent.resolve()
        if protected == target or protected in target.parents:
            raise ValueError('Qualification report must be outside the runtime bundle')
    else:
        report['runtime_kind'] = 'pyinstaller' if report['packaged'] else 'source'
    start = time.monotonic()
    # Exclusive creation: never overwrite an existing user file.
    with target.open('x', encoding='utf-8') as out, tempfile.TemporaryDirectory() as tmp:
        root = None
        def check(ok, name):
            report['checks'].append({'name': name, 'pass': bool(ok)})
            if not ok: raise AssertionError(name)
        try:
            root = tk.Tk(); lab = Lab(); app = App(root, lab, Path(tmp)/'preferences.json'); root.update()
            report['tk'] = str(root.tk.call('info', 'patchlevel')); report['tk_scaling'] = float(root.tk.call('tk','scaling'))
            check(len(lab.entries)==MANIFEST_COUNT, 'frozen handover manifest')
            check(app.brand.cget('image') != '', 'official brand image loaded')
            for p in ('G12','G20','G24'):
                app.profile.set(p); app.select_profile(); app.run_selected()
                check(lab.results[app.fixture_id.get()].passed, p+' selected fixture')
            app.show('Qualification'); app.start(lab.ids())
            deadline = time.monotonic()+120
            while app.busy and time.monotonic()<deadline:
                root.update(); time.sleep(.001)
            check(not app.busy and len(lab.results)==900 and all(r.passed for r in lab.results.values()), 'all 900 real fixtures through GUI')
            report['fixture_results'] = json.loads(lab.export())
            app.start(lab.ids()); check(float(app.progress['value'])==0,'repeat progress resets')
            root.after_cancel(app.pending); app.pending=None; app.tick(); app.cancel(); status=app.run_status
            app.show('Settings'); app.show('Qualification'); check(app.run_status==status and len(app.batch)==12 and float(app.progress['value'])==12,'cancel and navigation retain current run')
            app.show('Evidence')
            for name in EVIDENCE:
                app.evidence_choice.set(name); app.render_evidence()
                check(app.doc.get('1.0','end-1c')==evidence_text(name),'original evidence: '+name)
            app.evidence_choice.set('Frozen specification'); app.render_evidence(); app.search.set('GOLD168'); app.find_evidence(); check(bool(app.doc.tag_ranges('match')),'evidence search')
            app.show('Settings'); app.scale.set('Large'); app.apply_scale(); root.geometry('900x600'); app.show('Fixtures'); root.update()
            check(app.verify_button.winfo_ismapped() and app.verify_button.winfo_height()>=app.verify_button.winfo_reqheight() and app.verify_button.winfo_width()>=app.verify_button.winfo_reqwidth(),'large text verification action visible')
            app.show('About'); root.update(); check(app.page=='About','About navigation')
            from .file_vault import process, VaultError
            scratch=Path(tmp); plain=scratch/'native-file-input'; cipher=scratch/'native-file.g168'; restored=scratch/'native-file-restored'; password='generated native test password'
            plain.write_bytes(b'GOLD168 packaged file qualification\x00'*32768)
            process(plain,cipher,password); process(cipher,restored,password,decrypt=True)
            check(plain.read_bytes()==restored.read_bytes(),'packaged file encryption and decryption')
            try: process(cipher,scratch/'wrong-password-output','incorrect',decrypt=True)
            except VaultError: check(not (scratch/'wrong-password-output').exists(),'packaged file authentication rejection')
            else: raise AssertionError('wrong password accepted')
            report['status']='PASS' 
        except Exception as e:
            report['error']=f'{type(e).__name__}: {e}'
        finally:
            if root is not None:
                try: root.destroy()
                except tk.TclError: pass
            report['elapsed_seconds']=round(time.monotonic()-start,3)
            json.dump(report,out,indent=2,sort_keys=True); out.write('\n')
    return 0 if report['status']=='PASS' else 1
