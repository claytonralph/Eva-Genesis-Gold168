import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from app import preferences
class ReviewFollowupTests(unittest.TestCase):
    def test_relative_xdg_ignored(self):
        with patch.object(preferences.sys,'platform','linux'),patch.dict(os.environ,{'XDG_CONFIG_HOME':'relative'}):
            self.assertEqual(preferences.config_path(),Path.home()/'.config'/'VTM Labs'/'GOLD168'/'preferences.json')
    def test_absolute_xdg_honoured(self):
        with tempfile.TemporaryDirectory() as d,patch.object(preferences.sys,'platform','linux'),patch.dict(os.environ,{'XDG_CONFIG_HOME':d}):
            self.assertEqual(preferences.config_path(),Path(d)/'VTM Labs'/'GOLD168'/'preferences.json')
    def test_fsync_before_publish(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'prefs';preferences.save(p,'Standard',True)
            with patch('app.preferences.os.fsync',side_effect=OSError('injected fsync failure')):
                with self.assertRaises(OSError):preferences.save(p,'Large',False)
            self.assertEqual(preferences.load(p),{'scale':'Standard','wrap':True});self.assertEqual(list(Path(d).iterdir()),[p])
