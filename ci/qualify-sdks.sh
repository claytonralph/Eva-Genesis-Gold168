#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
[[ $# == 1 ]] || { echo 'Usage: qualify-sdks.sh /new/external/output'; exit 2; }
out=$(python -B -c 'from pathlib import Path; import sys; p=Path(sys.argv[1]).resolve(); r=Path(sys.argv[2]).resolve(); sys.exit("New external path required") if p.exists() or p==r or r in p.parents else print(p)' "$1" "$root")
mkdir "$out"
export PYTHONDONTWRITEBYTECODE=1
python -B "$root/desktop/scripts/verify_package.py"
# Build packages outside the checkout; setuptools writes intermediate metadata.
cp -a "$root/sdk/python" "$out/python-source"
python -m build --outdir "$out/packages" "$out/python-source" 2>&1 | tee "$out/python-build.log"
python -m venv --system-site-packages "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install --no-deps "$out"/packages/*.whl 2>&1 | tee "$out/python-install.log"
GOLD_SOURCE="$root/desktop" "$py" -B "$root/sdk/python/sdk_integration_check.py" | tee "$out/python-sdk.log"
(cd "$root/sdk/go"; GOLD168_PYTHON="$py" GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go test -count=1 -v ./...) | tee "$out/go-sdk.log"
for mode in static shared; do
  shared=OFF; [[ "$mode" == shared ]] && shared=ON
  cmake -S "$root/sdk/c" -B "$out/c-$mode" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS="$shared" -DCMAKE_INSTALL_PREFIX="$out/install-$mode" 2>&1 | tee "$out/c-$mode.log"
  cmake --build "$out/c-$mode" --config Release 2>&1 | tee -a "$out/c-$mode.log"
  ctest --test-dir "$out/c-$mode" -C Release --output-on-failure | tee -a "$out/c-$mode.log"
  cmake --install "$out/c-$mode" --config Release | tee -a "$out/c-$mode.log"
  mv "$out/install-$mode" "$out/relocated-$mode"
  cmake -S "$root/sdk/c/consumer-example" -B "$out/consumer-$mode" -DCMAKE_PREFIX_PATH="$out/relocated-$mode" 2>&1 | tee -a "$out/c-$mode.log"
  cmake --build "$out/consumer-$mode" --config Release 2>&1 | tee -a "$out/c-$mode.log"
  ctest --test-dir "$out/consumer-$mode" -C Release --output-on-failure | tee -a "$out/c-$mode.log"
done
mkdir -p "$out/vector-stage/modules/linux-x64"
cp "$root/developer/gold168_kats.json" "$out/vector-stage/"
cp "$out/c-shared/libgold168.so" "$out/vector-stage/modules/linux-x64/"
python -B "$root/sdk/c/check_installed_library.py" "$out/vector-stage" | tee "$out/c-vectors.log"
python -B "$root/desktop/scripts/verify_package.py"
