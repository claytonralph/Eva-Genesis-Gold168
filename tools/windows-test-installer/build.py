"""Build the Python-dependent Windows test installer; output must be outside this repository."""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
if 'GOLD168-1.0-PROTOTYPE/' not in (ROOT/'desktop/scripts/build_source.py').read_text(encoding='utf-8'):
    raise SystemExit('Historical v1.0.0 bootstrap only; use desktop/packaging/windows/BUILD-COMPLETE.ps1 for this candidate.')
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('output', type=Path)
a = p.parse_args(); out = a.output.resolve()
if out == ROOT or ROOT in out.parents or out.exists():
    p.error('Choose a new output file outside the repository')
if not out.parent.is_dir() or out.suffix.lower() != '.exe':
    p.error('Existing output parent and .exe extension required')
env = dict(os.environ, GOOS='windows', GOARCH='amd64', CGO_ENABLED='0', GO111MODULE='off', PYTHONDONTWRITEBYTECODE='1')
with tempfile.TemporaryDirectory(prefix='g168-setup-build-') as name:
    stage = Path(name)
    shutil.copytree(HERE/'setup', stage/'setup', ignore=shutil.ignore_patterns('source.zip','GOLD168.exe','__pycache__'))
    shutil.copytree(HERE/'launcher', stage/'launcher')
    subprocess.run([sys.executable,'-B',str(ROOT/'desktop/scripts/build_source.py'),str(stage/'setup/source.zip')],check=True)
    subprocess.run(['go','build','-trimpath','-ldflags=-s -w -H windowsgui','-o',str(stage/'setup/GOLD168.exe'),'main.go'],cwd=stage/'launcher',env=env,check=True)
    subprocess.run(['go','build','-trimpath','-ldflags=-s -w -H windowsgui','-o',str(stage/'setup.exe'),'.'],cwd=stage/'setup',env=env,check=True)
    with (stage/'setup.exe').open('rb') as src, out.open('xb') as dest: shutil.copyfileobj(src,dest)
print(out)
