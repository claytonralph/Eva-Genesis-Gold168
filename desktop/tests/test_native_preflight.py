import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.native_preflight import check_version, check_filesystem

class PreflightTests(unittest.TestCase):
    def test_pinned_versions(self):
        for version in ('51.0.1',):
            check_version(version)
        for version in ('43.0.0','46.0.4','48.0.1','51.0.0','51.0.1.post1','51.0.2','51.0.1rc1','invalid'):
            with self.subTest(version=version), self.assertRaises(ValueError):
                check_version(version)
    def test_filesystem_and_cleanup(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            check_filesystem(root)
            self.assertEqual(list(root.iterdir()), [])
    def test_unsupported_hardlinks_fail_closed(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            with patch('scripts.native_preflight.os.link', side_effect=OSError('unsupported')):
                with self.assertRaises(OSError): check_filesystem(root)
            self.assertEqual(list(root.iterdir()), [])
