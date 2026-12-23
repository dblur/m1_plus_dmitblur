import os,sys,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path('upstream/test').resolve()))
import patch
h=patch.load('harness','upstream/test/pod/harness.py')
h.init(str(Path('ru6').resolve()))
kb=h.sibling('keyboard')
se=h.sibling('search')
def ru(m):
 m.locale=m.alloc(8);m.u.mem_write(m.locale,b'RU\0ru\0\0\0')
 return m
alpha='йцукенгшщзхъфывапролджэячсмитьбюё'
m=ru(kb.keyboard_machine())
assert kb.kopen(m)==0
assert ''.join(kb.keys(m))==alpha.upper(),kb.keys(m)
assert all(kb.FONT.glyph(c) for c in alpha+alpha.upper())
for layer in [alpha.upper(),alpha]:
 assert ''.join(kb.keys(m))==layer
 boxes=[]
 for k in [f'kb_k{i}' for i in range(33)]+['kb_del','kb_shifton' if layer.isupper() else 'kb_shift']:
  x,y,w,t=kb.geo(m,k)
  assert 0<=x<x+w<=320 and 0<=y<y+t<=180 and kb.shown(m,k)==(1,1),(k,x,y,w,t,kb.shown(m,k))
  for a,b,c,d in boxes:assert x>=c or a>=x+w or y>=d or b>=y+t
  boxes.append((x,y,x+w,y+t))
 if layer.isupper():kb.press(m,'kb_shifton')
kb.typ(m,'ночьё')
assert kb.field(m)=='ночьё',kb.field(m)
kb.press(m,'kb_del')
assert kb.field(m)=='ночь'
kb.press(m,'kb_lang')
assert kb.keys(m)[0]=='q'
kb.typ(m,'abc')
assert kb.field(m)=='ночьabc'
kb.press(m,'kb_lang')
kb.typ(m,'ю'*30)
kb.press(m,'kb_del')
kb.typ(m,'ё')
submitted=[c[1].encode("latin1") for c in kb.press(m,'kb_go') if c[0]=='atoi']
assert submitted==[('ночьabc'+'ю'*25+'ё').encode()],submitted
print('RU6: 33 key positions, upper/lower, UTF-8 deletion, EN switch, 63 byte limit OK')
m=ru(se.page_machine([('Ночная Ёлка','А','Б'),('День','А','Б')],[],[]))
assert m.call(h.PSYMS['search_open'],count=40000000)==0
se.settle(m)
kb.typ(m,'Елка')
se.ticks(m)
assert se.titles(m)==['Ночная Ёлка'],se.titles(m)
print('RU6: embedded search Елка -> Ночная Ёлка OK')
home=h.sibling('home')
page=h.pod_pages.PAGES[0]
m=home.menu_machine(page)
ui=h.awtk_ui.parse(Path('ru6/rootfs/release/assets/default/raw/ui/m1plus_menu.bin').read_bytes())
for n in ['btn_search','btn_settings','ru3_header']:
 assert ui.find(n)
 m.widgets[n]=m.alloc(0x180)
home.boot(m)
m.top_main=home.HOME_WIN
m.call(h.PSYMS['hm_open'],count=5000000)
assert ('widget_move',m.widgets['pod_listview'],0,50) in m.calls
assert ('widget_set_visible',m.widgets['ru3_header'],1) in m.calls
for n,fn in [('btn_search','ru3_search'),('btn_settings','on_settings')]:
 assert m.bound[(m.widgets[n],0x10c)][0]==h.PSYMS[fn]
print('RU6: home navbar, search, settings bindings and no grid back button OK')
dm=h.sibling('dailymix')
songs,rr=dm.library()
mw=dm.DM(bar=True)
mw.widgets['ru3_header']=mw.alloc(0x180)
dm.stock_world(mw,songs,*dm.history(songs,rr))
mw.fs[dm.MIX]=dm.mix_file();mw.fs[dm.ART]=dm.art_file()
mw.start_dm();mw.relayout()
rows=[mw.y_of(r) for r in mw.rows if mw.is_visible(r)]
assert mw.up() and mw.y_of(mw.daily)==0 and min(rows)==dm.D.DM_SEC_H,(mw.y_of(mw.daily),rows)
assert mw.vh()==len(rows)*52+dm.D.DM_SEC_H+dm.O['MB_PAD']
print('RU6: Daily Mix first, menu rows and minibar padding OK')
assert not ui.find('ru3_grid') and not ui.find('ru3_title')
np=h.sibling('nowplaying')
m=np.NowMachine();m.page()
sv=m.widget('slide_view')
marks=[m.widget('ru_dot'+str(i)) for i in range(3)]
m.init()
for page in (0,1,2,1,0):
 if page or m.props.get((sv,'value')):
  m.props[sv,'value']=page
  m.call(h.PSYMS['np_on_page'],a0=sv)
 for i,w in enumerate(marks):
  assert [c[2] for c in m.calls if c[:2]==('widget_set_opacity',w)][-1]==(255 if i==page else 84)
print('MIPS: page markers 0/1/2/1/0 OK')
import struct
assert not set(['ipod_open','tape_open','vinyl_open','vupage_open','ru3_grid']) & h.PSYMS.keys()
menu=h.sibling('menu')
assert 'Pod' not in menu.shown_order(menu.open_menu(b'1k25\n'))
assert 'Pod' not in menu.extras()[1]
print('Pod absent in saved menu and Extras, all four entry points removed')
wd=dm.world()
m=dm.fresh(wd)
samples=[(255,0,0),(0,255,0),(0,0,255)]
for title,color in zip(dm.X.top_albums(wd[5],wd[6]),samples):
 artist=next(s['artist'] for s in wd.songs if s['album']==title)
 file=h.art_file(dm.key_of(artist,title))
 m.files[file]=1024;m.present.add(file)
 m.images['file://'+file]=(8,8,bytes([*color,255])*64)
dm.run_job(m)
b=m.fs[dm.ART]
colors=[struct.unpack_from('<H',b,16+2*(46*296+48+68*i))[0] for i in range(3)]
assert colors==[63488,2016,31],(colors,m.loads)
assert len(dm.mix_paths(m))==25
print('Mix with 3 cached covers: RGB565 checks OK, 25 songs')
import mod_nowplaying as mn
p=Path('ru6/rootfs/release/assets/default/raw/ui/playing_page.bin')
r=h.awtk_ui.parse(p.read_bytes())
mn.check_touch(r)
from itertools import combinations
def check(names):
 ws=[r.find(n) for n in names.split()]
 for a in ws:
  assert 0<=a.x<a.x+a.w<=320 and 0<=a.y<a.y+a.h<=450,a.name
 for a,b in combinations(ws,2):
  assert a.x+a.w<=b.x or b.x+b.w<=a.x or a.y+a.h<=b.y or b.y+b.h<=a.y,(a.name,b.name)
for page in ['img_playcover scrlabel_title scrlabel_artist btn_more btn_fav','np_lyrics np_lyrics_full img_mqa','np_i_scroll','np_n_scroll']:
 check('btn_return ru_dot0 ru_dot1 ru_dot2 slider_play label_playtime np_center label_playlen view_buttons '+page)
assert all(not r.find(n) for n in ['ru_art','ru_text','ru_info'])
assert all(r.find('ru_dot'+str(i)).get('sensitive')=='false' for i in range(3))
assert mn.hit(r,(0,0,320,450),22,22).name=='btn_return'
assert not ui.find('pod_dm_head') and ui.find('pod_daily').h==236
assert not b'Display Mode' in (p.parent/'m1plus_npset.bin').read_bytes()
print('Playback geometry, touch targets, settings and mix OK')
pm_src=Path('upstream/test/pod/playmore.py').read_text()
pm_src='\n'.join(l for l in pm_src.splitlines() if not any("self.handlers[PSYMS['"+n+"']]" in l for n in ('tape_open','vinyl_open','vupage_open')))
import types
pm=types.ModuleType('pmru');pm.__file__=str(Path('upstream/test/pod/playmore.py').resolve())
exec(compile(pm_src,pm.__file__,'exec'),pm.__dict__)
m=pm.PM();assert m.open()==0
assert m.shown()==[4,5,2,7],m.shown()
m.click_more();assert m.shown()==pm.PAGE2
m.click_back();assert m.shown()==[4,5,2,7]
print('Playback menus and return OK')
