#!/bin/sh
# Native-host only (Linux/macOS). Existing Python 3.11+, Tk and PyInstaller required.
set -eu
[ "$#" -eq 1 ] || { echo 'Usage: BUILD-PORTABLE.sh /new/absolute/output' >&2; exit 2; }
root=$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)
python=${GOLD168_PYTHON:-python3}
python=$("$python" -B -c 'import sys; print(sys.executable)')
out=$("$python" -B -c 'from pathlib import Path; import sys; p=Path(sys.argv[1]).resolve(); r=Path(sys.argv[2]).resolve(); sys.exit("Use a new output directory outside the source tree") if p==r or r in p.parents or p.exists() else print(p)' "$1" "$root")
cd "$root"
"$python" -B scripts/verify_package.py
mkdir -p "$out"
"$python" -B scripts/native_preflight.py "$out/native-preflight.json" "$out"
export PYTHONDONTWRITEBYTECODE=1
"$python" -B scripts/qualify_native_source.py "$out/source-suites"
"$python" -B scripts/verify_package.py
"$python" -B -c 'import json,sys,platform,tkinter,PyInstaller,zlib; print(json.dumps(dict(python=sys.version,platform=platform.platform(),tk=tkinter.TkVersion,pyinstaller=PyInstaller.__version__,zlib=zlib.ZLIB_RUNTIME_VERSION)))' > "$out/build-toolchain.json"
"$python" -B -m PyInstaller --noconfirm --clean --onedir --name GOLD168 --add-data "$root/handover:handover" --add-data "$root/assets:assets" --distpath "$out/dist" --workpath "$out/work" --specpath "$out" "$root/main.py"
bundle="$out/dist/GOLD168"
cp -R "$root/licensing" "$bundle/licensing"
"$python" -B scripts/collect_runtime_notices.py "$bundle/licensing/runtime-notices" --bundle "$bundle"
manifest="$out/POSIX-PORTABLE-MANIFEST.json"
report="$out/packaged-qualification.json"
"$python" -B scripts/posix_bundle.py snapshot "$bundle" "$manifest"
"$python" -B -c 'import subprocess,sys; subprocess.run(sys.argv[1:], timeout=180, check=True)' "$bundle/GOLD168" --qualification-report "$report"
"$python" -B scripts/posix_bundle.py pack "$bundle" "$manifest" "$report" "$out/GOLD168-1.1-Portable.tar.gz" "$out/posix-bundle-receipt.json"
# Extract only the locally generated, already verified archive; never an external input.
mkdir "$out/relocated"
tar -xzpf "$out/GOLD168-1.1-Portable.tar.gz" -C "$out/relocated"
relocated="$out/relocated/GOLD168"
relocated_report="$out/relocated-qualification.json"
"$python" -B -c 'import subprocess,sys; subprocess.run(sys.argv[1:], timeout=180, check=True)' "$relocated/GOLD168" --qualification-report "$relocated_report"
"$python" -B scripts/posix_bundle.py verify "$relocated" "$manifest" "$relocated_report" "$out/GOLD168-1.1-Portable.tar.gz" > "$out/relocated-gate.json"
"$python" -B scripts/verify_package.py
echo 'Native onedir built and automated checks passed; manual and distribution gates remain.'
