"""Verify installed wheel payloads. RECORD alone is an integrity control, not origin proof."""
import argparse
import base64
import csv
import hashlib
import io
import json
from importlib import metadata
from pathlib import Path, PurePosixPath
import sys
import zipfile

PACKAGES = {'cryptography': ('cryptography',), 'cffi': ('cffi', '_cffi_backend'), 'pycparser': ('pycparser',)}


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def relpath(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or p.as_posix() != name:
        raise ValueError(f'Unsafe wheel path: {name}')
    return p


def parse_record(text):
    rows = {}
    for row in csv.reader(io.StringIO(text)):
        if len(row) != 3:
            raise ValueError('Invalid RECORD row')
        name, digest, size = row
        relpath(name)
        if name in rows:
            raise ValueError(f'Duplicate RECORD path: {name}')
        if digest:
            if not digest.startswith('sha256=') or len(digest[7:]) != 43 or not size.isdecimal():
                raise ValueError(f'Unsupported RECORD hash: {name}')
        elif size or not (name.endswith('.pyc') or name.endswith('.dist-info/RECORD')):
            # pip records RECORD itself without a digest. Other payloads must be hashed.
            raise ValueError(f'Unhashed payload: {name}')
        rows[name] = (digest, size)
    if not rows:
        raise ValueError('Empty RECORD')
    return rows


def check_bytes(name, data, record):
    digest, size = record
    encoded = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('=')
    if digest != 'sha256=' + encoded or size != str(len(data)):
        raise ValueError(f'Payload mismatch: {name}')


def regular(root, name):
    p = root.joinpath(*relpath(name).parts)
    while p != root:
        if p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()):
            raise ValueError(f'Linked wheel path: {name}')
        p = p.parent
    p = root.joinpath(*relpath(name).parts)
    if not p.is_file():
        raise ValueError(f'Missing wheel payload: {name}')
    return p


def installed(name):
    dist = metadata.distribution(name)
    if not dist.read_text('WHEEL') or not dist.read_text('RECORD'):
        raise ValueError(f'{name} must be a wheel installation with RECORD')
    root = Path(dist.locate_file('')).resolve()
    rows = parse_record(dist.read_text('RECORD'))
    info = [n for n in rows if n.endswith('.dist-info/RECORD')]
    if len(info) != 1:
        raise ValueError('Expected exactly one dist-info RECORD')
    info_dir = PurePosixPath(info[0]).parts[0]
    selected = {}
    for n, r in rows.items():
        if n.endswith('.pyc'):
            continue
        top = PurePosixPath(n).parts[0]
        if top != info_dir and not any(top == prefix or (prefix == '_cffi_backend' and top.startswith(prefix+'.')) for prefix in PACKAGES[name]):
            raise ValueError(f'Unexpected top-level wheel entry: {n}')
        p = regular(root, n)
        if r[0]:
            check_bytes(n, p.read_bytes(), r)
        selected[n] = sha(p)
    # Reject unrecorded non-bytecode entries in copied package trees.
    for top in {PurePosixPath(n).parts[0] for n in selected}:
        p = root/top
        if p.is_dir():
            for f in p.rglob('*'):
                if f.is_symlink() or (hasattr(f,'is_junction') and f.is_junction()):
                    raise ValueError(f'Linked package entry: {f}')
                if f.is_file() and f.suffix != '.pyc' and f.relative_to(root).as_posix() not in selected:
                    raise ValueError(f'Unrecorded package file: {f}')
                if not f.is_file() and not f.is_dir():
                    raise ValueError(f'Nonregular package entry: {f}')
    # The source of a loaded module must agree with the inspected metadata location.
    module = __import__(name)
    module_path = Path(module.__file__).resolve()
    if module_path.relative_to(root).as_posix() not in selected:
        raise ValueError(f'Imported {name} not in inspected distribution')
    if name == 'cryptography' and module.__version__ != dist.version:
        raise ValueError('Module/distribution version mismatch')
    return root, {'name': name, 'version': dist.version, 'files': selected, 'record_sha256': selected[info[0]], 'scope': 'installed RECORD consistency only'}


def compare_wheel(wheel, expected_sha, root, receipt):
    """Compare a separately hash-pinned upstream wheel to installed bytes, not just version."""
    wheel = Path(wheel)
    if sha(wheel) != expected_sha:
        raise ValueError('Wheel archive hash mismatch')
    with zipfile.ZipFile(wheel) as z:
        names = [i.filename for i in z.infolist() if not i.is_dir()]
        if len(set(names)) != len(names):
            raise ValueError('Duplicate wheel member')
        for n in names:
            relpath(n)
        records = [n for n in names if n.endswith('.dist-info/RECORD')]
        if len(records) != 1:
            raise ValueError('Expected one wheel RECORD')
        record = records[0]
        rows = parse_record(z.read(record).decode('utf-8'))
        if set(rows) != set(names):
            raise ValueError('Wheel membership differs from RECORD')
        expected = set(names) - {record}
        allowed_install = {record, *(str(PurePosixPath(record).parent / n) for n in ('INSTALLER', 'REQUESTED', 'direct_url.json'))}
        if set(receipt['files']) - expected - allowed_install or expected - set(receipt['files']):
            raise ValueError('Installed payload membership differs from wheel')
        for n in sorted(expected):
            data = z.read(n)
            check_bytes(n, data, rows[n])
            p = regular(root, n)
            if sha(p) != hashlib.sha256(data).hexdigest() or sha(p) != receipt['files'][n]:
                raise ValueError(f'Installed bytes differ from wheel: {n}')
    return {'wheel':wheel.name, 'wheel_sha256':expected_sha, 'matched_payload_files':len(expected), 'scope':'pinned wheel byte match; not security approval'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--wheel', type=Path)
    p.add_argument('--sha256')
    a = p.parse_args()
    if bool(a.wheel) != bool(a.sha256):
        p.error('--wheel and --sha256 must be supplied together')
    root, record = installed('cryptography')
    report = {'schema':'gold168.wheel-provenance.v1','cryptography':record,'security_clearance':'HOLD'}
    if a.wheel:
        report['wheel_match'] = compare_wheel(a.wheel,a.sha256,root,record)
    with a.output.open('x',encoding='utf-8') as stream:
        json.dump(report,stream,indent=2,sort_keys=True); stream.write('\n')
    print('PASS installed payload consistency:',len(record['files']))

if __name__ == '__main__':
    main()
