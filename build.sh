#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$PWD
revision=923d1ce69eafbff23148c08f97412a5096e5de94
for tool in git python unsquashfs mksquashfs; do command -v "$tool" >/dev/null; done
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE PYTHONPATH
python - <<'PY'
from pathlib import Path
from hashlib import sha256
from ru6.package import STOCK
import sys
assert __debug__ and sys.version_info[:2] == (3, 12)
for name, digest in [('stock.bin', STOCK), ('upstream.bin', 'f4d4ce5e9ff0324b2fd7d20c0cb2844c8f8063d8d2e5b925f608140ec57e9485')]:
    if sha256((Path('inputs') / name).read_bytes()).hexdigest() != digest:
        sys.exit('Wrong firmware file: ' + name)
PY
mkdir -p work dist
dir=$(mktemp -d "$root/work/build.XXXXXXXX")
printf 'Workspace %s\n' "$dir"
cd "$dir"
mkdir -p upstream ru6/rootfs/release/bin ru6/podbuild
git -C "$root/inputs/upstream" archive --format=tar "$revision" > source.tar
tar xf source.tar -C upstream
git -C upstream init -q
(cd upstream && git apply --whitespace=error "$root/ru6.patch")
cp -R "$root/ru6/." ru6/
cp "$root/assets/wave.png" ru6/
cp "$root/inputs/stock.bin" 'upstream/firmware/M1 Plus Firmware V2.3.bin'
cp "$root/inputs/upstream.bin" upstream-release.bin
python upstream/tools/fwtool.py unpack 'upstream/firmware/M1 Plus Firmware V2.3.bin' upstream/work/stock
cp -R upstream/work/stock/rootfs/usr ru6/rootfs/
cp upstream/work/stock/rootfs/release/bin/demo demo.orig
tar xOf upstream-release.bin recovery-update/rootfs.squashfs > ru6/up.sq
unsquashfs -no-progress -pf ru6/up.pf ru6/up.sq
unsquashfs -no-progress -d ru6/release-tree ru6/up.sq release/assets/default/raw release/bin/demo etc/init.d/S11logo_display_shell
sh ru6/build.sh
python ru6/pack.py
python upstream/tools/fwtool.py verify ru6/out/update.bin
cd "$root"
printf '%s\n' "$dir" > work/latest
cp "$dir/ru6/out/update.bin" dist/
(cd dist && python -c 'import hashlib,pathlib;print(hashlib.sha256(pathlib.Path("update.bin").read_bytes()).hexdigest()," update.bin")' > SHA256SUMS)
cat dist/SHA256SUMS
