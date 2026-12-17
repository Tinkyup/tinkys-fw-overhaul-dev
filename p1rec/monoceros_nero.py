from pathlib import Path
import sys,re,struct,collections,json
sys.path[:0]=['.','gd']
from dump import *
import msbtx
V=Path('/mnt/user-data/uploads/131072/romfs')
live=Path('out143/04007EF01F8AE000/Mods/romfs')
D=Path('deliver195')

import shutil,zstandard
sys.path[:0]=['work72','work33','repo/fefw-editor']
from sk import SK
from isfile import IsFile
from transplant import Merger
import fefw_core
# Run from the repo root. Rebuild from the exact pre-Nero source, refusing unrelated changes.
M=Path('p1rec/bak_nero')
dest=D/'Nero build/romfs'
paths=[Path('GameData',t+'.bin') for t in ('Job','Item','AssetTable')]
paths.extend(Path('Msg',l,t+'.msbt.zst') for l in ('USen','CNzh') for t in ('Item','Ride'))
for rel in paths:
 if not (M/rel).exists():
  source=live/rel if (live/rel).exists() else V/rel
  (M/rel).parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(source,M/rel)

g=dest/'GameData'
g.mkdir(parents=True,exist_ok=True)
rid='RID_FW_Nero'
src='RID_ユニコーン'
iid='IID_FW_Mount_27'
# Horse-class Canto, Monoceros Miracle and Black Magonius Magic-Sight.
j=SK(M/'GameData/Job.bin')
q=j.S.inst[-1];assert q['name']=='乗り物' and q['count']==28
rs=j.S.types[q['type']]['rs']
a=j.K.find_label(src)
b=Merger(j.K,IsFile(j.K.encode())).insert_rows(q['name'],None,[a],rs)[0]
for lab in j.K.labels:
 if lab[0]==b:lab[1]=rid
j.K.set_ptr(b+8,('s',rid))
j.reload()
j.F=j.S.types[j.S.inst[-1]['type']]['fields']
j.rows={rid:j.K.find_label(rid)}
j.sptr(rid,1,'MRID_FW_Nero')
j.sptr(rid,2,'MRID_H_FW_Nero')
skills=['SID_共なる魔法尖鋭','SID_共なる奇跡','SID_再移動']
for n in [14,15]:j.strs(rid,n,[x+('＋' if n==15 else '') for x in skills])
for n in range(71,126):j.num(rid,n,0)
for level in range(5):
 for stat in [1,2,5,1,2][:level+1]:
  field=71+level*11+stat
  j.num(rid,field,j.get(rid,field)+5)
j.save(g/'Job.bin')
assert SK(g/'Job.bin').K.find_label(src)==a
assert SK(g/'Job.bin').K.find_label(rid)==b
# Copy the mounted outfit conditions, stable mane and all coat alternatives.
p=M/'GameData/AssetTable.bin'
h=SK(p)
rs=h.t['rs']
o=h.i['rows']
cond=[cell(h.K,o+rs*i,h.F[0]) for i in range(h.i['count'])]
ix=[i for i,c in enumerate(cond) if src in str(c)]
assert len(ix)==34,len(ix)
cape=h.i['count']
assert cape>6000
new=Merger(h.K,IsFile(p.read_bytes())).insert_rows(h.i['name'],None,[o+rs*i for i in ix],rs,at_index=cape)
h.rows=dict(zip(ix,new))
for i in ix:
 c=[[rid if z==src else z for z in row] for row in cond[i] if src in row]
 assert c
 h.nested(i,0,c)
 if h.get(i,5)=='BD_269a':
  n=int(c[0][1][1:])-1
  for field,rgba in [(41,(9+n,24+n,20+n,255)),(42,(16+n,18+n,21+n,255)),(43,(10,25,20,255)),(44,(19+n,66+n*2,48+n,255))]:
   struct.pack_into('4B',h.K.data,h.o(i)+h.F[field][3],*rgba)
h.save(g/p.name)
h=SK(g/p.name)
assert sum(rid in str(cell(h.K,o+rs*i,h.F[0])) for i in range(h.i['count']))==34
# Add a deed at the same price and on the same weekdays as Monoceros.
h=SK(M/'GameData/Item.bin')
h.clone('IID_FW_Mount_08',iid)
h.sptr(iid,0,'MIID_FW_Mount_27')
for i,value in enumerate(struct.unpack('<4h',struct.pack('<Q',fefw_core.fnv1_64(rid.encode()))),32):
 h.num(iid,i,value)
K=h.K
def entries():
 for o,k in K.labels:
  if k.startswith('FW_Cai_'):
   count=struct.unpack_from('<H',K.data,o+18)[0]
   first=K.target(o+32)[1]
   yield o,k,[first+112*i for i in range(count)]
shop=h.S.inst[1]
assert shop['name']=='店'
mx=0
for i in range(shop['count']):
 o=shop['rows']+48*i
 mx=max(mx,struct.unpack_from('<H',K.data,o+22)[0])
 if o+32 in K.ptr:
  for j in range(struct.unpack_from('<H',K.data,o+18)[0]):
   mx=max(mx,struct.unpack_from('<H',K.data,K.target(o+32)[1]+112*j+22)[0])
for o,k,items in entries():
 tmpl=next((x for x in items if K.target(x+40)[1]=='IID_FW_Mount_08'),None)
 if not tmpl:continue
 assert tmpl!=items[0]
 blob=K.append(bytes(112*(len(items)+1)))
 for i,x in enumerate(items+[tmpl]):
  z=blob+i*112
  K.data[z:z+112]=K.data[x:x+112]
  for rel in range(0,112,8):
   if x+rel in K.ptr:K.set_ptr(z+rel,K.target(x+rel))
 mx+=1
 struct.pack_into('<H',K.data,z+16,len(items))
 struct.pack_into('<H',K.data,z+22,mx)
 K.set_ptr(z+40,('s',iid))
 K.set_ptr(o+32,('d',blob))
 struct.pack_into('<H',K.data,o+18,len(items)+1)
h.save(g/'Item.bin')
K=SK(g/'Item.bin').K
assert sum(K.target(x+40)[1]==iid for _,_,items in entries() for x in items)==4
for lang in ['USen','CNzh']:
 en=lang=='USen'
 name='Monoceros Nero' if en else '黑曜莫诺凯洛斯'
 helptext=('A rare Monoceros with a coat as black\nas night. Its mane gleams deep green\nin the light of the moon.' if en else '通体漆黑的珍稀莫诺凯洛斯。\n月光下，鬃毛泛着幽绿的光泽。')
 for table,vals in [('Ride',[('MRID_FW_Nero',name,'MRID_Unicorn'),('MRID_H_FW_Nero',helptext,'MRID_H_Unicorn')]),('Item',[('MIID_FW_Mount_27',name,'MIID_FW_Mount_08')])]:
  rel=Path('Msg',lang,table+'.msbt.zst')
  p=M/rel if (M/rel).exists() else V/rel
  a,_=msbtx.load(str(p))
  for k,value,like in vals:a.add(k,(value+'\0').encode(),like)
  (dest/rel).parent.mkdir(parents=True,exist_ok=True)
  (dest/rel).write_bytes(zstandard.ZstdCompressor(level=19).compress(a.encode()))
  check,_=msbtx.load(str(dest/rel))
  for k,value,_ in vals:assert check.texts[check.labels[k]]==(value+'\0').encode()
# Check the encoded table, including all ten bond stat blocks.
check=SK(g/'Job.bin')
q=check.S.inst[-1]
check.F=check.S.types[q['type']]['fields']
check.rows={rid:check.K.find_label(rid),src:check.K.find_label(src)}
assert q['count']==29
assert check.get(rid,14)==skills and check.get(rid,15)==[x+'＋' for x in skills]
for field in range(16,71):assert check.get(rid,field)==check.get(src,field)
for i,expected in enumerate([(5,0,0),(5,5,0),(5,5,5),(10,5,5),(10,10,5)]):
 st,mag,luck=expected
 assert [check.get(rid,71+i*11+n) for n in range(11)]==[0,st,mag,0,0,luck,0,0,0,0,0]
for rel in paths:
 if (live/rel).exists():assert (live/rel).read_bytes() in ((M/rel).read_bytes(),(dest/rel).read_bytes()),rel
for rel in paths:
 if not (live/rel).exists() or (live/rel).read_bytes()!=(dest/rel).read_bytes():
  shutil.copyfile(dest/rel,live/rel)
print('Nero validated and written to source, 3 paired skills per tier, growth +10/+10/+5')
