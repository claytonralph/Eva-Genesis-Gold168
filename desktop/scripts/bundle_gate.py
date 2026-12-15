"""Bind functional qualification to the exact portable bundle; not a signature."""
import argparse, hashlib, json, pathlib, re, sys

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def snapshot(root):
    root=pathlib.Path(root).resolve()
    if not root.is_dir(): raise ValueError('Bundle directory missing')
    files={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()): raise ValueError('Unexpected link: '+str(p))
        if p.is_file(): files[p.relative_to(root).as_posix()]=sha(p)
        elif not p.is_dir(): raise ValueError('Non-regular bundle entry: '+str(p))
    if not files: raise ValueError('Empty bundle')
    return files

def load_manifest(path):
    rows={}
    for line in pathlib.Path(path).read_text(encoding='utf-8-sig').splitlines():
        h,n=line.split('  ',1); p=pathlib.PurePosixPath(n)
        if not re.fullmatch('[0-9a-f]{64}',h) or n in rows or not n or p.is_absolute() or '..' in p.parts or p.as_posix()!=n or '\\' in n or ':' in n: raise ValueError('Invalid bundle manifest entry: '+n)
        rows[n]=h
    if not rows: raise ValueError('Empty bundle manifest')
    return rows

def write_manifest(root,path):
    root=pathlib.Path(root).resolve(); path=pathlib.Path(path).resolve()
    if root==path or root in path.parents: raise ValueError('Manifest must be external')
    entries=snapshot(root)
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        for n,h in sorted(entries.items()): stream.write(f'{h}  {n}\n')
    return entries

REQUIRED_GUI_CHECKS = ('frozen handover manifest', 'official brand image loaded', 'G12 selected fixture', 'G20 selected fixture', 'G24 selected fixture', 'all 900 real fixtures through GUI', 'repeat progress resets', 'cancel and navigation retain current run', 'original evidence: Frozen specification', 'original evidence: Specification 1.1', 'original evidence: Mathematical provenance', 'original evidence: Formal proofs', 'original evidence: Benchmark reconciliation', 'original evidence: Bibliography', 'original evidence: Claims register', 'original evidence: Specification changelog', 'original evidence: Lean formalisation status', 'original evidence: Reference qualification', 'original evidence: Specification conformance', 'original evidence: Field verification', 'evidence search', 'large text verification action visible', 'About navigation', 'packaged file encryption and decryption', 'packaged file authentication rejection')

def validate_report(report,kind,entries):
    if report.get('schema')!='gold168.local-gui-qualification.v1' or report.get('status')!='PASS': raise ValueError('Qualification did not pass')
    if kind=='pyinstaller' and report.get('packaged') is not True: raise ValueError('Not a frozen executable qualification')
    if kind=='bundled-runtime' and (report.get('packaged') is not False or report.get('runtime_kind')!='bundled-cpython'): raise ValueError('Not a bundled runtime qualification')
    checks=report.get('checks')
    if not isinstance(checks,list) or any(not isinstance(c,dict) or not isinstance(c.get('name'),str) or c.get('pass') is not True for c in checks): raise ValueError('Incomplete or failing GUI checks')
    names=[c['name'] for c in checks]
    if len(names)!=len(set(names)) or set(names)!=set(REQUIRED_GUI_CHECKS): raise ValueError('Missing, unexpected or duplicate GUI check names')
    q=report['fixture_results']; expected={f'{p}-{i:03}' for p in ('G12','G20','G24') for i in range(1,301)}
    if q.get('schema')!='gold168.fixture-results.v1' or any(q.get(k)!=v for k,v in {'total_fixtures':900,'completed':900,'passed':900,'failed':0}.items()): raise ValueError('Wrong fixture summary')
    results=q['results']
    if len(results)!=900 or {r['id'] for r in results}!=expected: raise ValueError('Wrong fixture membership')
    for r in results:
        if r['profile']!=r['id'].split('-')[0] or any(r.get(k) is not True for k in ('forward','inverse','expansion','passed')): raise ValueError('Fixture result failure')
    for suffix,key in [('handover/reference/lab168.py','reference_sha256'),('handover/evidence/foundation/gold168_kats.json','corpus_sha256')]:
        matching=[h for n,h in entries.items() if n==suffix or n.endswith('/'+suffix)]
        if matching!=[q.get(key)]: raise ValueError('Qualification reference/corpus does not match bundle: '+key)

def gate(root,manifest,report,kind,receipt=None):
    root=pathlib.Path(root).resolve(); manifest=pathlib.Path(manifest); report=pathlib.Path(report)
    entries=load_manifest(manifest)
    if snapshot(root)!=entries: raise ValueError('Bundle differs from pre-qualification manifest')
    validate_report(json.loads(report.read_text(encoding='utf-8-sig')),kind,entries)
    result={'schema':'gold168.bundle-gate.v1','status':'PASS','kind':kind,'files':len(entries),'manifest_sha256':sha(manifest),'report_sha256':sha(report)}
    if receipt:
        receipt=pathlib.Path(receipt).resolve()
        if root==receipt or root in receipt.parents: raise ValueError('Receipt must be external')
        with receipt.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='action',required=True)
    a=s.add_parser('snapshot');a.add_argument('bundle');a.add_argument('manifest')
    a=s.add_parser('verify');a.add_argument('bundle');a.add_argument('manifest');a.add_argument('report');a.add_argument('--kind',choices=['pyinstaller','bundled-runtime'],required=True);a.add_argument('--receipt')
    x=p.parse_args()
    if x.action=='snapshot': print('Manifest:',len(write_manifest(x.bundle,x.manifest)))
    else: print(json.dumps(gate(x.bundle,x.manifest,x.report,x.kind,x.receipt),sort_keys=True))
