set -eu
. ru6/env
cp demo.orig ru6/rootfs/release/bin/demo
cp -R upstream/work/stock/rootfs/release/assets ru6/rootfs/release/
python -c 'import mod_space;mod_space.zero_pdr("ru6/rootfs")'
python upstream/tools/mod_battery.py ru6 ru6
python ru6/compile.py
python -c 'import mod_lockscreen as l,mod_nowplaying as n;n.patch_markers("ru6");l.patch_cover_src("ru6",l.COVER_SIZE);l.patch_date_names("ru6")'
python -c 'import workflow as w,json;open("ru6/build.json","w").write(json.dumps(dict(build_sources=w.build_source_key(),tag="V2.1zRUH",demo_sha256=w.sha("ru6/rootfs/release/bin/demo"),elf_sha256=w.sha("ru6/podbuild/patch.elf"))))'
python ru6/ui.py
