import base64,csv,hashlib,io,tempfile,unittest,zipfile
from pathlib import Path
from scripts.wheel_provenance import parse_record,compare_wheel,sha,regular,check_bytes

def make_record(payload):
    out=io.StringIO();w=csv.writer(out)
    for name,data in payload.items():
        w.writerow([name,'sha256='+base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('='),len(data)])
    w.writerow(['demo-1.dist-info/RECORD','',''])
    return out.getvalue()

class WheelProvenanceTests(unittest.TestCase):
    def test_hash_and_size(self):
        rows=parse_record(make_record({'demo/__init__.py':b'pass'}))
        check_bytes('demo/__init__.py',b'pass',rows['demo/__init__.py'])
        with self.assertRaises(ValueError): check_bytes('demo/__init__.py',b'fail',rows['demo/__init__.py'])
    def test_unsafe_duplicate_unhashed(self):
        for text in ('../other,,\n','x,,\n','x.pyc,,\nx.pyc,,\n','x.pyc,,x\n','C:/x.pyc,,\n'):
            with self.subTest(text=text),self.assertRaises(ValueError): parse_record(text)
    def test_pinned_archive_matching_and_rejection(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'installed';root.mkdir();wheel=Path(t)/'demo.whl'
            payload={'demo/__init__.py':b'pass','demo-1.dist-info/METADATA':b'Name: demo\nVersion: 1\n'}
            record=make_record(payload).encode();files={**payload,'demo-1.dist-info/RECORD':record}
            with zipfile.ZipFile(wheel,'w') as z:
                for name,data in files.items(): z.writestr(name,data)
            for name,data in files.items():
                p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
            receipt={'files':{n:sha(root/n) for n in files}}
            pin=sha(wheel)
            self.assertEqual(compare_wheel(wheel,pin,root,receipt)['matched_payload_files'],2)
            with self.assertRaises(ValueError): compare_wheel(wheel,'0'*64,root,receipt)
            extra={'files':{**receipt['files'],'demo/extra.py':'x'}}
            with self.assertRaises(ValueError): compare_wheel(wheel,pin,root,extra)
            (root/'demo/__init__.py').write_bytes(b'fail')
            with self.assertRaises(ValueError): compare_wheel(wheel,pin,root,receipt)
    def test_missing_payload(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): regular(Path(t),'missing')
    def test_interpreter_is_forwarded(self):
        root=Path(__file__).resolve().parents[1]
        windows=root/'packaging/windows'
        complete=(windows/'BUILD-COMPLETE.ps1').read_text()
        self.assertEqual(complete.count('-PythonExecutable $PythonExecutable'),2)
        for name in ('BUILD-WINDOWS.ps1','BUILD-INSTALLER.ps1'):
            text=(windows/name).read_text()
            self.assertEqual(text.count('& py -3'),1)
            self.assertIn('& $PythonExecutable -B',text)
        unix=(root/'packaging/unix/BUILD-PORTABLE.sh').read_text()
        self.assertIn('GOLD168_PYTHON',unix)
        self.assertNotIn('python3 -B',unix)
