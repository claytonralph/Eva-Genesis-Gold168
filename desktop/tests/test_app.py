import json, unittest
from unittest.mock import patch
from app.model import Lab, PROFILES, EVIDENCE, evidence_text, verify_handover, MANIFEST_COUNT
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.lab=Lab()
    def test_manifest(self): self.assertEqual(len(verify_handover()),MANIFEST_COUNT)
    def test_profiles(self):
        self.assertEqual(len(self.lab.ids()),900)
        for p in PROFILES:self.assertEqual(len(self.lab.ids(p)),300)
        with self.assertRaises(ValueError):self.lab.ids('G16')
    def test_all_fixtures(self):
        for k in self.lab.ids():
            with self.subTest(k=k):self.assertTrue(self.lab.run(k).passed)
    def test_unknown_fixture(self):
        for x in ('G16-001','anything','G12-301','../spec.json'):
            with self.assertRaises(KeyError):self.lab.run(x)
    def test_readonly(self):
        f=self.lab.fixture('G12-001')
        with self.assertRaises(AttributeError):f.key='x'
    def test_export(self):
        l=Lab(); a,b=l.ids()[:2]; l.run(b);l.run(a); x=l.export(); l.run(a);self.assertEqual(x,l.export()); d=json.loads(x); self.assertEqual(d['passed'],2); self.assertEqual(d['completed'],2); self.assertEqual([r['id'] for r in d['results']],[a,b]); self.assertNotIn('key',d['results'][0]);self.assertNotIn('output',d['results'][0]);self.assertNotIn('input',d['results'][0])
    def test_failure_visible(self):
        l=Lab()
        with patch.object(l._ref,'encrypt_block',return_value=b'\x00'*21):r=l.run('G12-001')
        self.assertFalse(r.passed);self.assertFalse(r.forward);self.assertEqual(json.loads(l.export())['failed'],1)
    def test_evidence(self):
        for k in EVIDENCE:self.assertGreater(len(evidence_text(k)),100)
        with self.assertRaises(KeyError):evidence_text('../etc/passwd')
    def test_manifest_tamper(self):
        with patch('app.model.MANIFEST_SHA','0'*64):
            with self.assertRaises(ValueError):Lab()
if __name__=='__main__':unittest.main()
