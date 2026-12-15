"""Qualify local prerequisites before a native build. No downloads or publication."""
import argparse
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import sys
import tempfile
import zlib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.verify_package import verify
from app.output_paths import external_new_path


def check_version(version):
    # Accept stable cryptography releases in the pinned requirements range.
    match = re.fullmatch(r'(\d+)\.\d+(?:\.\d+)*(?:\.post\d+)?', version)
    if not match or not 43 <= int(match.group(1)) < 47:
        raise ValueError('cryptography must be a stable version >=43,<47; found ' + version)


def check_filesystem(directory):
    with tempfile.TemporaryDirectory(prefix='gold168-host-check-', dir=directory) as name:
        p = Path(name)
        a, b, c = p/'source', p/'published', p/'replacement'
        a.write_bytes(b'gold168 preflight')
        os.link(a, b)
        if not os.path.samefile(a, b) or b.read_bytes() != a.read_bytes():
            raise ValueError('Hard-link publication check failed')
        try:
            os.link(a, b)
        except FileExistsError:
            pass
        else:
            raise ValueError('Hard-link operation unexpectedly replaced existing output')
        c.write_bytes(b'new')
        os.replace(c, b)
        if b.read_bytes() != b'new' or a.read_bytes() != b'gold168 preflight':
            raise ValueError('Atomic replacement check failed')


def check_posix_symlinks(directory):
    with tempfile.TemporaryDirectory(prefix='gold168-symlink-check-', dir=directory) as name:
        root = Path(name)
        (root/'target').write_bytes(b'native bundle')
        os.symlink('target', root/'alias')
        if not (root/'alias').is_symlink() or (root/'alias').read_bytes() != b'native bundle':
            raise ValueError('POSIX symbolic link check failed')


def run(report, output_parent, require_pyinstaller=True):
    report = external_new_path(report, ROOT)
    output_parent = Path(output_parent).resolve()
    if output_parent == ROOT or ROOT in output_parent.parents or not output_parent.is_dir():
        raise ValueError('Build parent must be an existing directory outside the source')
    result = {'schema': 'gold168.native-preflight.v1', 'status': 'FAIL',
              'platform': platform.platform(), 'machine': platform.machine(),
              'python': sys.version, 'python_executable': sys.executable,
              'output_parent': str(output_parent), 'checks': {}}
    with report.open('x', encoding='utf-8') as stream:
        try:
            before = verify(ROOT)
            result['checks']['source_manifest'] = len(before)
            if sys.version_info < (3,11):
                raise ValueError('CPython 3.11 or later required')
            import cryptography
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            check_version(cryptography.__version__)
            if metadata.version('cryptography') != cryptography.__version__:
                raise ValueError('cryptography module/distribution version mismatch')
            result['cryptography'] = cryptography.__version__
            result['zlib'] = zlib.ZLIB_RUNTIME_VERSION
            if require_pyinstaller:
                import PyInstaller
                result['pyinstaller'] = PyInstaller.__version__
            result['checks']['imports'] = True
            import tkinter
            tk = tkinter.Tk()
            try:
                tk.withdraw(); tk.update()
                result['tk'] = tk.tk.call('info', 'patchlevel')
                result['checks']['display'] = True
            finally:
                tk.destroy()
            check_filesystem(output_parent)
            result['checks']['filesystem'] = True
            if require_pyinstaller and os.name == 'posix':
                check_posix_symlinks(output_parent)
                result['checks']['posix_symlinks'] = True
            result['free_bytes'] = shutil.disk_usage(output_parent).free
            result['dependencies'] = {}
            for name in ('cryptography','cffi','PyInstaller','altgraph','packaging','pyinstaller-hooks-contrib','pefile','pywin32-ctypes'):
                try:
                    dist = metadata.distribution(name)
                except metadata.PackageNotFoundError:
                    continue
                result['dependencies'][name] = {'version': dist.version, 'license_expression': dist.metadata.get('License-Expression'), 'license_classifiers': [x for x in dist.metadata.get_all('Classifier', []) if x.startswith('License ::')]}
            if before != verify(ROOT):
                raise ValueError('Source changed during preflight')
            result['status'] = 'PASS'
        except Exception as exc:
            result['error'] = f'{type(exc).__name__}: {exc}'
            raise
        finally:
            json.dump(result, stream, indent=2, sort_keys=True); stream.write('\n')
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('report', type=Path)
    p.add_argument('output_parent', type=Path)
    p.add_argument('--runtime-only', action='store_true', help='Check the host without requiring PyInstaller; not a frozen-build clearance')
    args = p.parse_args()
    print(json.dumps(run(args.report, args.output_parent, not args.runtime_only), sort_keys=True))
