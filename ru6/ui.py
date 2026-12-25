from pathlib import Path as P
from PIL import Image,ImageDraw
import pod_pages as pages,pod_ui,awtk_ui as W,awtk_strings as T,pod_settings,mod_boot,json
d=P('ru6')
root=d/'rootfs'
raw=root/'release/assets/default/raw'
img=raw/'images/xx'
ui=raw/'ui'
paths=json.loads((d/'layouts.json').read_text())[:9]
def keep(p):paths.append(str(p.relative_to(root)))
def save(n,r):
 p=ui/(n+'.bin')
 b=W.serialize(r);assert W.serialize(W.parse(b))==b
 p.write_bytes(b);keep(p)
def load(n):return W.parse((ui/(n+'.bin')).read_bytes())
for k in ['check','chev']:pod_settings._ink[k]=Image.open(img/('pod_'+k+'.png')).getchannel('A').getbbox()
# Settings rows and the generated C action table must use the same indices.
for page,key in [(pages.LIBRARY_PAGE,'Follow current song'),(pages.BATTERY_PAGE,'Beside battery'),(pages.LED_PAGE,'Charge gradient')]:
 layout=pod_ui.build_page(page)
 assert key.encode() in W.serialize(layout)
 save(page.key,layout)
from splash import install
for path in install(img, P('ru6/wave.png')):
 keep(path)
for page in [pages.IDLE_PAGE,pages.NPSET_PAGE]:save(page.key,pod_ui.build_page(page))
r=load('m1plus_menu')
daily=r.find('pod_daily')
daily.children=[w for w in daily.children if w.name!='pod_dm_head']
daily.h=236
daily.find('pod_dm_card').y=8
daily.find('pod_dm_play').y=166
busy=daily.find('pod_dm_busy')
daily.children.remove(busy)
daily.children.append(busy)
busy.set('sensitive','false')
save('m1plus_menu',r)
new=[]
for down in (False,True):
 # Render both halves on a single 96x40 canvas so the capsule has no seam.
 m=4
 im=Image.new('RGBA',(96*m,40*m))
 g=ImageDraw.Draw(im)
 g.rounded_rectangle((0,0,383,159),radius=80,fill='#454548' if down else '#252527',outline='#565658',width=3)
 g.line((191,34,191,126),fill='#646468',width=3)
 g.ellipse((64,43,123,102),outline='white',width=8)
 g.line((113,93,140,120),fill='white',width=9)
 for y,x in [(56,279),(81,303),(106,273)]:
  g.line((251,y,327,y),fill='white',width=7)
  g.ellipse((x-10,y-10,x+10,y+10),fill='white')
 for i,name in enumerate(['search','settings']):
  p=img/('ru_'+name+('_down' if down else '')+'.png')
  im.resize((96,40),Image.Resampling.LANCZOS).crop((48*i,0,48*i+48,40)).save(p)
  new.append(str(p.relative_to(root)))
for icon in ['ru_back','ru_back_down','ru_dot']:
 size=6 if icon=='ru_dot' else 44
 ico=Image.new('RGBA',(size*4,size*4))
 pen=ImageDraw.Draw(ico)
 if size==6:pen.ellipse((0,0,23,23),fill='white')
 else:pen.line([(103,52),(67,88),(103,124)],fill='#aaaabb' if icon.endswith('down') else 'white',width=10,joint='curve')
 p=img/(icon+'.png')
 ico.resize((size,size),Image.Resampling.LANCZOS).save(p)
 new.append(str(p.relative_to(root)))
for n in ('playing_page','m1plus_radionp'):
 r=load(n);b=r.find('btn_return')
 b.x,b.y,b.w,b.h=0,0,44,44
 for k,v in b.props[:]:
  if k.endswith(':bg_image'):b.remove(k)
 for st in ['normal','pressed','focused','disable','over']:
  b.set('style:'+st+':icon','ru_back'+('_down' if st=='pressed' else ''))
 if n=='playing_page':
  local=r.find('view_local')
  local.children=[w for w in local.children if w.name not in ('ru_art','ru_text','ru_info','ru_dot0','ru_dot1','ru_dot2')]
  for i in range(3):
   t=W.Widget('image',143+i*14,19,6,6,[('name','ru_dot'+str(i)),('image','ru_dot'),('draw_type','default'),('sensitive','false'),('clickable','false'),('focusable','false'),('opacity','84' if i else '255')])
   local.children.insert(-2,t)
  old=r.find('slide_indicator')
  for k in ['visible','sensitive','focusable']:old.set(k,'false')
  old.w=old.h=0
  def box(key,x,y,w,h):
   a=r.find(key)
   a.x,a.y,a.w,a.h=x,y,w,h
  box('img_playcover',38,48,244,244)
  box('img_np_shadow',16,26,288,288)
  box('img_mqa',246,14,58,16)
  box('np_lyrics',28,44,264,260)
  box('view_lrc',28,44,264,260)
  for key in ['np_i_scroll','np_n_scroll']:box(key,0,44,320,292)
  for key in ['btn_fav','btn_more','np_lyrics_full']:r.find(key).y=304
  box('scrlabel_title',28,304,182,24)
  box('scrlabel_artist',28,328,182,20)
  box('view_buttons',0,397,320,53)
  for w in r.find('view_buttons').children:
   if w.h==58:w.h=53
   if w.name=='image_wait':w.y=1
 save(n,r)
p=raw/'strings/ru_RU.bin'
items=dict(T.load(p))
items.update({'Composers':'Исполнители','Track info':'Сведения'})
for key in ('bootvol_memory','navigation_all','player_abrepeat','playmode_shuffle',
            'pset_digital','sset_netservice','sset_system','system_scrotate','usbmode_storge'):
 value=items[key].strip()
 items[key]=value[0].upper()+value[1:]
items.update({'sset_atmosphereled':'Подсветка LED',
              'playset':'Воспроизведение',
              'ru_empty_first':'Батарея разряжена.', 'Beside battery':'Заряд рядом', 'Charge gradient':'Цвет по заряду', 'Follow current song':'К треку в списке'})
p.write_bytes(T.serialize(sorted(items.items())))
removed=['release/assets/default/raw/ui/m1plus_'+n+'.bin' for n in ('ipod','tape','tapetheme','vinyl','vinyl_white','vinylrec','vinyltheme','vu','dispmode')]
(d/'changes.json').write_text(json.dumps([paths,new,removed]))
