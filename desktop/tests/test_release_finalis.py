import re, threading, unittest
from pathlib import Path
from app.file_workspace import ProgressMailbox
from app.file_vault import MAX_SIZE, CHUNK, HEADER, WRAP_SIZE, _count
ROOT=Path(__file__).resolve().parents[1]
class ReleaseFinalisTests(unittest.TestCase):
    def test_installer_filename_matches_recipe(self):
        p=ROOT/'packaging/windows'
        name=re.search(r'^OutputBaseFilename=(.+)$',(p/'GOLD168.iss').read_text(),re.M).group(1).strip()
        script=(p/'BUILD-INSTALLER.ps1').read_text()
        self.assertIn("'"+name+".exe'",script)
        self.assertIn(name+".exe",(p/'BUILD-COMPLETE.ps1').read_text())
    def test_progress_coalesces_entire_format_limit(self):
        m=ProgressMailbox(); self.assertIsNone(m.take())
        for i in range(_count(MAX_SIZE)+1): m.update(i*CHUNK,MAX_SIZE)
        self.assertEqual(m.take(),(MAX_SIZE,MAX_SIZE)); self.assertIsNone(m.take())
    def test_progress_thread_safety(self):
        m=ProgressMailbox(); worker=threading.Thread(target=lambda:[m.update(i,10000) for i in range(10001)])
        worker.start(); last=-1
        while worker.is_alive():
            v=m.take()
            if v is not None: self.assertGreaterEqual(v[0],last); last=v[0]
        worker.join(); v=m.take()
        if v is not None: last=v[0]
        self.assertEqual(last,10000)
    def test_container_limit_arithmetic(self):
        self.assertEqual(_count(MAX_SIZE),32768)
        self.assertEqual(_count(0),1)
        self.assertEqual(HEADER.size+WRAP_SIZE+MAX_SIZE+16*_count(MAX_SIZE),34360262768)
