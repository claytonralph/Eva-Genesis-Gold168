import tempfile
import unittest
from pathlib import Path
from scripts.qualify_native_source import suite_commands

ROOT = Path(__file__).resolve().parents[1]

class NativeWorkflowTests(unittest.TestCase):
    def test_all_gui_suites_included(self):
        cmds = dict(suite_commands(ROOT, Path('/external')))
        self.assertEqual(set(cmds), {'unit'} | {p.stem for p in (ROOT/'tests').glob('gui_*.py')})
        self.assertIn('tests.gui_review_followup', cmds['gui_review_followup'])
        self.assertIn('--output', cmds['gui_smoke'])
    def test_discovery_requires_latest_suites(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root/'tests').mkdir()
            (root/'tests/gui_smoke.py').touch()
            with self.assertRaises(ValueError): suite_commands(root, root/'out')
    def test_both_native_builds_use_shared_runner(self):
        for rel in ('packaging/windows/BUILD-WINDOWS.ps1', 'packaging/unix/BUILD-PORTABLE.sh'):
            self.assertIn('scripts/qualify_native_source.py', (ROOT/rel).read_text())

    def test_pyinstaller_data_sources_are_absolute(self):
        # PyInstaller interprets relative data sources from the generated spec directory.
        windows = (ROOT/'packaging/windows/BUILD-WINDOWS.ps1').read_text()
        unix = (ROOT/'packaging/unix/BUILD-PORTABLE.sh').read_text()
        for name in ('handover', 'assets'):
            self.assertIn("(Join-Path $root '" + name + "') + ';" + name + "'", windows)
            self.assertIn('"$root/' + name + ':' + name + '"', unix)
        self.assertIn("(Join-Path $root 'assets/gold168.ico')", windows)
        self.assertIn("--specpath $out (Join-Path $root 'main.py')", windows)
        self.assertIn('--specpath "$out" "$root/main.py"', unix)
