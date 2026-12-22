#!/usr/bin/env bash
set -euo pipefail
build=$(cd "$1" && pwd)
root=$(cd "$(dirname "$0")/../.." && pwd)
out="$build/installed-acceptance"
mkdir "$out"
report="$out/installed-qualification.json"
manifest="$build/POSIX-PORTABLE-MANIFEST.json"
archive="$build/GOLD168-1.1-Portable.tar.gz"
if [[ $(uname -s) == Linux ]]; then
    if dpkg-query -W -f='${Status}' gold168 2>/dev/null | grep -q 'install ok installed'; then
        echo 'Pre-existing installation; refusing to replace' >&2; exit 1
    fi
    deb="$build/installer/GOLD168-1.1-Linux-amd64.deb"
    trap 'sudo dpkg -r gold168 >> "$out/uninstall.log" 2>&1 || true' EXIT
    sudo dpkg -i "$deb" | tee "$out/install.log"
    test "$(dpkg-query -W -f='${Version}' gold168)" = 1.1.0
    test -f /usr/share/applications/gold168.desktop
    xvfb-run -a /opt/gold168/GOLD168 --qualification-report "$report"
    python -B "$root/desktop/scripts/posix_bundle.py" verify /opt/gold168 "$manifest" "$report" "$archive" > "$out/installed-gate.json"
    sudo dpkg -r gold168 | tee "$out/uninstall.log"
    trap - EXIT
    test ! -e /opt/gold168/GOLD168
    test ! -e /usr/share/applications/gold168.desktop
    printf '%s\n' '{"status":"PASS","scope":"Hosted DEB normal install and non-root GUI launch, payload integrity and remove"}' > "$out/summary.json"
else
    dmg="$build/installer/GOLD168-1.1-macOS-arm64.dmg"
    scratch=$(mktemp -d "$out/mount-work.XXXXXX")
    mount="$scratch/mounted"
    app="$HOME/Applications/GOLD168.app"
    mkdir -p "$HOME/Applications" "$mount"
    [[ ! -e "$app" && ! -L "$app" ]] || { echo 'Pre-existing app; refusing to overwrite' >&2; exit 1; }
    owned=0
    mounted=0
    cleanup() {
        if [[ $mounted == 1 ]]; then hdiutil detach "$mount" >> "$out/cleanup.log" 2>&1 || true; fi
        if [[ $owned == 1 ]]; then rm -rf -- "$app"; fi
        rmdir "$mount" "$scratch" 2>/dev/null || true
    }
    trap cleanup EXIT
    hdiutil verify "$dmg" > "$out/dmg-verify.log"
    hdiutil attach -readonly -nobrowse -mountpoint "$mount" "$dmg" > "$out/attach.log"
    mounted=1
    owned=1
    ditto "$mount/GOLD168.app" "$app"
    hdiutil detach "$mount" > "$out/detach.log"
    mounted=0
    test "$(/usr/libexec/PlistBuddy -c 'Print CFBundleShortVersionString' "$app/Contents/Info.plist")" = 1.1.0
    python -B -c 'import subprocess,sys; subprocess.run(sys.argv[1:], timeout=180, check=True)' "$app/Contents/MacOS/GOLD168" --qualification-report "$report"
    python -B "$root/desktop/scripts/posix_bundle.py" verify "$app/Contents/Resources/GOLD168" "$manifest" "$report" "$archive" > "$out/installed-gate.json"
    rm -rf -- "$app"
    owned=0
    test ! -e "$app"
    printf '%s\n' '{"status":"PASS","scope":"Hosted copy from verified DMG into user Applications, direct app launch, payload integrity and removal; not Gatekeeper or notarisation"}' > "$out/summary.json"
fi
cat "$out/summary.json"
