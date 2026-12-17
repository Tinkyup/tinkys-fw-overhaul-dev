"""Run from repo root after monoceros_nero.py. Keep vanilla rare slots intact."""
from pathlib import Path
import struct,sys,shutil
sys.path[:0]=['work72','work33','gd','.']
from sk import SK
from dump import cell
base=Path('out143/04007EF01F8AE000/Mods/romfs/GameData')
name='GmapCommand.bin'
targets={'Animal_オレアンス平原':'ユニコーン','Animal_砂の抜け道':'黒馬','Animal_ダイモス台地':'黒馬'}
backup=Path('p1rec/bak_nerowild')/name
live=base/name
assert 'RID_FW_Nero' in SK(base/'Job.bin').K.label_at().values()
if not backup.exists():
 backup.parent.mkdir(exist_ok=True)
 shutil.copyfile(live if live.exists() else Path('gd/x/GameData')/name,backup)
def animals(path):
 h=SK(path)
 h.i,=[i for i in h.S.inst if i['name']=='動物']
 h.t=h.S.types[h.i['type']]
 h.F=h.t['fields']
 assert [a[1] for a in h.F[1:5]]==['string[]','u8[]','string','u8']
 labels=h.K.label_at()
 h.rows={labels[o]:o for o in [h.i['rows']+h.t['rs']*i for i in range(h.i['count'])]}
 assert len(h.rows)==23
 return h
def snapshot(h):
 return {k:[h.get(k,i) for i in range(len(h.F))] for k in h.rows}
def check(path):
 h=animals(path)
 assert snapshot(h)==expected
 for k in targets:
  for field,stride in [(1,8),(2,1)]:
   assert struct.unpack_from('<HH',h.K.data,h.o(k)+h.F[field][3])==(2,stride)
  print(k,h.get(k,1),list(map(lambda x:int(x,16),h.get(k,2))),h.get(k,3),h.get(k,4))
h=animals(backup)
expected=snapshot(h)
for k,rare in targets.items():
 assert expected[k][1:6]==[['馬'],['5a'],rare,10,4]
 expected[k][1:3]=[['馬','FW_Nero'],['50','0a']]
 h.strs(k,1,expected[k][1])
 pos=h.o(k)+h.F[2][3]
 arr=h.K.append(bytes([80,10])+bytes(6))
 struct.pack_into('<HH',h.K.data,pos,2,1)
 h.K.set_ptr(pos+8,('d',arr))
if len(sys.argv)>1:
 check(Path(sys.argv[1])/name)
else:
 tmp=Path('deliver195/nero_wild.bin')
 h.save(tmp)
 check(tmp)
 if live.exists():assert live.read_bytes() in (backup.read_bytes(),tmp.read_bytes()),'Unrelated changes in GmapCommand'
 if not live.exists() or live.read_bytes()!=tmp.read_bytes():shutil.copyfile(tmp,live)
 check(live)
