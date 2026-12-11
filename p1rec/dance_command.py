"""Owner 2026-12-10: "Dance - move it to top level too, build it" (2.0.0 path commands; Dancer / The Apsara keep Dance
instead of a path command).
Vanilla: Dance is the combat art SID_踊る (種類 2, effect 12, range 1), listed in Job 戦技スキル of JID_踊り子 and
JID_ジ・アプサラス, so it sits in the Combat Arts menu. Change:
  Skill.bin SID_踊る: コマンド名 MID_BtlMenu_Skill_Dance (same row, so Special Dance, AI.bin and the 必要スキル SID_踊る
  checks of SID_特別な踊り* / SID_FW_P_特別な踊り / SID_[e]FW_Leda / SID_[e]FW_Fortuna_haste still see the same skill).
  Job.bin JID_踊り子 / JID_ジ・アプサラス: SID_踊る also goes into 所持スキル (after the last named ability); it stays in 戦技スキル
  (first version removed it there, which took Dance out of the menu list; fixed by path_commands_arts.py).
  System_Bmap.msbt: MID_BtlMenu_Skill_Dance = Dance / 跳舞 (the game's own skill name MSID_Dance).
Top level through the game's DirectSkillMenuItem (see riposte_stance.py). Not tested in game.
Backups bak_dancecmd/ (first run). In place and idempotent; run after riposte_stance.py (it adds System_Bmap to the mod)
and again after scripts that rebuild Skill.bin / Job.bin from older backups. Runs check_class_abilities.py."""
import sys, os, shutil, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_dancecmd/'
os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    assert os.path.exists(R + f), (f, 'run riposte_stance.py first')
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
D, CMD = 'SID_踊る', 'MID_BtlMenu_Skill_Dance'
JOBS = ['JID_踊り子', 'JID_ジ・アプサラス']
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Dance', '跳舞')}
S = SK(G + 'Skill.bin'); assert S.F[5][0] == 'コマンド名'
if S.get(D, 5) != CMD: S.sptr(D, 5, CMD)
S.save(G + 'Skill.bin')
J = SK(G + 'Job.bin'); assert (J.F[14][0], J.F[19][0]) == ('所持スキル', '戦技スキル')
named = lambda s: s in S.rows and S.get(s, 0) and not s.startswith('SID_[e]')
for j in JOBS:
    own, arts = list(J.get(j, 14) or []), list(J.get(j, 19) or [])
    # 2026-12-10: SID_踊る stays in 戦技スキル (the menu list +0x5B0 comes from it; see path_commands_arts.py)
    if D not in own:
        last = max(i for i, s in enumerate(own) if named(s)); own.insert(last + 1, D); J.strs(j, 14, own)
J.save(G + 'Job.bin')
C = zstandard.ZstdCompressor(level=19)
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/System_Bmap.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, v in MENU.items():
        x = v[1 + n].encode() + b'\0'
        if l in M.labels: M.texts[M.labels[l]] = x
        else: M.add(l, x, v[0])
    open(p, 'wb').write(C.compress(M.encode()))
r = subprocess.run([sys.executable, '/home/claude/p1rec/check_class_abilities.py', R], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-200:])
# ---- checks against the backups
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
B, N = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= {D}, diff
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if row(NJ, k) != row(BJ, k)]
assert set(jd) <= set(JOBS), jd
print('Skill rows changed:', diff, '| Job rows changed:', jd)
for j in JOBS: print(j, NJ.get(j, 14), NJ.get(j, 19))
