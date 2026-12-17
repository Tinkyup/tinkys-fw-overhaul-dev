"""Exclude only playable Lind from both underworld appearance paths."""
from pathlib import Path
import sys, shutil
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/p) for p in ('work72','gd','work33','.')]
from sk import SK
from dump import cell
g=root/'out143/04007EF01F8AE000/Mods/romfs/GameData'
assert 'PID_FW_リンド' in SK(g/'Person.bin').rows
path=g/'AssetTable.bin'
bak=Path(__file__).parent/'bak_lindlook'/path.name
old=[['AID_リンド','SID_冥界兵'],['AID_リンド','AID_リンド冥将'],['PID_冥将_リンド']]
new=[group+['!PID_FW_リンド'] for group in old[:2]]+old[2:]
def read(p):
 a=SK(p)
 data=[[cell(a.K,a.i['rows']+r*a.t['rs'],f) for f in a.F] for r in range(a.i['count'])]
 i,=[i for i,row in enumerate(data) if 'AID_リンド冥将' in str(row[0])]
 return a,data,i
a,before,i=read(path)
assert before[i][0] in (old,new)
if not bak.exists():
 assert before[i][0]==old
 bak.parent.mkdir(exist_ok=True)
 shutil.copy2(path,bak)
if before[i][0]==old:
 a.rows={'look':a.i['rows']+i*a.t['rs']}
 a.nested('look',0,new)
 tmp=path.with_suffix('.lindtmp')
 a.save(tmp)
 before[i][0]=new
 assert read(tmp)[1]==before
 tmp.replace(path)
assert read(bak)[1][i][0]==old
for pid in ['PID_FW_リンド','PID_冥将_リンド','PID_リンド']:
 for flags in [set(),{'SID_冥界兵'},{'AID_リンド冥将'},{'SID_冥界兵','AID_リンド冥将'}]:
  for scene in ['拠点','テルマエ','GMAP','デモ','戦闘']:
   tokens=flags|{pid,scene,'AID_リンド'}
   hit=any(all((t[1:] not in tokens if t.startswith('!') else t in tokens) for t in group) for group in new)
   assert hit==(pid=='PID_冥将_リンド' or (pid=='PID_リンド' and bool(flags)))
print('Lind look',i,'60 cases passed')
