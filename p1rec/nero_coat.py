"""Isolate Nero's coat from the standard Monoceros after nero_actor.py."""
from pathlib import Path
import sys,struct,zlib,shutil
import numpy as np
sys.path[:0]=['work72','work33','gd','.']
from sk import SK
from dump import cell
import bfresw as bw

V=Path('/mnt/user-data/uploads/131072/romfs')
M=Path('out143/04007EF01F8AE000/Mods/romfs')
table=M/'GameData/AssetTable.bin'
bak=Path('p1rec/bak_nerocoat')/table.name
bak.parent.mkdir(exist_ok=True)
if not bak.exists(): shutil.copy2(table,bak)
def read(ext): return bw.zread(V/f'Character/BD/269a/BD_269a.{ext}.zst')
d,m=read('bfres'),read('matb')
_,o,n=bw.bfres_bntx(d)
x=d[o:o+n]
bx=bw.bntx_parse(x)
assert bw.bntx_build(bx)==x
t=bx['texs'][0]
assert t.name==b'HB_269a_BC' and t.fmt==0x3406
for lv in range(t.mips):
    a=bw.astc_decode(bw.level_blocks(t,lv)).copy()
    rgb=a[:,:,:3].astype(float)
    l=rgb.mean(2,keepdims=True)
    # Bluish graphite on the light coat, pine green on warm ornamental markings.
    mark=np.clip((rgb[:,:,:1]-rgb[:,:,2:3]+2)/7,0,1)*np.clip((207-l)/26,0,1)
    base=np.maximum(0,(l-135)*.41)+np.maximum(0,l-211)*.78
    color=(base+[2,5,9])*(1-mark)+np.clip(l/165,0,1)*[13,57,43]*mark
    a[:,:,:3]=np.rint(color).astype(np.uint8)
    t.data=bw.put_level_blocks(t.data,t,lv,bw.astc_encode(a,quality='-medium'))
def rename(b): return b.replace(b'269a',b'269n')
for tex in bx['texs']: tex.name=rename(tex.name)
bx['fname']=rename(bx['fname'])
bx['order']=list(map(rename,bx['order']))
model=rename(bw.bfres_replace_bntx(d,bw.bntx_build(bx)))
def key(s):
    return struct.pack('<II',0x6efe499e ^ zlib.crc32(s+bytes(13)),zlib.crc32(b'HB_'+s))
assert m.count(key(b'269a'))==3
mat=rename(m.replace(key(b'269a'),key(b'269n')))
assert mat.count(key(b'269n'))==3
_,start,length=bw.bfres_bntx(model)
check=bw.bntx_parse(model[start:start+length])
assert [t.data for t in check['texs']]==[t.data for t in bx['texs']]
assert b'269a' not in model+mat
for lv in range(t.mips):
    assert bw.astc_decode(bw.level_blocks(check['texs'][0],lv))[:,:,:3].mean()<65
def targets(h):
    for i in range(h.i['count']):
        r=h.i['rows']+i*h.t['rs']
        cond=cell(h.K,r,h.F[0])
        if any(tag in str(cond) for tag in ('RID_FW_Nero','AID_動物_FW_Nero')):
            if cell(h.K,r,h.F[5]): yield r
h=SK(bak)
rows=list(targets(h))
assert len(rows)==10,len(rows)
for r in rows:
    assert cell(h.K,r,h.F[5])=='BD_269a'
    h.K.set_ptr(r+h.F[5][3],('s','BD_269n'))
out=h.K.encode()
assert table.read_bytes() in (bak.read_bytes(),out)
for ext,blob in [('bfres',model),('matb',mat)]:
    path=M/f'Character/BD/269n/BD_269n.{ext}.zst'
    assert not path.exists() or bw.zread(path)==blob
    bw.zwrite(path,blob)
table.write_bytes(out)
h=SK(table)
assert list(targets(h))==rows and all(cell(h.K,r,h.F[5])=='BD_269n' for r in rows)
print('Verified 10 Nero model bindings and 11 coat levels')
