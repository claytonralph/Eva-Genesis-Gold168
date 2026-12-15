"""Qualify and archive native POSIX onedir bundles, preserving internal symlinks.
No extraction of untrusted archives, signing, or publication. Windows gate unchanged.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.bundle_gate import validate_report, sha

SCHEMA = 'gold168.posix-bundle.v1'


def inside(path, root):
    return path == root or root in path.parents


def valid_name(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or p.as_posix() != name or any(x in ('.', '..') for x in p.parts) or '\\' in name or ':' in name or any(ord(c) < 32 for c in name):
        raise ValueError('Unsafe bundle name: ' + repr(name))
    return name


def snapshot(bundle):
    original = Path(bundle)
    if original.is_symlink():
        raise ValueError('Bundle root must not be a symlink')
    root = original.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Bundle must be a directory')
    entries = {}
    def walk(directory):
        for p in sorted(directory.iterdir()):
            name = valid_name(p.relative_to(root).as_posix())
            mode = p.lstat().st_mode
            if stat.S_ISLNK(mode):
                target = os.readlink(p)
                if not target or os.path.isabs(target) or '\\' in target or any(ord(c) < 32 for c in target):
                    raise ValueError('Invalid link target: ' + name)
                lexical = Path(os.path.abspath(p.parent / target))
                if not inside(lexical, root):
                    raise ValueError('External link: ' + name)
                # Resolve each path component in traversal order. Merely checking the
                # final resolved target can miss a link that exits and re-enters.
                pending = list(PurePosixPath(target).parts)
                cursor = p.parent
                hops = 0
                while pending:
                    part = pending.pop(0)
                    if part == '..':
                        cursor = cursor.parent
                    elif part != '.':
                        cursor = cursor / part
                    if not inside(cursor, root):
                        raise ValueError('Link traversal escapes bundle: ' + name)
                    if cursor.is_symlink():
                        hops += 1
                        if hops > 40:
                            raise ValueError('Link loop or excessive depth: ' + name)
                        sub = os.readlink(cursor)
                        if not sub or os.path.isabs(sub) or '\\' in sub or any(ord(c) < 32 for c in sub):
                            raise ValueError('Invalid intermediate link: ' + name)
                        cursor = cursor.parent
                        pending = list(PurePosixPath(sub).parts) + pending
                    elif not cursor.exists():
                        raise ValueError('Broken link: ' + name)
                    elif pending and not cursor.is_dir():
                        raise ValueError('Link traverses a non-directory: ' + name)
                if cursor != p.resolve(strict=True):
                    raise ValueError('Link resolution mismatch: ' + name)
                if cursor == root or cursor in p.parents:
                    raise ValueError('Recursive directory link: ' + name)
                if not (cursor.is_file() or cursor.is_dir()):
                    raise ValueError('Link target is not a regular file or directory: ' + name)
                entries[name] = {'type': 'symlink', 'target': target}
            elif stat.S_ISREG(mode) or stat.S_ISDIR(mode):
                perms = stat.S_IMODE(mode)
                if perms & 0o7000:
                    raise ValueError('Special permission bits: ' + name)
                if stat.S_ISDIR(mode):
                    entries[name] = {'type': 'dir', 'mode': perms}
                    walk(p)
                else:
                    entries[name] = {'type': 'file', 'mode': perms, 'sha256': sha(p), 'size': p.stat().st_size}
            else:
                raise ValueError('Non-regular entry: ' + name)
    walk(root)
    if not any(x['type'] == 'file' for x in entries.values()):
        raise ValueError('Empty bundle')
    return entries


def external(bundle, output):
    p = Path(output).resolve()
    if inside(p, Path(bundle).resolve()):
        raise ValueError('Output must be outside bundle')
    return p


def write_json(path, value):
    with Path(path).open('x', encoding='utf-8') as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write('\n')


def write_manifest(bundle, manifest):
    entries = snapshot(bundle)
    write_json(external(bundle, manifest), {'schema': SCHEMA, 'entries': entries})
    return entries


def check(bundle, manifest, report):
    saved = json.loads(Path(manifest).read_text(encoding='utf-8'))
    entries = snapshot(bundle)
    if saved != {'schema': SCHEMA, 'entries': entries}:
        raise ValueError('Bundle differs from qualification snapshot')
    # Existing fixture validation applies to regular canonical files only, not aliases.
    validate_report(json.loads(Path(report).read_text(encoding='utf-8-sig')), 'pyinstaller',
                    {n: v['sha256'] for n, v in entries.items() if v['type'] == 'file'})
    return entries


def verify_archive(archive, entries):
    expected = {'GOLD168/' + n: v for n, v in entries.items()}
    seen = set()
    with tarfile.open(archive, 'r:gz') as t:
        for m in t:
            name = valid_name(m.name)
            if name in seen or name not in expected:
                raise ValueError('Unexpected or duplicate archive member: ' + name)
            seen.add(name)
            e = expected[name]
            if e['type'] == 'symlink':
                if not m.issym() or m.linkname != e['target']:
                    raise ValueError('Archive link mismatch: ' + name)
            elif e['type'] == 'dir':
                if not m.isdir() or m.mode != e['mode']:
                    raise ValueError('Archive directory mismatch: ' + name)
            else:
                if not m.isfile() or m.mode != e['mode'] or m.size != e['size']:
                    raise ValueError('Archive file metadata mismatch: ' + name)
                with t.extractfile(m) as f:
                    if hashlib.file_digest(f, 'sha256').hexdigest() != e['sha256']:
                        raise ValueError('Archive file hash mismatch: ' + name)
    if seen != set(expected):
        raise ValueError('Incomplete archive')


def pack(bundle, manifest, report, output, receipt):
    root = Path(bundle).resolve()
    entries = check(bundle, manifest, report)
    output = external(root, output)
    receipt = external(root, receipt)
    if output == receipt or output.exists() or receipt.exists():
        raise ValueError('Archive and receipt must be separate new files')
    created = False
    try:
        with output.open('xb') as f:
            created = True
            with tarfile.open(fileobj=f, mode='w:gz', dereference=False, format=tarfile.PAX_FORMAT) as t:
                for name, entry in sorted(entries.items()):
                    p = root / name
                    info = t.gettarinfo(str(p), 'GOLD168/' + name)
                    # No host user/group metadata or tar hard-link aliases.
                    info.uid = info.gid = 0
                    info.uname = info.gname = ''
                    if entry['type'] == 'file':
                        info.type = tarfile.REGTYPE
                        info.linkname = ''
                        info.size = entry['size']
                        with p.open('rb') as data:
                            t.addfile(info, data)
                    else:
                        t.addfile(info)
        verify_archive(output, entries)
        if check(root, manifest, report) != entries:
            raise ValueError('Bundle changed while archiving')
        result = {'schema': 'gold168.posix-bundle-receipt.v1', 'status': 'PASS',
                  'entries': len(entries), 'files': sum(e['type'] == 'file' for e in entries.values()),
                  'symlinks': sum(e['type'] == 'symlink' for e in entries.values()),
                  'archive_sha256': sha(output), 'manifest_sha256': sha(Path(manifest)),
                  'report_sha256': sha(Path(report)), 'scope': 'functional bundle integrity only'}
        write_json(receipt, result)
        return result
    except Exception:
        if created:
            output.unlink()
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    a = sub.add_parser('snapshot'); a.add_argument('bundle'); a.add_argument('manifest')
    a = sub.add_parser('verify'); a.add_argument('bundle'); a.add_argument('manifest'); a.add_argument('report'); a.add_argument('archive')
    a = sub.add_parser('pack')
    for arg in ('bundle', 'manifest', 'report', 'output', 'receipt'):
        a.add_argument(arg)
    args = p.parse_args()
    if args.action == 'snapshot':
        print('Manifest:', len(write_manifest(args.bundle, args.manifest)))
    elif args.action == 'verify':
        entries = check(args.bundle, args.manifest, args.report)
        verify_archive(args.archive, entries)
        print(json.dumps({'status': 'PASS', 'entries': len(entries), 'archive_sha256': sha(Path(args.archive)), 'scope': 'functional bundle integrity only'}, sort_keys=True))
    else:
        print(json.dumps(pack(args.bundle, args.manifest, args.report, args.output, args.receipt), sort_keys=True))
