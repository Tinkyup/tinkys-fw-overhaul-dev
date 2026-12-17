"""After nero_actor.py, grant a standard auto-mount to playable Lind only."""
import sys,shutil
from pathlib import Path
sys.path[:0]=['work72','work33','gd','.']
from sk import SK
root=Path('out143/04007EF01F8AE000/Mods/romfs/GameData')
path=root/'Person.bin'
backup=Path('p1rec/bak_lindnero/Person.bin')
pid='PID_FW_リンド'
rid='RID_FW_Nero'
def check(g):
 p=SK(g/'Person.bin')
 assert p.F[10][0]=='自動騎乗'
 assert p.get(pid,7)=='JID_ハイエピタフ'
 assert p.get('PID_イオ',10)=='RID_ロシナン'
 assert p.get('PID_アレキサンドラ',10)=='RID_ブーケパラス'
 assert [k for k in p.rows if k and p.get(k,10)==rid]==[pid]
 assert SK(g/'Job.bin').K.find_label(rid)
 print('Verified automatic mounts for Lind, Io and Alexandra',g)
if len(sys.argv)>1:
 check(Path(sys.argv[1]))
 sys.exit()
if not backup.exists():
 assert SK(path).get(pid,10) is None
 backup.parent.mkdir(exist_ok=True)
 shutil.copyfile(path,backup)
p=SK(backup)
assert p.get(pid,10) is None
p.sptr(pid,10,rid)
tmp=Path('deliver195/lind_nero.bin')
p.save(tmp)
before=SK(backup)
after=SK(tmp)
assert list(before.rows)==list(after.rows)
assert [(k,j) for k in before.rows if k for j in range(len(p.F)) if before.get(k,j)!=after.get(k,j)]==[(pid,10)]
assert path.read_bytes() in (backup.read_bytes(),tmp.read_bytes())
if path.read_bytes()!=tmp.read_bytes():shutil.copyfile(tmp,path)
check(root)
