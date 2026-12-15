"""Repack verified source with deterministic ZIP metadata on the same toolchain."""
import argparse, hashlib, pathlib, sys, zipfile, zlib, platform
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from app.output_paths import external_new_path
from scripts.verify_package import verify

def build(output):
    out=external_new_path(output,ROOT)
    entries=verify(ROOT)
    if out.suffix.lower()!='.zip': raise ValueError('Output must be a ZIP file')
    if not out.parent.is_dir(): raise ValueError('Output parent must exist')
    created=False
    try:
        with out.open('xb') as stream:
            created=True
            with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
                for n in sorted([*entries,'SHA256SUMS.txt']):
                    data=(ROOT/n).read_bytes()
                    if n in entries and hashlib.sha256(data).hexdigest()!=entries[n]:raise ValueError('Hash mismatch: '+n)
                    info=zipfile.ZipInfo('GOLD168-1.0-PROTOTYPE/'+n,date_time=(2026,12,12,0,0,0));info.create_system=3;info.external_attr=(0o100755 if n.endswith('.sh') else 0o100644)<<16
                    z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        with zipfile.ZipFile(out) as z:
            if z.testzip() is not None: raise ValueError('ZIP CRC validation failed')
            for n,h in entries.items():
                if hashlib.sha256(z.read('GOLD168-1.0-PROTOTYPE/'+n)).hexdigest()!=h:raise ValueError('Archive mismatch: '+n)
    except Exception:
        if created:out.unlink()
        raise
    print('Python',platform.python_version(),'zlib',zlib.ZLIB_RUNTIME_VERSION)
    print(out,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=pathlib.Path)
    build(parser.parse_args().output)
