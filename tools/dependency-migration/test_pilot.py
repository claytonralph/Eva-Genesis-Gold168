import pathlib,tempfile,unittest,sys
from unittest.mock import patch
import pilot
class PilotTests(unittest.TestCase):
    def test_exact_version(self):
        pilot.expect_version('51.0.1','51.0.1')
        for v in ['46.0.4','51.0.1rc1','51.0.2']:
            with self.assertRaises(ValueError): pilot.expect_version(v,'51.0.1')
    def test_fixture_sizes(self):
        for profile,n in pilot.CASES.items():
            self.assertEqual(len(pilot.data(profile)),n)
            self.assertEqual(pilot.data(profile),pilot.data(profile))
    def test_unknown_wheel(self):
        with tempfile.TemporaryDirectory() as name:
            p=pathlib.Path(name)/'unknown.whl'; p.write_bytes(b'wrong')
            with self.assertRaises(ValueError): pilot.check_wheel(p)
    def test_modified_wheel(self):
        with tempfile.TemporaryDirectory() as name:
            p=pathlib.Path(name)/next(iter(pilot.WHEELS)); p.write_bytes(b'wrong')
            with self.assertRaises(ValueError): pilot.check_wheel(p)
    def test_hash_success_logic(self):
        with tempfile.TemporaryDirectory() as name:
            p=pathlib.Path(name)/'fixture.whl'; p.write_bytes(b'public test')
            with patch.dict(pilot.WHEELS,{p.name:pilot.digest(p)},clear=True):
                self.assertEqual(pilot.check_wheel(p),pilot.digest(p))
    def test_candidate_does_not_accept_control(self):
        with patch('importlib.metadata.version',return_value='46.0.4'):
            with self.assertRaises(ValueError): pilot.prepare('.',pilot.CANDIDATE)
if __name__=='__main__': unittest.main()
