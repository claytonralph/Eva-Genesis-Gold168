import copy, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from app import model
from app.file_vault import _paths, VaultError
from scripts.bundle_gate import validate_report, REQUIRED_GUI_CHECKS
from scripts.verify_package import verify
from tests import test_distribution

class FullDebugTests(unittest.TestCase):
    def test_runtime_root_protected(self):
        with tempfile.TemporaryDirectory() as t:
            b=Path(t)/'bundle'; root=b/'app-source'; runtime=b/'runtime'; root.mkdir(parents=True); runtime.mkdir(); (runtime/'bin').mkdir()
            src=Path(t)/'source'; src.write_bytes(b'x')
            with patch.object(model,'ROOT',root),patch.object(model,'HANDOVER',root/'handover'),patch.object(model.sys,'executable',str(runtime/'bin/python3')):
                with self.assertRaises(VaultError):_paths(src,runtime/'new.g168')
                self.assertEqual(_paths(src,Path(t)/'new.g168')[1],(Path(t)/'new.g168').resolve())
    def test_separate_reference_root_protected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); ref=p/'reference'; ref.mkdir(); src=p/'input'; src.write_bytes(b'x')
            with patch.object(model,'HANDOVER',ref):
                with self.assertRaises(VaultError):_paths(src,ref/'extra.g168')
    @unittest.skipUnless(hasattr(os,'mkfifo'),'POSIX FIFO only')
    def test_nonregular_package_entry(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); (p/'SHA256SUMS.txt').write_text('');os.mkfifo(p/'fifo')
            with self.assertRaisesRegex(ValueError,'Non-regular'):verify(p)
    def test_gate_rejects_incomplete_duplicate_unnamed(self):
        base=test_distribution.GateTests(); base.setUp()
        try:
            for checks in ([{'pass':True}]*23+[{'name':n,'pass':True} for n in REQUIRED_GUI_CHECKS[-2:]],
                           [{'name':n,'pass':True} for n in REQUIRED_GUI_CHECKS[:-1]]+[{'name':REQUIRED_GUI_CHECKS[0],'pass':True}],
                           [{'name':n,'pass':True} for n in REQUIRED_GUI_CHECKS[:-1]]):
                report=copy.deepcopy(base.q); report['checks']=checks
                with self.assertRaises(ValueError):validate_report(report,'pyinstaller',base.entries)
            validate_report(base.q,'pyinstaller',base.entries)
        finally:base.doCleanups()
    def test_reference_load_does_not_set_global_bytecode_flag(self):
        with patch.object(model.sys,'dont_write_bytecode',False):
            model.Lab();self.assertFalse(model.sys.dont_write_bytecode)
        model.verify_handover()
if __name__=='__main__':unittest.main()
