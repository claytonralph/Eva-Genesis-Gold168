import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from scripts.bundle_gate import REQUIRED_GUI_CHECKS, snapshot as strict_snapshot
from scripts.native_preflight import check_posix_symlinks
from scripts.posix_bundle import check, pack, snapshot, verify_archive, write_manifest


@unittest.skipUnless(os.name == 'posix', 'POSIX bundle links and modes')
class PosixBundleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.base = Path(temp.name); self.root = self.base/'bundle'; self.root.mkdir()
        for name in ('handover/reference/lab168.py', 'handover/evidence/foundation/gold168_kats.json'):
            p = self.root/name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(name)
        self.exe = self.root/'GOLD168'; self.exe.write_text('#!/bin/sh\nprintf "relocated-ok\\n"\n'); self.exe.chmod(0o755)
        self.lib = self.root/'_internal'; self.lib.mkdir(); (self.lib/'module.so').write_bytes(b'fixture library')
        (self.lib/'module-alias.so').symlink_to('module.so')
        (self.root/'alias').symlink_to('_internal', target_is_directory=True)
        (self.lib/'nested').mkdir(); (self.lib/'nested'/'link').symlink_to('../module-alias.so')
        self.manifest = self.base/'manifest.json'; self.report = self.base/'report.json'
        self.archive = self.base/'portable.tar.gz'; self.receipt = self.base/'receipt.json'
        self.entries = write_manifest(self.root,self.manifest)
        rows = [dict(id=f'{p}-{i:03}', profile=p, forward=True, inverse=True, expansion=True, passed=True) for p in ('G12','G20','G24') for i in range(1,301)]
        self.q = dict(schema='gold168.local-gui-qualification.v1', status='PASS', packaged=True, checks=[{'name':n,'pass':True} for n in REQUIRED_GUI_CHECKS], fixture_results=dict(schema='gold168.fixture-results.v1', total_fixtures=900, completed=900, passed=900, failed=0, results=rows, reference_sha256=self.entries['handover/reference/lab168.py']['sha256'], corpus_sha256=self.entries['handover/evidence/foundation/gold168_kats.json']['sha256']))
        self.report.write_text(json.dumps(self.q))
    def run_pack(self):
        return pack(self.root,self.manifest,self.report,self.archive,self.receipt)
    def test_roundtrip_relocated(self):
        self.assertEqual(self.run_pack()['symlinks'], 3)
        # Only the just-created, validated test archive is extracted.
        dest = self.base/'relocated'; dest.mkdir()
        with tarfile.open(self.archive,'r:gz') as t: t.extractall(dest, filter='data')
        extracted = dest/'GOLD168'
        self.assertEqual(snapshot(extracted),self.entries)
        self.assertEqual(check(extracted,self.manifest,self.report),self.entries)
        verify_archive(self.archive,self.entries)
        self.assertEqual(subprocess.check_output([str(extracted/'GOLD168')],text=True).strip(),'relocated-ok')
        self.assertEqual((extracted/'alias/nested/link').read_bytes(),b'fixture library')
    def test_hardlinked_regular_files(self):
        os.link(self.lib/'module.so',self.lib/'hardcopy.so')
        self.manifest.unlink(); self.entries = write_manifest(self.root,self.manifest)
        self.run_pack()
        with tarfile.open(self.archive,'r:gz') as t:
            self.assertTrue(t.getmember('GOLD168/_internal/hardcopy.so').isfile())
    def test_old_gate_still_rejects_links(self):
        with self.assertRaises(ValueError): strict_snapshot(self.root)
    def test_external_link(self):
        (self.root/'bad').symlink_to('../manifest.json')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_absolute_link_even_internal(self):
        (self.root/'bad').symlink_to(self.exe)
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_broken_link(self):
        (self.root/'bad').symlink_to('missing')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_link_cycle(self):
        (self.root/'a').symlink_to('b'); (self.root/'b').symlink_to('a')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_recursive_directory(self):
        (self.lib/'bad').symlink_to('..')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_special_file(self):
        os.mkfifo(self.root/'fifo')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_privileged_mode(self):
        self.exe.chmod(0o4755)
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_modified_bytes_or_mode_or_link(self):
        self.exe.chmod(0o644)
        with self.assertRaises(ValueError): self.run_pack()
        self.exe.chmod(0o755)
        self.exe.write_text('different')
        with self.assertRaises(ValueError): self.run_pack()
        self.exe.write_text('#!/bin/sh\nprintf "relocated-ok\\n"\n')
        link = self.root/'alias'; link.unlink(); link.symlink_to('handover')
        with self.assertRaises(ValueError): self.run_pack()
        self.assertFalse(self.archive.exists())
    def test_false_qualification(self):
        self.q['checks'][0]['pass'] = False; self.report.write_text(json.dumps(self.q))
        with self.assertRaises(ValueError): self.run_pack()
        self.assertFalse(self.archive.exists())
    def test_archive_membership_and_mode(self):
        self.run_pack()
        wrong = self.base/'wrong.tar.gz'
        with tarfile.open(self.archive,'r:gz') as original, tarfile.open(wrong,'w:gz') as out:
            for m in original:
                if m.name == 'GOLD168/GOLD168': m.mode = 0o644
                out.addfile(m,original.extractfile(m) if m.isfile() else None)
        with self.assertRaises(ValueError): verify_archive(wrong,self.entries)
    def test_preflight_filesystem(self):
        check_posix_symlinks(self.base)
    def test_link_chain_traversal_escape(self):
        outside=self.base/'outside'; outside.mkdir(); (outside/'return').symlink_to(self.root/'_internal')
        (self.root/'escape').symlink_to('../outside/return')
        with self.assertRaises(ValueError): snapshot(self.root)
    def test_archive_does_not_replace_outputs(self):
        self.archive.write_bytes(b'prior archive')
        with self.assertRaises(ValueError): self.run_pack()
        self.assertEqual(self.archive.read_bytes(),b'prior archive')

    def test_unix_workflow_uses_relocated_gate(self):
        root = Path(__file__).resolve().parents[1]
        text = (root/'packaging/unix/BUILD-PORTABLE.sh').read_text()
        self.assertIn('scripts/posix_bundle.py pack',text)
        self.assertIn('scripts/posix_bundle.py verify "$relocated"',text)
        self.assertIn('tar -xzpf',text)
        self.assertNotIn('scripts/archive_portable.py',text)

    @unittest.skipUnless(shutil.which('tar'), 'native tar is unavailable')
    def test_native_tar_relocation(self):
        self.run_pack()
        dest = self.base/'native-relocated'; dest.mkdir()
        subprocess.run(['tar','-xzpf',str(self.archive),'-C',str(dest)],check=True)
        self.assertEqual(check(dest/'GOLD168', self.manifest, self.report),self.entries)
        self.assertEqual(subprocess.check_output([str(dest/'GOLD168/GOLD168')],text=True).strip(),'relocated-ok')
