"""Execute the packaged MIPS volume handlers with stubbed panel I/O."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path('upstream/test').resolve()))
import patch

h = patch.load('harness', 'upstream/test/pod/harness.py')
h.init(str(Path('ru6').resolve()))
v = h.sibling('volume')


class Panel(v.VM):
    def _hook(self, u, address, size, data):
        if address in (0x4e7138, 0x4e7514):
            self.panel.append('on' if address == 0x4e7138 else 'off')
            u.reg_write(v.UC_MIPS_REG_PC, u.reg_read(v.UC_MIPS_REG_RA))
            return
        super()._hook(u, address, size, data)


def player(**kwargs):
    m = Panel(('home_page',), page_widgets=False, volume=41, maxv=100, **kwargs)
    m.panel = []
    m.handlers[0x4e7138] = "enable_fb"
    m.handlers[0x4e7514] = "disable_fb"
    m.handlers[v.pod.FUNCTIONS["window_manager_check_and_layout"][2]] = "window_manager_check_and_layout"
    m.screen(False)
    m.play_status = 2
    m.setword(v.D['LIGHTNESS'][0], 75)
    return m


m = player()
v.press(m)
assert m.panel == ['on'] and v.hud_text(m) == ['42']
assert m.advance(50) and ('toolSetBackLight', 31) in m.calls
assert v.hud_paint(m)[1][0][1:] == (0, 0, 320, 480)
v.press(m, v.KEY_DOWN_)
assert v.hud_text(m) == ['41'] and len(m.active) == 1
for frame in range(5):
    assert m.advance(50)
assert v.hud_paint(m)[1][-1][1:] == (60, 299, 82, 6)
assert not m.advance(1249) and m.advance(1250)
assert m.panel == ['on', 'off'] and not m.active
assert ('toolSetBackLight', 0) in m.calls
m = player()
v.press(m)
m.screen(True)
m.call(v.PSYMS['volume_wake'])
assert not m.advance() and m.panel == ['on']
v.press(m)
assert m.words()[0] == 43 and m.props[(v.hud(m), 'h')] == 42
for status in (1, 3):
    m = player()
    m.play_status = status
    v.press(m)
    assert not m.panel and m.words()[0] == 42
m = player(timer_fail=True)
v.press(m)
assert not m.panel and not m.active
print('Volume glance: playback, animation, repeat, timeout, wake, pause, stop and timer failure OK')

b = h.sibling('battery')
m = b.machine()
m.fs['/mnt/data/m1plus/battery-side'] = b'1\n'
for name in (b.LEVEL, b.BOLT, b.BOLT_S):
    m.widget(name)
for key in ('POWER_EXT', 'PMUCHARGE_STATUS'):
    m.setword(v.D[key][0], 1)
for ms, opacity in [(2000, 110), (3000, 255)]:
    m.clock = ms
    b.tick(m)
    assert ('widget_set_opacity', m.widgets[b.BOLT], opacity) in m.calls
    assert (m.widgets[b.LABEL], '87') in b.texts(m)
    assert m.props[(m.widgets[b.LABEL], 'x')] == 253
print('Battery position and charging pulse OK')

lamp = h.sibling('tracklamp')
for level, expected in [(0,(17,0,0)), (50,(9,9,0)), (100,(0,17,0))]:
    m = lamp.machine(saved=None)
    m.fs['/mnt/data/m1plus/charge-gradient'] = b'1\n'
    m.screen(False)
    m.setword(lamp.EXT, 1)
    m.setword(v.D['POWER_CAPACITY'][0], level)
    lamp.run(m, 1200)
    assert lamp.lamp(m) == expected, lamp.lamp(m)
    m.setword(lamp.EXT, 0)
    lamp.run(m, 1500)
    assert lamp.lamp(m) == (0, 0, 0)
print('Charger LED gradient and disconnect OK')

albums = h.sibling('albums')
for enabled, status, match in [(True,2,True),(False,2,True),(True,3,True),(True,2,False)]:
    for artist in [False, True]:
        m = h.artists_machine(artists=tuple(f'Artist {i:02}' for i in range(30))) if artist else albums.albums_machine()
        if enabled:
            m.fs['/mnt/data/m1plus/follow-song'] = b'1\n'
        m.play_status = status
        m.play([m.record(album='Album 25', artist='Artist 25' if match else 'Missing')], 0)
        if artist:
            m.call(h.PSYMS['artists_open'], count=5000000)
            off = m.s32(m.widgets['artists_scrollview'] + h.O['SC_YOFF'])
        else:
            albums.open_grid(m)
            off = albums.scroll_of(m)
        assert (off > 0) == (enabled and status == 2 and match), (artist, enabled, status, match, off)
print('Album and artist navigation OK')
