from pathlib import Path as P
import json,sys,subprocess,tempfile,hashlib,tarfile,struct,io
import package as B
assert __debug__
d=P('ru6')
base=P('upstream-release.bin').read_bytes()
assert B.sha(base)=='f4d4ce5e9ff0324b2fd7d20c0cb2844c8f8063d8d2e5b925f608140ec57e9485'
rel,_=B.inspect(base,b'V2.1-1.13.0')
assert rel[B.ROOT]==(d/'up.sq').read_bytes()
stock=B.read_stock(P('upstream/firmware/M1 Plus Firmware V2.3.bin'))
src,ofs=B.inspect(stock)
assert src[B.KERNEL]==rel[B.KERNEL]
raw=B.RAW
paths=['release/bin/demo',raw+'strings/ru_RU.bin',raw+'ui/m1plus_menu.bin']
mods,new,removed=json.loads((d/'changes.json').read_text())
paths=list(dict.fromkeys(paths+mods))
changes={n:(d/'rootfs'/n).read_bytes() for n in paths}
# Use Shanling's built-in splash path in both orientations, even after an SD-card override.
init='etc/init.d/S11logo_display_shell'
paths.append(init)
changes[init]=(P('upstream/work/stock/rootfs')/init).read_bytes()
assert B.sha(changes[init])=='7deb9c95aae3d3d988a22b79bcffbf5b3c42d883f7cabf100348fe69ce93cfcb'
pf=(d/'up.pf').read_bytes()
changed,saved=B.modify(pf,changes)
assert B.modify(changed,saved)[0]==pf
assert all(saved[n]==(d/'release-tree'/n).read_bytes() for n in paths)
head,data=B.modify(changed,dict.fromkeys(removed,b''))[0].split(B.SEP,1)
head=b'\n'.join(l for l in head.splitlines() if l.split()[0].decode() not in removed)
for n in new:
 body=(d/'rootfs'/n).read_bytes()
 assert n.encode()+b" " not in head
 head+=f"\n{n} R 1795748679 664 0 0 {len(body)} {len(data)} 0".encode()
 data+=body
changed=head+B.SEP+data
for n in ('m1plus_cover' ,'m1plus_albums','m1plus_album','m1plus_dailymix','m1plus_playlists'):
 p=d/'rootfs'/raw/'ui'/(n+'.bin')
 assert p.read_bytes()==(d/'release-tree'/raw/'ui'/p.name).read_bytes()
with tempfile.TemporaryDirectory() as tmp:
 t=P(tmp); empty=t/'empty';empty.mkdir()
 f=t/'new.pf';f.write_bytes(changed)
 sq=t/'new.sq'
 B.run('mksquashfs',empty,sq,'-pf',f,'-noappend','-processors','5','-no-xattrs','-tailends','-comp','lzo','-Xcompression-level','9','-b','131072','-mkfs-time','1795760764','-root-uid','0','-root-gid','0','-root-mode','755','-root-time','1795748771','-no-progress')
 print('rootfs',sq.stat().st_size,'stock',len(src[B.ROOT]))
 assert sq.stat().st_size<=len(src[B.ROOT])
 root=sq.read_bytes().ljust(len(src[B.ROOT]),b'\0')
 tag=b'V2.1zRUN'
 blob=B.write_package(stock,src,ofs,root,tag)
 dst,offsets=B.inspect(blob,tag)
 assert offsets==ofs and dst[B.KERNEL]==src[B.KERNEL] and len(blob)==len(stock)
 sq.write_bytes(dst[B.ROOT])
 B.run('unsquashfs','-processors','2','-no-progress','-pf',t/'verify',sq)
 def contents(pf):
  head,data=pf.split(B.SEP,1);out={}
  for l in head.splitlines():
   v=l.split();assert v[0] not in out
   if v[1]==b'R':
    off=int(v[7]);v[7]=B.sha(data[off:off+int(v[6])])
   out[v[0]]=v
  return out
 actual=contents((t/'verify').read_bytes())
 assert actual==contents(changed)
 old=contents(pf)
 assert set(old)-set(actual)=={n.encode() for n in removed}
 assert set(actual)-set(old)=={n.encode() for n in new}
 assert {n.decode() for n in old.keys() & actual.keys() if old[n]!=actual[n]}<=set(paths)
 print('removed',removed,'added',new)
 print('verified all',len(changed.split(B.SEP,1)[0].splitlines()),'paths and metadata; changed',paths)
 print('SHA256',B.sha(blob))
 (d/'out').mkdir(exist_ok=True)
 (d/'out/update.bin').write_bytes(blob)
