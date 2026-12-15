"""Product features and official version label, exercised on real Tk."""
import csv, json, tempfile, tkinter as tk
from pathlib import Path
from unittest.mock import patch
from app.model import Lab, evidence_text, verify_handover
from app.ui import App
from tests.gui_regression import check
from tests.gui_polish import visible

def run():
    before=verify_handover()
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); root=tk.Tk(); lab=Lab(); app=App(root,lab,tmp/'prefs.json'); root.update()
        try:
            check(root.title()=='GOLD168  |  1.0 Prototype','official version title')
            check(app.prev_fixture.instate(['disabled']),'previous disabled at start')
            app.next_fixture.invoke(); check(app.fixture_id.get()=='G12-002','next selects second fixture')
            app.prev_fixture.invoke(); check(app.fixture_id.get()=='G12-001','previous selects first fixture')
            app.fixture_id.set('G12-300'); app.render_fixture(); check(app.next_fixture.instate(['disabled']),'next disabled at end')
            app.choose_profile('G24'); check(app.fixture_id.get()=='G24-001' and app.fixture_position.cget('text')=='1/300','profile resets browsing position')
            app.run_selected(); app.show('Qualification'); root.update()
            for ext in ('json','csv'):
                dest=tmp/f'results.{ext}'
                with patch('app.ui.filedialog.asksaveasfilename',return_value=str(dest)):app.export()
                if ext=='json': check(json.loads(dest.read_text())['application']=='GOLD168 1.0 Prototype','JSON official product label')
                else:
                    rows=list(csv.DictReader(dest.read_text().splitlines())); check(len(rows)==1 and rows[0]['id']=='G24-001' and rows[0]['passed']=='True' and rows[0]['corpus_sha256']==lab.corpus_sha,'CSV metadata matches verified result'); check('key' not in rows[0] and 'input' not in rows[0],'CSV does not expose raw fixture values')
            app.show('Evidence'); app.copy_evidence_button.invoke(); root.update(); check(root.clipboard_get()==evidence_text(app.evidence_choice.get()),'copy preserves original evidence')
            with patch('app.ui.evidence_text',side_effect=OSError('test')):
                app.render_evidence(); check(app.copy_evidence_button.instate(['disabled']),'copy disabled on load error')
            app.render_evidence(); check(not app.copy_evidence_button.instate(['disabled']),'copy reenabled after recovery')
            root.geometry('900x600'); app.scale.set('Large'); app.apply_scale(); app.show('Fixtures'); root.update(); check(all(visible(x,root) for x in (app.prev_fixture,app.next_fixture,app.verify_button)),'compact large text browsing controls visible')
        finally:root.destroy()
    check(before==verify_handover(),'frozen hashes unchanged')
if __name__=='__main__':run()
