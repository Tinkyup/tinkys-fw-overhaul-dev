"""Run after nero_coat.py. Restore the vanilla hub override before animal actors."""
from pathlib import Path
import sys,shutil
sys.path[:0]=['work72','work33','gd','.']
from sk import SK
from dump import cell
from transplant import Merger
from isfile import IsFile
path=Path('out143/04007EF01F8AE000/Mods/romfs/GameData/AssetTable.bin')
bak=Path('p1rec/bak_nerohub')/path.name
bak.parent.mkdir(exist_ok=True)
if not bak.exists(): shutil.copy2(path,bak)
def read(h):
 return [[cell(h.K,h.i['rows']+i*h.t['rs'],f) for f in h.F] for i in range(h.i['count'])]
h=SK(bak)
rows=read(h)
src,=[i for i,r in enumerate(rows) if r[0]==[['拠点','男'],['拠点','女']] and r[5:8]==['null']*3]
ix=[i for i,r in enumerate(rows) if 'RID_FW_Nero' in str(r[0])]
assert len(ix)==34 and min(ix)>src
end=max(ix)+1
assert rows[end][0]==[['AID_動物_FW_Nero']]
rs=h.t['rs']
pos,=Merger(h.K,IsFile(bak.read_bytes())).insert_rows(h.i['name'],None,[h.i['rows']+src*rs],rs,at_index=end)
h.rows={'clear':pos}
cond=[g+['RID_FW_Nero'] for g in rows[src][0]]
h.nested('clear',0,cond)
tmp=Path('deliver195/nerohub.bin')
h.save(tmp)
after=read(SK(tmp))
assert after==rows[:end]+[[cond]+rows[src][1:]]+rows[end:]
def model(tokens):
 result=[None]*3
 for r in after:
  if any(group and all(t[1:] not in tokens if t.startswith('!') else t in tokens for t in group) for group in r[0] or []):
   result=[v or x for x,v in zip(result,r[5:8])]
 return result
for gender in ('男','女'):
 for n in range(1,10):
  tokens={gender,'JID_ハイエピタフ','RID_FW_Nero','森騎移動','柄'+str(n),'AID_リンド'}
  assert model(tokens|{'拠点'})==['null']*3
  assert model(tokens|{'戦闘'})==['BD_269n','CD_289m','BD_Tail11']
for scene in ('拠点','GMAP'):
 assert model({scene,'AID_動物_FW_Nero','RID_FW_Nero'})==['BD_269n','BD_Mane11','BD_Tail11']
assert path.read_bytes() in (bak.read_bytes(),tmp.read_bytes())
path.write_bytes(tmp.read_bytes())
print('All original rows preserved, 38 model cases passed')
