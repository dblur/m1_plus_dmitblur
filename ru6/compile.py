from pathlib import Path as P
import pod,sys,shutil,copy,json,workflow,awtk_ui as W,awtk_strings as T
from PIL import Image
import pod_settings
d=P('ru6')
raw=P('release/assets/default/raw')
orig=d/'release-tree'/raw
target=d/'rootfs'/raw
for k in ['check','chev']:
 pod_settings._ink[k]=Image.open(orig/'images/xx'/f'pod_{k}.png').getchannel('A').getbbox()
sys.argv=['pod.py','ru6','--tag','V2.1zRUN']
pod.main()
shutil.copytree(orig,target,dirs_exist_ok=True)
menu=target/'ui/m1plus_menu.bin'
r=W.parse(menu.read_bytes())
header=W.Widget('view',0,0,320,50,[('name','ru3_header'),('visible','false'),('sensitive','false')])
for index,key in enumerate(('search','settings')):
 props=[('name','btn_'+key),('enable','true'),('style','img_btn_style')]
 for state in ('pressed','normal','over'):
  props.append(('style:'+state+':icon','ru_'+key+('_down' if state=='pressed' else '')))
 props.append(('dirty_rect_tolerance','7'))
 header.children.append(W.Widget('button',212+48*index,0,48,50,props))
r.find('pod_cache_pill').y+=40
r.children.insert(1,header)
menu.write_bytes(W.serialize(r))
layouts=[]
for p in sorted((target/'ui').rglob('*.bin')):
 if b'kb_k25' not in p.read_bytes():continue
 layouts.append(str(p.relative_to(d/'rootfs')))
 r=W.parse(p.read_bytes())
 pad=r.find('kb_pad')
 assert pad and r.find('kb_k25') and not r.find('kb_k26')
 for i in range(26,33):
  key=copy.deepcopy(r.find('kb_k25'))
  key.set('name',f'kb_k{i}');key.set('text','');key.set('visible','false');key.set('sensitive','false')
  pad.children.insert(i,key)
 p.write_bytes(W.serialize(r))
 assert W.serialize(W.parse(p.read_bytes()))==p.read_bytes()
p=target/'strings/ru_RU.bin'
items=dict(T.load(p))
titles={'Made for You':'Для тебя','Recently Played':'Недавно слушали','Daily Mix':'Микс дня','All System Settings':'Система','Playback Settings':'Воспроизведение','Home Screen':'Главная','space':'Пробел','Search':'Поиск','Open Shanling Home':'Меню Shanling'}
assert titles.keys()<=items.keys()
items.update(titles)
p.write_bytes(T.serialize(list(items.items())))
assert dict(T.load(p))==items
assert len(layouts)==9
(d/'layouts.json').write_text(json.dumps(layouts))
