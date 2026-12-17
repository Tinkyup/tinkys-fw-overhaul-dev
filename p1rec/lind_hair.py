"""After nero_hub.py. Private rear hair mesh for playable mounted High Savant Lind."""
import sys, struct, shutil, zstandard, hashlib
from pathlib import Path
import numpy as np
sys.path[:0]=['capework','work72','work33','gd','.']
import mount_variant as mv, skl, vtx
from sk import SK
from dump import cell
from transplant import Merger
from isfile import IsFile
M=Path('out143/04007EF01F8AE000/Mods/romfs')
V=Path('/mnt/user-data/uploads/131072/romfs')
src,new='HR_164','HR_16l'
mv.SRC=str(V/'Character/HR')+'/'
mv.learn(src)
mv.SRCNAME[new]=src
assert not (V/'Character/HR/16l').exists()
d=skl.load(V/'Character/HR/164/HR_164.bfres.zst')
m=skl.load(V/'Character/HR/164/HR_164.matb.zst')
old,key=mv.texkey(src),mv.texkey(new)
assert m.count(old)==3
m=m.replace(old,key).replace(src.encode(),new.encode())
assert m.count(key)==3
u=lambda a:struct.unpack_from('<I',d,a)[0]
pool=u(u(24)+48)
def smooth(x):
 x=x.clip(0,1)
 return x*x*(3-2*x)
def turn(p,c,s):
 x,y,z=p.T
 return np.column_stack((x,y*c-z*s,z*c+y*s))
expected=[]
for o,n,fmt,p in vtx.positions(d):
 assert fmt=='0x518' and d[o+77]==1
 start=pool+u(o+72)
 stride=u(u(o+56))
 def view(offset,dtype,width):
  return np.ndarray((n,width),dtype,buffer=d,offset=start+offset,strides=(stride,np.dtype(dtype).itemsize))
 x,y,z=p.T
 # Ease away from the crown and keep the face and front locks untouched.
 # Let the central locks drape. The shoulder trim needs slightly more room.
 lift=9+5*smooth((np.abs(x)-.045)/.09)
 angle=np.deg2rad(lift)*smooth((-z-.092)/.12)*smooth((1.69-y)/.16)
 c,s=np.cos(angle),np.sin(angle)
 pivot=np.array([0,1.635,-.14])
 result=turn(p-pivot,c,s)+pivot
 assert result[:,2].min()>-.4 and result[:,1].min()<1.4
 mask=angle>0
 for j in range(d[o+76]):
  a=u(o+8)+16*j
  name=skl.sstr(d,u(a))
  if name not in ('_p0','_n0','_t0'):continue
  assert d[a+14]==0
  off=struct.unpack_from('<H',d,a+12)[0]
  if name=='_p0':
   buf=view(off,'<f4',3)
   assert np.array_equal(buf,p)
   buf[mask]=result[mask]
   expected.append(buf.copy())
  else:
   assert d[a+8:a+10]==bytes.fromhex('020e')
   buf=view(off,'<u4',1)[:,0]
   shifts=np.array([0,10,20],dtype=np.uint32)
   vec=((buf[:,None]>>shifts)&1023).astype(int)
   vec[vec>=512]-=1024
   rotated=np.rint(turn(vec,c,s)).clip(-511,511).astype(int)
   packed=np.bitwise_or.reduce(((rotated&1023).astype(np.uint32)<<shifts),axis=1)
   buf[mask]=(buf[mask]&0xc0000000)|packed[mask]
 print(n,mask.sum(),'lowest rear Y',y.min(),result[:,1].min())
assert len(expected)==3
mv.rename(d,src.encode(),new.encode())
assert all(np.array_equal(a,b[3]) for a,b in zip(expected,vtx.positions(d)))
path=M/'GameData/AssetTable.bin'
bak=Path('p1rec/bak_lindhair')/path.name
bak.parent.mkdir(exist_ok=True)
if not bak.exists():shutil.copy2(path,bak)
def read(h):
 return [[cell(h.K,h.i['rows']+i*h.t['rs'],f) for f in h.F] for i in range(h.i['count'])]
h=SK(bak)
rows=read(h)
assert new not in str(rows)
i=next(i for i,r in enumerate(rows) if r[4]=='HR_Std01' and not any(r[1:4]+r[5:]))
rs=h.t['rs']
pos,=Merger(h.K,IsFile(bak.read_bytes())).insert_rows(h.i['name'],None,[h.i['rows']+i*rs],rs,at_index=len(rows))
h.rows={'hair':pos}
cond=[['PID_FW_リンド','JID_ハイエピタフ','!拠点','!デモ','!テルマエ']]
h.nested('hair',0,cond)
h.sptr('hair',4,new)
tmp=Path('deliver195/lindhair.bin')
h.save(tmp)
row=rows[i].copy()
row[0],row[4]=cond,new
assert read(SK(tmp))==rows+[row]
assert path.read_bytes() in (bak.read_bytes(),tmp.read_bytes())
for ext,data in [('bfres',d),('matb',m)]:
 dst=M/f'Character/HR/16l/{new}.{ext}.zst'
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists() and skl.load(dst)!=data:
  assert ext=='bfres' and hashlib.sha256(dst.read_bytes()).hexdigest()=='89a420ae8b22645068dec6d6992d88e44a3b271a9bd9718af2097cd3dd18c058'
  prev=bak.parent/dst.name
  if not prev.exists():shutil.copy2(dst,prev)
  assert prev.read_bytes()==dst.read_bytes()
 dst.write_bytes(zstandard.ZstdCompressor(level=15).compress(data))
 assert skl.load(dst)==data
path.write_bytes(tmp.read_bytes())
