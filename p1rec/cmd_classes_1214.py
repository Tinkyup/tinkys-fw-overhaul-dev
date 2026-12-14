"""Owner 2026-12-14 (class command assignments): "Light Cavalry should get rev up / Badhbh Cath - Soar and Channel /
The Trident - Pray and Guard" ("Guard" = Protect, SID_FW_盾の守り). Adds the existing commands to those classes:
  SID_FW_疾走 (Rev Up)  -> 戦技スキル of JID_軽騎兵 (mounted row only, as Rev Up's other classes)
  SID_FW_天翔 (Soar)    -> 戦技スキル of JID_バイヴ・カハ (mounted row only, as Soar's other classes)
  SID_FW_集中 (Channel) -> 戦技スキル of JID_バイヴ・カハ(+下馬)
  SID_FW_祈り (Pray)    -> 戦技スキル of JID_ザ・トライデント
  SID_FW_盾の守り (Protect) -> 戦技スキル of JID_ザ・トライデント (as Great Knight / Cataphract / Castle Knight)
Backup bak_cmdclasses1214/GameData_Job.bin (first run). In place, idempotent; diffs Job.bin against the backup (only those cells).
Run after cmd_classes_1213.py (and after shield_ally.py, pray.py, channel.py, pathcmd4.py; their diff checks allow these rows:
pathcmd3_common.CLS1214)."""
import sys, os, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from pathcmd3_common import CLS1214
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_cmdclasses1214/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Job.bin'): shutil.copy(G + 'Job.bin', BK + 'GameData_Job.bin')
J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0]) == ('所持スキル', '戦技スキル')
S = SK(G + 'Skill.bin')
want = set()
for cmd, (col, jobs) in CLS1214.items():
    assert cmd in S.rows, cmd
    for j in jobs:
        assert j in J.rows, j
        cur = list(J.get(j, col) or [])
        other = 14 if col == 19 else 19
        assert cmd not in (J.get(j, other) or []), (j, cmd)
        if cmd not in cur: J.strs(j, col, cur + [cmd])
        want.add((j, J.F[col][0]))
J.save(G + 'Job.bin')
B, N = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = {(k, N.F[i][0]) for k in N.rows for i in range(len(N.F)) if N.get(k, i) != B.get(k, i)}
assert jd <= want and len(N.rows) == len(B.rows), jd - want
for cmd, (col, jobs) in CLS1214.items():
    for j in jobs: assert cmd in N.get(j, col), (j, cmd)
print('Job cells changed vs backup:', len(jd))
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'], capture_output=True, text=True)
assert r.returncode == 0, (r.stdout[-400:], r.stderr[-800:]); print('check_class_abilities:', r.stdout.strip()[-200:])
