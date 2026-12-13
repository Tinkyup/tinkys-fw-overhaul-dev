"""Owner 2026-12-13: "bau cry has no effects in the cone shape, find one proper".
Read in main.mem (0x7B7BF0, the 発動エフェクト (141) player): a skill whose 表示 (+0x2F2) has bit 0 and whose タイミング (+0xFA) is not
13..16, unless 選択方法 / 選択対象 are 4 / 3, gets its 141 effect through 0x96F710 with two positions (0x909730 / 0x9098A0 of the
action: the unit and the picked point), so a directional effect is aimed from the unit toward the cone. Bau Cry (表示 515, タイミング
17, 選択方法 3 / 選択対象 1) takes that path (read, not traced in a log run).
SID_FW_竜哮 141: Bmap_Stratagem_Trigger_Assault -> Onslaught_Bmap_Dragon_MiasmaBreath_A, the purple breath the base game's
SID_瘴気のブレス plays over its breath cone (RID_ブレス範囲１). 144 (Stratagem_ForwardConfusion_Bmap_Hit on each foe) unchanged.
Backup bak_baucryfx/. In place, idempotent. ORDER: after pathcmd4.py and cmd_fx2_1213.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
X = Build('baucryfx'); S = X.S
assert X.sf[141] == '発動エフェクト'
FX = {'SID_FW_竜哮': 'Onslaught_Bmap_Dragon_MiasmaBreath_A'}
for k, e in FX.items():
    X.st(k, 141, e)
X.save()
B, N = SK(X.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda Z, k: [Z.get(k, i) for i in range(len(Z.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= set(FX), diff
for k in FX: print(k, [(N.F[i][0], B.get(k, i), N.get(k, i)) for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)])
