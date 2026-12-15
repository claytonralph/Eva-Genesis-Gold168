"""GOLD168 dependency pilot. Public test fixtures only; no release authorisation."""
import argparse, hashlib, json, pathlib, sys, tempfile
from importlib import metadata
P=pathlib.Path
ROOT=P(__file__).resolve().parent
SOURCE_MANIFEST='af3641c871b9f4deace2f28eef1eeed8a8ded43b100d81e65d367dee4fda78d1'
CANDIDATE='51.0.1'
PW='GOLD168 public interoperability fixture 2026'
CASES={12:0,20:1048593,24:4097}
WHEELS={
 'cryptography-51.0.1-cp311-abi3-manylinux_2_34_x86_64.whl':'17805e0fa1d90997b0841d4091e7f96b333af9ad5807f6dfee3ea2e630f5ed54',
 'cryptography-51.0.1-cp311-abi3-win_amd64.whl':'4cff43c6fde29acf0466adca952a9be5832e08fc4486d2e2bc500578b15c4854',
 'cryptography-51.0.1-cp311-abi3-macosx_11_0_arm64.whl':'bd30acaa76c9f3a0037cb2a9250558bf207b98b9fc97dc1322654986f8a789c2',
}
def digest(p):
    with P(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def data(profile):
    return hashlib.shake_256(f'GOLD168/public/upgrade/{profile}'.encode()).digest(CASES[profile])
def check_wheel(p):
    p=P(p)
    if p.name not in WHEELS or digest(p)!=WHEELS[p.name]: raise ValueError('Wheel not in selected published SHA-256 set or digest mismatch')
    return WHEELS[p.name]
def expect_version(actual,expected):
    if actual!=expected: raise ValueError(f'Backend version mismatch: {actual} != {expected}')
def prepare(source,expected):
    import cryptography
    expect_version(cryptography.__version__,expected)
    expect_version(metadata.version('cryptography'),expected)
    source=P(source).resolve()
    if digest(source/'SHA256SUMS.txt')!=SOURCE_MANIFEST: raise ValueError('Wrong source manifest')
    sys.path.insert(0,str(source)); sys.path.insert(0,str(ROOT))
    from scripts.verify_package import verify
    verify(source)
    from dependency_probe import probe
    return source,verify,probe()
def write_json(path,value):
    with P(path).open('x',encoding='utf-8') as f: json.dump(value,f,indent=2,sort_keys=True); f.write('\n')
def run(source,output,expected,inputs=()):
    source,verify,identity=prepare(source,expected)
    from app.file_vault import process, VaultError
    output=P(output).resolve()
    if source==output or source in output.parents: raise ValueError('Output inside source')
    output.mkdir(parents=False,exist_ok=False)
    receipt={'schema':'gold168.dependency-pilot.v1','status':'FAIL','mode':'candidate' if expected==CANDIDATE else 'control','identity':identity,'source_manifest_sha256':SOURCE_MANIFEST,'checks':[],'files':{},'security_clearance':'HOLD'}
    try:
        with tempfile.TemporaryDirectory(prefix='g168-public-fixture-') as name:
            tmp=P(name)
            for profile in CASES:
                original=tmp/f'input-{profile}'; original.write_bytes(data(profile)); ct=output/f'g{profile}.g168'
                process(original,ct,PW,profile=profile)
                restored=tmp/f'restored-{profile}'; info=process(ct,restored,PW,decrypt=True)
                if restored.read_bytes()!=data(profile) or info['profile']!=f'G{profile}': raise ValueError('Self roundtrip mismatch')
                receipt['checks'].append(f'self-G{profile}')
                receipt['files'][ct.name]=digest(ct)
                for j,old in enumerate(inputs):
                    # No code or executable from returned folders is run. Read named public containers only.
                    old=P(old); oldct=old/f'g{profile}.g168'; target=tmp/f'cross-{j}-{profile}'
                    info=process(oldct,target,PW,decrypt=True)
                    if target.read_bytes()!=data(profile) or info['profile']!=f'G{profile}': raise ValueError('Cross-backend mismatch')
                    receipt['checks'].append(f'input-{j}-G{profile}')
                # Public fixture, ordinary negative authentication regression.
                bad=tmp/f'bad-{profile}'
                try: process(ct,bad,'incorrect public fixture password',decrypt=True)
                except VaultError: pass
                else: raise ValueError('Wrong password accepted')
                if bad.exists(): raise ValueError('Unexpected output')
                receipt['checks'].append(f'wrong-password-G{profile}')
        verify(source)
        receipt['status']='PASS'
    except Exception as exc:
        receipt['error']=f'{type(exc).__name__}: {exc}'
        raise
    finally: write_json(output/'receipt.json',receipt)
    return receipt
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    w=sub.add_parser('verify-wheel'); w.add_argument('wheel',type=P)
    r=sub.add_parser('run'); r.add_argument('source',type=P); r.add_argument('output',type=P); r.add_argument('--control',choices=['43.0.0','46.0.4']); r.add_argument('--input',action='append',type=P,default=[])
    a=p.parse_args()
    if a.command=='verify-wheel': print('PASS published hash:',check_wheel(a.wheel))
    else: print(json.dumps(run(a.source,a.output,a.control or CANDIDATE,a.input),indent=2))
