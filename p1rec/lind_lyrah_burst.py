"""Permanent gauge and Burst immunity for the playable pair only."""
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'work72'))
from sk import SK

game = root / 'out143/04007EF01F8AE000/Mods/romfs/GameData'
source = game / 'Person.bin'
backup = root / 'p1rec/bak_lind_lyrah_burst/Person.bin'
targets = ('PID_FW_リンド', 'PID_FW_ライラー')
markers = ['SID_汚染無効', 'SID_バースト無効']
skills = SK(game / 'Skill.bin')
assert all(k in skills.rows for k in markers)
people = SK(source)
assert people.F[13][:3] == ('強制スキル', 'data[]', 16)
backup.parent.mkdir(exist_ok=True)
if not backup.exists():
    shutil.copyfile(source, backup)
changed = False
for pid in targets:
    old = people.get(pid, 13)
    extra = [k for k in markers if k not in old]
    if extra:
        people.strs(pid, 13, old + extra)
        changed = True
if changed:
    people.save(source)

before, after = SK(backup), SK(source)
assert list(before.rows) == list(after.rows)
for pid in targets:
    assert all(after.get(pid, 13).count(k) == 1 for k in markers)
diff = [(k,j) for k in after.rows if k for j in range(len(after.F))
        if before.get(k,j) != after.get(k,j)]
print('Changes since backup', diff[:20], len(diff))
