"""Check source membership and hashes before launch; no dependencies."""
from pathlib import Path, PurePosixPath
import hashlib, re
ROOT=Path(__file__).resolve().parent.parent

def verify(root=ROOT):
    root=Path(root).resolve(); manifest=root/'SHA256SUMS.txt'; entries={}
    if manifest.is_symlink():raise ValueError('Manifest symlink forbidden')
    for line in manifest.read_text(encoding='utf-8').splitlines():
        h,name=line.split('  ',1); p=PurePosixPath(name)
        if not re.fullmatch('[0-9a-f]{64}',h) or not name or name in entries or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or p.as_posix()!=name or name=='SHA256SUMS.txt':raise ValueError('Invalid manifest: '+name)
        entries[name]=h
    actual=set()
    for p in root.rglob('*'):
        if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()):raise ValueError('Unexpected link: '+str(p))
        if p.is_file() and p!=manifest:actual.add(p.relative_to(root).as_posix())
        elif not p.is_file() and not p.is_dir():raise ValueError('Non-regular package entry: '+str(p))
    if actual!=set(entries):raise ValueError('Membership mismatch: '+str(actual^set(entries)))
    for name,h in entries.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=h:raise ValueError('Mismatch: '+name)
    return entries
if __name__=='__main__':
    entries=verify();print(f'PASS: {len(entries)}/{len(entries)} package files verified')
