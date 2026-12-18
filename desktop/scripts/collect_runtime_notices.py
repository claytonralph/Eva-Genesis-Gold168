"""Inventory actual frozen-build notice text; no redistribution approval inferred."""
import argparse, hashlib, json, platform, shutil, ssl, sys, sysconfig
from importlib import metadata
from pathlib import Path


def collect(destination, source=None):
    from cryptography.hazmat.backends.openssl.backend import backend
    import tkinter
    dst = Path(destination).resolve()
    if dst.exists():
        raise ValueError('New notices output required')
    dst.mkdir(parents=True)
    report = {'schema': 'gold168.runtime-notices.v1', 'scope': 'collected notice texts and runtime identities; legal review remains open',
              'platform': platform.platform(), 'python': sys.version, 'stdlib_openssl': ssl.OPENSSL_VERSION,
              'cryptography_openssl': backend.openssl_version_text(), 'tk': str(tkinter.TkVersion), 'distributions': {}, 'files': {}, 'missing': []}
    def copy(category, src, relative=None):
        src=Path(src)
        name=Path(category)/(relative or src.name)
        out=dst/name
        out.parent.mkdir(parents=True, exist_ok=True)
        data=src.read_bytes()
        if out.exists() and out.read_bytes()!=data:
            raise ValueError('Notice filename collision: '+str(name))
        out.write_bytes(data)
        report['files'][name.as_posix()]=hashlib.sha256(data).hexdigest()
    py_paths=[Path(sys.base_prefix)/'LICENSE.txt',Path(sys.base_prefix)/'LICENSE',Path(sysconfig.get_path('stdlib'))/'LICENSE.txt',Path(sysconfig.get_path('stdlib'))/'LICENSE']
    py=next((p for p in py_paths if p.is_file()),None)
    if py: copy('CPython',py)
    else: report['missing'].append('CPython notice')
    for name in ('cryptography','cffi','pycparser','PyInstaller','pyinstaller-hooks-contrib','altgraph','packaging','pefile','pywin32-ctypes','setuptools'):
        try: dist=metadata.distribution(name)
        except metadata.PackageNotFoundError: continue
        got=[]
        for entry in dist.files or []:
            path=Path(str(entry)); parts=path.parts
            if not parts or '..' in parts or path.is_absolute() or not any(part.endswith('.dist-info') for part in parts): continue
            if not ('licenses' in parts or path.name.lower().startswith(('license','licence','notice','copying','copyright','authors'))): continue
            if not Path(dist.locate_file(entry)).is_file(): continue
            # Preserve full metadata path: vendored packages can share notice filenames.
            relative=path; copy(name,dist.locate_file(entry),relative); got.append(relative.as_posix())
        report['distributions'][name]={'version':dist.version,'licence':dist.metadata.get('License-Expression') or dist.metadata.get('License'),'notices':sorted(got)}
        if not got: report['missing'].append(name+' distribution notice')
    tcl=Path(tkinter.Tcl().eval('info library'))
    for label, paths in [('Tcl',[tcl/'license.terms',tcl.parent/'license.terms']),('Tk',[tcl.parent/f'tk{tkinter.TkVersion}'/'license.terms'])]:
        valid=next((p for p in paths if p.is_file()),None)
        if valid: copy(label,valid)
        else: report['missing'].append(label+' host notice; inspect bundled runtime and upstream source')
    if source:
        root=Path(source)
        for p in list(root.glob('**/license.terms')):
            if p.is_file() and dst not in p.resolve().parents: copy('bundled-TclTk',p,p.relative_to(root))
    # These are dynamic dependency identities, not comprehensive licence texts.
    report['missing'].append('CPython-linked OpenSSL and other bundled native component notice reconciliation')
    (dst/'inventory.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('Collected',len(report['files']),'notice files; unresolved inventory items:',len(report['missing']))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path); p.add_argument('--bundle',type=Path)
    a=p.parse_args(); collect(a.destination,a.bundle)
