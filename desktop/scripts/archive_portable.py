"""Archive every ordinary bundle file and verify content after writing. No publication."""
import argparse
import hashlib
import pathlib
import sys
import zipfile

def sha(stream):
    h=hashlib.sha256()
    for b in iter(lambda:stream.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def archive(bundle,output):
    bundle=pathlib.Path(bundle).resolve(); output=pathlib.Path(output).resolve()
    if output==bundle or bundle in output.parents or output.exists():raise ValueError('Output must be a new file outside bundle')
    members={}
    for p in sorted(bundle.rglob('*')):
        if p.is_symlink():raise ValueError('Unexpected symlink: '+str(p))
        if p.is_file():members['GOLD168/'+p.relative_to(bundle).as_posix()]=p
    if not members:raise ValueError('Empty bundle')
    expected={}
    created=False
    try:
        with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            created=True
            for n,p in members.items():
                with p.open('rb') as f:expected[n]=sha(f)
                z.write(p,n)
        with zipfile.ZipFile(output) as z:
            if sorted(z.namelist())!=sorted(expected):raise ValueError('Archive membership mismatch')
            for n,h in expected.items():
                with z.open(n) as f:
                    if sha(f)!=h:raise ValueError('Archive bytes mismatch: '+n)
    except Exception:
        if created:output.unlink()
        raise
    print(f'PASS: {len(expected)} archived portable files verified')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('bundle');parser.add_argument('output');args=parser.parse_args();archive(args.bundle,args.output)
