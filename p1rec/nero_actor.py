"""Playable mounts have a separate wild actor. Run before nero_wild.py."""
from pathlib import Path
import sys,shutil,struct
sys.path[:0]=['work72','work33','gd','.']
from sk import SK
from isfile import IsFile
from transplant import Merger
from dump import cell
src=Path('out143/04007EF01F8AE000/Mods/romfs/GameData')
bak=Path('p1rec/bak_nerowild')
out=Path('deliver195/nero_actor')
out.mkdir(exist_ok=True)
bak.mkdir(exist_ok=True)
pid='PID_動物_FW_Nero'
aid='AID_動物_FW_Nero'
rid='RID_FW_Nero'
old='PID_動物_ユニコーン'
files=('Person.bin','AssetTable.bin')
def assets(h):
 return [[cell(h.K,h.i['rows']+i*h.t['rs'],f) for f in h.F] for i in range(h.i['count'])]
def verify(root):
 p=SK(root/files[0])
 assert p.get(pid,25)==rid and p.get(pid,137)==aid
 assert all(p.get(pid,i)==p.get(old,i) for i in range(len(p.F)) if i not in (25,137))
 assert SK(root/'Job.bin').K.find_label(rid)
 a=assets(SK(root/files[1]))
 wild,hub=[r for r in a if aid in str(r[0])]
 model='BD_269n' if (root.parent/'Character/BD/269n/BD_269n.bfres.zst').exists() else 'BD_269a'
 assert wild[0]==[[aid]] and wild[5:8]==[model,'BD_Mane11','BD_Tail11']
 assert hub[0]==[[aid,'拠点']] and hub[11]==['AB_266MC_W0']
 assert wild[41:45]==next(r[41:45] for r in a if [rid,'柄1','!戦車移動'] in r[0])
 print(root,'wild actor ok')
if len(sys.argv)>1:
 verify(Path(sys.argv[1]))
 sys.exit()
for name in files:
 if not (bak/name).exists():shutil.copyfile(src/name,bak/name)
p=SK(bak/files[0])
assert pid not in p.rows
p.clone(old,pid)
p.sptr(pid,25,rid)
p.sptr(pid,137,aid)
p.save(out/files[0])
h=SK(bak/files[1])
a=assets(h)
assert not any(aid in str(r[0]) for r in a)
ix=[i for i,r in enumerate(a) if 'AID_動物_ユニコーン' in str(r[0])]
assert len(ix)==2
palette=next(r[41:45] for r in a if [rid,'柄1','!戦車移動'] in r[0])
rs=h.t['rs']
pos=Merger(h.K,IsFile((bak/files[1]).read_bytes())).insert_rows(h.i['name'],None,[h.i['rows']+rs*i for i in ix],rs)
h.rows=dict(enumerate(pos))
h.nested(0,0,[[aid]])
h.nested(1,0,[[aid,'拠点']])
for j,col in enumerate(palette,41):struct.pack_into('<I',h.K.data,pos[0]+h.F[j][3],col)
h.save(out/files[1])
assert assets(SK(out/files[1]))[:-2]==a
for name in files:assert (src/name).read_bytes() in ((bak/name).read_bytes(),(out/name).read_bytes())
for name in files:
 if (src/name).read_bytes()!=(out/name).read_bytes():shutil.copyfile(out/name,src/name)
verify(src)
