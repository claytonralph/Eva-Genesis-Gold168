import copy, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from app.model import Lab, HANDOVER, validate_fixtures, historical_summary, verify_handover
from app.output_paths import external_new_path,new_output_dir
from main import require_python
from scripts.archive_portable import archive
class Polaris(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((HANDOVER/'evidence/foundation/gold168_kats.json').read_text())
    def test_invalid_shapes(self):
        for data in (None,{},'string',[None],[{}]):
            with self.subTest(data=data), self.assertRaisesRegex(ValueError,'Fixture'):validate_fixtures(data)
    def test_bad_metadata(self):
        for field,value in [('profile',[]),('profile','G16'),('key',None),('input',21),('output','z'*42),('expanded_key_sha256','A'*64),('key',' '*64)]:
            data=[dict(self.data[0],**{field:value})]
            with self.subTest(field=field,value=value),self.assertRaisesRegex(ValueError,'Fixture row 1'):validate_fixtures(data)
    def test_extra_field(self):
        with self.assertRaisesRegex(ValueError,'unexpected'):validate_fixtures([dict(self.data[0],other='x')])
    def test_wrong_counts(self):
        with self.assertRaisesRegex(ValueError,'counts'):validate_fixtures(self.data[:-1])
    def test_order_independent(self):
        rows=[dict(reversed(list(row.items()))) for row in self.data]
        self.assertEqual(validate_fixtures(rows),validate_fixtures(self.data))
    def test_dynamic_history(self):
        record={'native':{'gcc':{'comparisons':7}},'sanitizer_comparisons':3}
        with patch('app.model.json.loads',return_value=record):
            self.assertIn('7 native comparisons; 3 sanitizer comparisons',historical_summary())
    def test_version(self):
        with self.assertRaisesRegex(SystemExit,'3.11'):require_python((3,10))
        require_python((3,11));require_python((3,13))
    def test_restart_integrity(self):
        before=verify_handover(); lab=Lab();lab.run(lab.ids()[0]);self.assertEqual(Lab().entries,before);self.assertEqual(verify_handover(),before)
    def test_paths(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'source';root.mkdir(); out=Path(t)/'other'
            with self.assertRaises(ValueError):new_output_dir(root/'new',root)
            self.assertEqual(new_output_dir(out,root),out.resolve())
            with self.assertRaises(FileExistsError):external_new_path(out,root)
    def test_archive_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            b=Path(t)/'bundle';b.mkdir();(b/'a').write_text('a');out=Path(t)/'x.zip';out.write_text('preserve')
            with self.assertRaises(ValueError):archive(b,out)
            self.assertEqual(out.read_text(),'preserve')
            out.unlink();archive(b,out);self.assertTrue(out.is_file())
