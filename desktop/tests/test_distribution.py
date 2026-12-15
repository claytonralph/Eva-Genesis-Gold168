import json, tempfile, unittest
from pathlib import Path
from scripts.bundle_gate import gate, snapshot, write_manifest, load_manifest, validate_report, REQUIRED_GUI_CHECKS
class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name);self.bundle=self.base/'bundle';self.bundle.mkdir()
        for n in ('handover/reference/lab168.py','handover/evidence/foundation/gold168_kats.json'):
            p=self.bundle/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(n)
        self.manifest=self.base/'manifest';self.entries=write_manifest(self.bundle,self.manifest);self.report=self.base/'report.json'
        rows=[dict(id=f'{p}-{i:03}',profile=p,forward=True,inverse=True,expansion=True,passed=True) for p in ('G12','G20','G24') for i in range(1,301)]
        self.q=dict(schema='gold168.local-gui-qualification.v1',status='PASS',packaged=True,checks=[{'name':n,'pass':True} for n in REQUIRED_GUI_CHECKS],fixture_results=dict(schema='gold168.fixture-results.v1',total_fixtures=900,completed=900,passed=900,failed=0,results=rows,reference_sha256=self.entries['handover/reference/lab168.py'],corpus_sha256=self.entries['handover/evidence/foundation/gold168_kats.json']))
    def run_gate(self):
        self.report.write_text(json.dumps(self.q));return gate(self.bundle,self.manifest,self.report,'pyinstaller')
    def test_pass(self):self.assertEqual(self.run_gate()['status'],'PASS')
    def test_changed_bundle(self):
        (self.bundle/'extra').write_text('new')
        with self.assertRaises(ValueError):self.run_gate()
    def test_changed_bytes(self):
        (self.bundle/'handover/reference/lab168.py').write_text('different')
        with self.assertRaises(ValueError):self.run_gate()
    def test_duplicate_result(self):
        self.q['fixture_results']['results'][0]=self.q['fixture_results']['results'][1]
        with self.assertRaises(ValueError):self.run_gate()
    def test_bad_reference(self):
        self.q['fixture_results']['reference_sha256']='0'*64
        with self.assertRaises(ValueError):self.run_gate()
    def test_failed_check(self):
        self.q['checks'][0]['pass']=False
        with self.assertRaises(ValueError):self.run_gate()
    def test_wrong_kind(self):
        self.q['packaged']=False
        with self.assertRaises(ValueError):self.run_gate()
    def test_failed_fixture(self):
        self.q['fixture_results']['results'][0]['inverse']=False
        with self.assertRaises(ValueError):self.run_gate()
    def test_manifest_duplicate(self):
        self.manifest.write_text(self.manifest.read_text()*2)
        with self.assertRaises(ValueError):load_manifest(self.manifest)
    def test_manifest_not_in_bundle(self):
        with self.assertRaises(ValueError):write_manifest(self.bundle,self.bundle/'manifest')
if __name__=='__main__':unittest.main()
