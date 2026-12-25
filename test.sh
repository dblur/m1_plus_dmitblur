#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$PWD
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
cd "$(cat work/latest)"
. ru6/env
cmp ru6/out/update.bin "$root/dist/update.bin"
python upstream/tools/fwtool.py verify ru6/out/update.bin
python - <<'PY'
from ru6.splash import verify
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from tarfile import open as archive
with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    with archive('ru6/out/update.bin', 'r:') as pkg:
        sq = folder / 'root.sq'
        sq.write_bytes(pkg.extractfile('recovery-update/rootfs.squashfs').read())
    def get(name):
        return check_output(['unsquashfs', '-cat', str(sq), name])
    init = 'etc/init.d/S11logo_display_shell'
    assert get(init) == (Path('upstream/work/stock/rootfs') / init).read_bytes()
    for name in ['logo.jpg', 'logo180.jpg', 'shutdown.png']:
        (folder / name).write_bytes(get('release/assets/default/raw/images/xx/' + name))
    verify(folder)
PY
python ru6/check_ru.py
python ru6/check_extra.py
python upstream/test/patch.py "$PWD/ru6" home keyspower coverflow search/embed_tests keyboard/password_tests albums/taps_list_tests dailymix/job_tests dailymix/library_tests dailymix/draw_tests
python ru6/check_glance.py
python upstream/test/patch.py "$PWD/ru6" volume battery tracklamp/hook_tests tracklamp/colour_tests tracklamp/theme_tests tracklamp/pause_tests tracklamp/setting_tests artists/artists_tests
