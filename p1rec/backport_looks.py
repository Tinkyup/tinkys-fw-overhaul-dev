"""Import the owner's 1.2 character revisions and the three battle-look auras."""
from pathlib import Path
import os,sys,struct,shutil,zstandard as zs
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/d) for d in ('','gd','work72')]
from sk import SK,cell,key
from isschema import Schema
from transplant import Merger
src=Path(os.environ.get('FW12',"/mnt/c/Switch/Fire Emblem Fortune's Weave/patch 1.2"))/'romfs'
van=Path('/mnt/user-data/uploads/131072/romfs')
root=base/'out143/04007EF01F8AE000/Mods/romfs'
bak=base/'deliver195/before-look12'
def raw(p):return zs.ZstdDecompressor().stream_reader(p.read_bytes()).read()
def install(r,b):
 p=root/r
 if p.is_file() and p.read_bytes()==b:return
 if p.is_file():
  old=bak/r
  if not old.exists():old.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,old)
  assert p.read_bytes()==old.read_bytes(),r
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert p.read_bytes()==b
assets={}
for n in 'CD_091y CD_163 CD_363a CD_363b CD_363x HR_009 HR_019k HR_031j HR_052j HR_029k AC_107x'.split():
 t,k=n.split('_');r=Path('Character')/t/k/n
 mesh=r.with_suffix('.bfres.zst');mat=r.with_suffix('.matb.zst')
 assert raw(src/mesh).startswith(b'FRES')
 for f in (mesh,mat):
  if (van/f).exists() and raw(src/f)==raw(van/f):continue
  assert not (root/f).exists() or (root/f).read_bytes()==(src/f).read_bytes()
  assets[f]=(src/f).read_bytes()
effect=Path('Effect/Data/data_effect.elf.zst')
old,new=map(raw,[van/effect,src/effect])
assert old[:32]==new[:32]
assets[effect]=(src/effect).read_bytes()
table=Path('GameData/AssetTable.bin')
t=SK(src/table);s=Schema(t.K);inst=s.inst[1];ty=s.types[inst['type']]
rows=[]
for i,model,color in [(307,'CD_010x','Aquamarine'),(308,'CD_002x','SkyBlue'),(309,'CD_005x','LimeGreen')]:
 o=inst['rows']+ty['rs']*i;rows.append(o)
 assert key(t.K,o)==model
 aura=cell(t.K,o,ty['fields'][4]);assert not cell(t.K,o,ty['fields'][5])
 r=Path('Effect/Particle')/f'SectionGodParticle{color}.ptcl.zst'
 assert r.name.split('.')[0].encode() in new
 for line in aura.splitlines():
  fx,bone=line.split()
  assert color in fx and fx.encode() in new and fx.encode() in raw(src/r)
 assets[r]=(src/r).read_bytes()
tab=bak/table
if not tab.exists():tab.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/table,tab)
u=SK(tab);k=u.K;sc=Schema(k);dest=sc.inst[1]
assert dest['count']==307 and sc.types[dest['type']]['fields']==ty['fields']
Merger(k,t.K).insert_rows(dest['name'],None,rows,ty['rs'])
out=k.encode()
from isfile import IsFile
k2=IsFile(out);info=Schema(k2).inst[1];assert info['count']==310
for i,o in enumerate(rows,307):
 dst=info['rows']+ty['rs']*i
 assert key(k2,dst)==key(t.K,o) and all(cell(k2,dst,f)==cell(t.K,o,f)for f in ty['fields'])
for r,b in assets.items():install(r,b)
install(table,out)
print('checked',len(assets),'assets and 3 detailed auras')
