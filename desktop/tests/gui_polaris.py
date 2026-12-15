"""Real Tk error path and explicit field mapping regressions."""
import tkinter as tk,tempfile
from pathlib import Path
from unittest.mock import patch
from app.model import Lab, evidence_text, verify_handover
from app.ui import App
from tests.gui_regression import check

def run():
    before=verify_handover()
    with tempfile.TemporaryDirectory() as t:
        root=tk.Tk();lab=Lab();a=App(root,lab,Path(t)/'prefs.json');root.update()
        try:
            a.fields=dict(reversed(list(a.fields.items())));a.render_fixture();f=lab.fixture(a.fixture_id.get())
            for label,value in [('Test key (32 bytes)',f.key),('Recorded input (21 bytes)',f.input),('Expected output (21 bytes)',f.output),('Expanded-key SHA-256',f.expanded_key_sha256)]:check(a.fields[label].get()==value,'explicit mapping '+label)
            with patch('app.ui.evidence_text',side_effect=OSError('injected read failure')):
                a.show('Evidence');check(a.doc.cget('state')=='disabled','initial load failure read-only');check('injected read failure' in a.doc.get('1.0','end'),'initial failure message')
            a.render_evidence();check(a.doc.get('1.0','end-1c')==evidence_text(a.evidence_choice.get()),'recovery restores original text')
            with patch('app.ui.evidence_text',side_effect=UnicodeError('injected decode failure')):
                a.render_evidence();check(a.doc.cget('state')=='disabled','later failure read-only');check('injected decode failure' in a.doc.get('1.0','end'),'later failure message')
            a.render_evidence();check(a.doc.cget('state')=='disabled','successful recovery read-only')
            a.show('Qualification');check(a.metric['Session coverage'].cget('text')=='0/900','derived coverage total')
        finally:root.destroy()
        root=tk.Tk();a=App(root,Lab(),Path(t)/'prefs.json');root.update();check(a.page=='Fixtures','application restarts');root.destroy()
    check(verify_handover()==before,'frozen membership and hashes unchanged')
if __name__=='__main__':run()
