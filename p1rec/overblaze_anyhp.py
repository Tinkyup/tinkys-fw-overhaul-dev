"""Owner 2026-12-08: "Keep x1.5 at any HP (meaning hit and avo bonus too)". The Flame Lords' Overblaze boosts SID_[e]FW_OB_* (11 rows, 8 lords):
own-HP condition (引数１ / 比較 / 引数２, fields 23-25) removed; SID_ブレイズ中 is still needed. The x1.5 rows (timing 2) never had a working HP test:
0x902540 only runs 0x849E00 (必要 / 無効スキル). Backup bak_obanyhp/Skill.bin. Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; BK = '/home/claude/p1rec/bak_obanyhp/Skill.bin'
os.makedirs(os.path.dirname(BK), exist_ok=True)
if not os.path.exists(BK): shutil.copy(P, BK)
S = SK(P); OB = [k for k in S.rows if k and k.startswith('SID_[e]FW_OB_')]; n = 0; assert len(OB) == 11
for k in OB:
    c = [S.get(k, j) for j in (23, 24, 25)]; assert c in ([1012, 5, 1014], [0, 0, 0]) and S.get(k, 30) == [['SID_ブレイズ中']], (k, c)
    if c[1]: [S.num(k, j, 0) for j in (23, 24, 25)]; n += 1
if n: S.save(P)
A, B = SK(BK), SK(P)
d = [(k, j) for k in A.rows if k for j in range(len(B.F)) if A.get(k, j) != B.get(k, j) and k in OB]; assert len(d) == 33 and all(j in (23, 24, 25) for _, j in d)
print('rows changed now', n, '| cells different from the backup', len(d))
