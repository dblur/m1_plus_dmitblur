from pathlib import Path
import sys
sys.path.insert(0,str(Path('upstream/test').resolve()))
import patch
from PIL import Image
h=patch.load('harness','upstream/test/pod/harness.py')
h.init(str(Path('ru6').resolve()))
raw=Path(h.WORK)/'rootfs/release/assets/default/raw'
import pod_settings,preview_dailymix as preview
def png(name):return Image.open(raw/'images/xx'/(name+'.png')).convert('RGBA')
for name in ['check','chev']:pod_settings._ink[name]=png('pod_'+name).getchannel('A').getbbox()
preview.disc=lambda pressed=False:png('dm_disc_down' if pressed else 'dm_disc')
ctx=h.Ctx(h.WORK)
h.sibling('wifipage').other_tests(ctx)
h.sibling('dailymix').preview_tests(ctx)
print('Using PNGs from packaged assets: Wi-Fi and mix preview',ctx.passed,ctx.failed)
assert not ctx.failed
menu=h.awtk_ui.parse((raw/'ui/m1plus_menu.bin').read_bytes())
bar=menu.find('ru3_header')
pill=menu.find('pod_cache_pill')
assert (bar.x,bar.y,bar.w,bar.h)==(0,0,320,50)
assert (pill.x,pill.y,pill.w,pill.h)==(12,bar.y+bar.h,296,40)
assert pill.get('visible')=='false' and pill.get('sensitive')=='false'
assert [c.name for c in pill.children]==['pod_cover_prog','pod_cache_track','pod_cache_fill','pod_cache_x']
print('RU3 cache pill aligned under the 50px navbar OK')
