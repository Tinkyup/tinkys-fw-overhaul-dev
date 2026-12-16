"""Run after joingear_1214.py and credna_repair.py, on the playable PIDs only."""
from pathlib import Path
from shutil import copy2
from pathcmd3_common import G, SK

COMMANDS = {
    'PID_ゴライアス': ('Gol', 'SID_FW_鬨の声', 'WarCry'),
    'PID_ウルタンド': ('Hur', 'SID_FW_祈り', 'Pray'),
    'PID_ベルトラン': ('Bel', 'SID_FW_決闘', 'Duel'),
    'PID_グラディウス': ('Gra', 'SID_FW_決闘', 'Duel'),
    'PID_マクシム': ('Max', 'SID_FW_隠密', 'Backstab'),
}
path = Path(G)/'Person.bin'
backup = Path(__file__).resolve().parent/'bak_personal_commands'/path.name
backup.parent.mkdir(exist_ok=True)
if not backup.exists():
    copy2(path, backup)
base, people, skills = SK(str(backup)), SK(str(path)), SK(G+'Skill.bin')
field = 17
assert people.F[field][:2] == ('強制戦技', 'data[]')
assert 'SID_FW_修理' in people.get('PID_クレール', field)
expected = {}
changed = False
for pid, (code, sid, name) in COMMANDS.items():
    assert people.get(pid, 1) == code
    assert skills.get(sid, 5) == 'MID_BtlMenu_Skill_' + name
    assert not skills.get(sid, 30)
    assert all(x.startswith('SID_[e]FW_') for group in skills.get(sid, 31) for x in group)
    original = list(base.get(pid, field) or [])
    expected[pid] = original + ([] if sid in original else [sid])
    current = list(people.get(pid, field) or [])
    assert current in (original, expected[pid])
    if current != expected[pid]:
        changed = True
        people.strs(pid, field, expected[pid])

def verify(table):
    assert list(table.rows) == list(base.rows)
    for key in table.rows:
        for i in range(len(table.F)):
            value = expected[key] if i == field and key in expected else base.get(key, i)
            assert table.get(key, i) == value, (key, i)

verify(people)
if changed:
    people.save(str(path))
verify(SK(str(path)))
print('Verified personal commands:', expected)
