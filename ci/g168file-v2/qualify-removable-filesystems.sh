#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
out="$1"
mkdir "$out"
mount="$out/mounted"
mkdir "$mount"
for fs in vfat exfat; do
    image="$out/$fs.img"
    truncate -s 128M "$image"
    if [[ "$fs" == vfat ]]; then mkfs.vfat -F 32 "$image" > "$out/$fs.log"; else mkfs.exfat "$image" > "$out/$fs.log"; fi
    sudo mount -t "$fs" -o "loop,uid=$(id -u),gid=$(id -g),umask=077" "$image" "$mount"
    trap 'sudo umount "$mount" || true' EXIT
    findmnt -n -o FSTYPE,TARGET "$mount" | tee -a "$out/$fs.log"
    (cd "$root/desktop"; python -B - "$mount" <<'PY'
from pathlib import Path
import os, sys
from app.file_vault import process, VaultError
d=Path(sys.argv[1])
pw='generated removable filesystem acceptance password'
source=d/'original'; encrypted=d/'cipher.g168'; restored=d/'restored'; rival=d/'rival.g168'
data=os.urandom(2*1024*1024+17)
source.write_bytes(data)
try:
    os.link(source,d/'unexpected-hard-link')
except OSError:
    print('PASS: filesystem does not support hard links')
else:
    raise AssertionError('Expected hard-link-free filesystem')
process(source,encrypted,pw,profile=20)
assert encrypted.read_bytes()[:9]==b'G168FILE\x02'
process(encrypted,restored,pw,decrypt=True)
assert restored.read_bytes()==source.read_bytes()==data
print('PASS: v2 encryption and decryption on actual mounted filesystem')
def progress(done,total):
    if done: rival.write_bytes(b'preserve existing file')
try:
    process(source,rival,pw,progress=progress)
except (FileExistsError,VaultError): pass
else: raise AssertionError('Unexpected overwrite')
assert rival.read_bytes()==b'preserve existing file'
assert not list(d.glob('.gold168-part-*'))
print('PASS: race no-clobber, temporary-file cleanup')
PY
    ) | tee -a "$out/$fs.log"
    sudo umount "$mount"
    trap - EXIT
    rm "$image"
done
