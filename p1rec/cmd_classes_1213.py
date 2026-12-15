"""Owner 2026-12-13 (class command assignments): "Forest knight and bow knight - aim / Guardian and sentinel - guard ally /
Troubadour and valkyrium - channel / Seere - pray". Adds the existing commands to those classes, mounted and dismounted rows:
  SID_FW_狙い (Aim)          -> 戦技スキル of JID_フォレストナイト(+下馬), JID_ボウナイト(+下馬)
  SID_FW_盾の守り (Shield Ally) -> 戦技スキル of JID_ガーディアン, JID_ホーリーランサー (until 2026-12-15 it went into 所持スキル,
                                where a command is not in the unit menu: owner "sentinel does not have protect ?"; now moved)
  SID_FW_集中 (Channel)      -> 戦技スキル of JID_トルバドール(+下馬), JID_ヴァルキュリウム(+下馬)
  SID_FW_祈り (Pray)         -> 戦技スキル of JID_セーレ(+下馬)
Backup bak_cmdclasses/GameData_Job.bin (first run). In place, idempotent; diffs Job.bin against the backup (only those cells).
Run after shield_ally.py, pray.py, channel.py, aim.py (their own diff checks allow these rows: pathcmd3_common.CLS1213)."""
import sys, os, shutil, subprocess
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from pathcmd3_common import CLS1213
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_cmdclasses/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'GameData_Job.bin'): shutil.copy(G + 'Job.bin', BK + 'GameData_Job.bin')
J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0]) == ('所持スキル', '戦技スキル')
S = SK(G + 'Skill.bin')
want = set()
for cmd, (col, jobs) in CLS1213.items():
    assert cmd in S.rows, cmd
    for j in jobs:
        assert j in J.rows, j
        cur = list(J.get(j, col) or [])
        other = 14 if col == 19 else 19
        oth = list(J.get(j, other) or [])
        if cmd in oth: J.strs(j, other, [x for x in oth if x != cmd]); want.add((j, J.F[other][0]))   # 12-15: Protect was in 所持スキル
        if cmd not in cur: J.strs(j, col, cur + [cmd])
        want.add((j, J.F[col][0]))
J.save(G + 'Job.bin')
B, N = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = {(k, N.F[i][0]) for k in N.rows for i in range(len(N.F)) if N.get(k, i) != B.get(k, i)}
assert jd <= want and len(N.rows) == len(B.rows), jd - want
for cmd, (col, jobs) in CLS1213.items():
    for j in jobs: assert cmd in N.get(j, col), (j, cmd)
print('Job cells changed vs backup:', len(jd))
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'], capture_output=True, text=True)
assert r.returncode == 0, (r.stdout[-400:], r.stderr[-800:]); print('check_class_abilities:', r.stdout.strip()[-200:])
