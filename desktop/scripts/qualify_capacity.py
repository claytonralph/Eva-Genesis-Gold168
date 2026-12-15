"""Generated-file capacity qualification; never accepts user files or passwords."""
import argparse, hashlib, json, os, platform, shutil, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.file_vault import process, HEADER, WRAP_SIZE, CHUNK, MAX_SIZE, _count
from app.model import verify_handover
from app.output_paths import external_new_path
GIB=1024**3
PW='generated capacity qualification password only'
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def run(out,sizes):
    out=external_new_path(out,ROOT)
    if not sizes or any(n<1 or n*GIB>MAX_SIZE for n in sizes): raise ValueError('Sizes must be whole GiB from 1 to 32')
    before=verify_handover()
    report={'schema':'gold168.capacity.v1','platform':platform.platform(),'python':sys.version,'status':'FAIL','scope':'generated test data; single-file hybrid format; not security certification','runs':[]}
    with out.open('x',encoding='utf8') as f:
        try:
            for n in sizes:
                size=n*GIB; sparse=n>1
                required=size*(2 if sparse and os.name != "nt" else 3)+128*1024**2
                free=shutil.disk_usage(out.parent).free
                if free<required:
                    report['runs'].append({'gib':n,'status':'SKIP','reason':'insufficient disk for encrypted and restored outputs','required_bytes':required,'free_bytes':free}); continue
                print(f'BEGIN {n} GiB (sparse input={sparse})',flush=True)
                with tempfile.TemporaryDirectory(prefix='gold168-capacity-',dir=out.parent) as t:
                    d=Path(t); p=d/'generated.bin'; c=d/'encrypted.g168'; r=d/'restored.bin'
                    with p.open('wb') as source:
                        if sparse:
                            source.truncate(size)
                            for offset in range(0,size,256*1024**2):
                                source.seek(offset); source.write(os.urandom(CHUNK))
                            source.seek(size-CHUNK); source.write(os.urandom(CHUNK))
                        else:
                            for _ in range(size//CHUNK): source.write(os.urandom(CHUNK))
                        source.flush(); os.fsync(source.fileno())
                    # Sparse allocation is filesystem-dependent. Recheck actual free space
                    # after generation, before attempting to create both outputs.
                    free_after_input=shutil.disk_usage(d).free
                    needed_after_input=2*size+128*1024**2
                    if free_after_input<needed_after_input:
                        report['runs'].append({'gib':n,'status':'SKIP','reason':'insufficient space after actual input allocation','required_bytes':needed_after_input,'free_bytes':free_after_input}); continue
                    src_hash=digest(p); stats=p.stat()
                    def operation(decrypt,a,b):
                        last=[-1]; start=time.monotonic()
                        def progress(done,total):
                            pct=100*done//max(total,1)
                            if pct//25>last[0]:
                                last[0]=pct//25; print(f'{n} GiB {"decrypt" if decrypt else "encrypt"}: {pct}%',flush=True)
                        result=process(a,b,PW,decrypt=decrypt,profile=20,progress=progress)
                        if result['bytes']!=size: raise AssertionError('wrong result size')
                        return round(time.monotonic()-start,3)
                    enc=operation(False,p,c); dec=operation(True,c,r)
                    expected=HEADER.size+WRAP_SIZE+size+16*_count(size)
                    rh=digest(r); after=digest(p)
                    if r.stat().st_size!=size or c.stat().st_size!=expected or rh!=src_hash or after!=src_hash: raise AssertionError('size/hash mismatch')
                    report['runs'].append({'gib':n,'status':'PASS','input_sparse':sparse,'source_allocated_bytes':getattr(stats,'st_blocks',0)*512 if hasattr(stats,'st_blocks') else None,'input_bytes':size,'ciphertext_bytes':c.stat().st_size,'restored_bytes':r.stat().st_size,'input_sha256':src_hash,'restored_sha256':rh,'source_sha256_after':after,'encrypt_seconds':enc,'decrypt_seconds':dec,'profile':'G20'})
                    print(f'PASS {n} GiB hash {rh}',flush=True)
            if before!=verify_handover(): raise AssertionError('frozen handover changed')
            report['frozen_unchanged']=True
            report['status']='PASS' if all(r['status']=='PASS' for r in report['runs']) else 'PARTIAL' if any(r['status']=='PASS' for r in report['runs']) else 'SKIP'
        except Exception as e:
            report['error']=f'{type(e).__name__}: {e}'; raise
        finally:
            json.dump(report,f,indent=2,sort_keys=True); f.write('\n')
    return report
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('report',type=Path); parser.add_argument('--gib',type=int,nargs='+',default=[1]); args=parser.parse_args()
    result=run(args.report,args.gib); print(result['status'],flush=True); sys.exit(0 if result['status']=='PASS' else 2)
