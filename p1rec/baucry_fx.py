"""Owner 2026-12-13: "bau cry has no effects in the cone shape, find one proper".
Read in main.mem (0x7B7BF0, the 発動エフェクト (141) player): a skill whose 表示 (+0x2F2) has bit 0 and whose タイミング (+0xFA) is not
13..16, unless 選択方法 / 選択対象 are 4 / 3, gets its 141 effect through 0x96F710 with two positions (0x909730 / 0x9098A0 of the
action: the unit and the picked point), so a directional effect is aimed from the unit toward the cone. Bau Cry (表示 515, タイミング
17, 選択方法 3 / 選択対象 1) takes that path (read, not traced in a log run).
SID_FW_竜哮 141: Bmap_Stratagem_Trigger_Assault -> Onslaught_Bmap_Dragon_MiasmaBreath_A, the purple breath the base game's
SID_瘴気のブレス plays over its breath cone (RID_ブレス範囲１). 144 (Stratagem_ForwardConfusion_Bmap_Hit on each foe) unchanged.
2026-12-13 (owner: "too purple"): -> Onslaught_Bmap_SandWorm_Breath (seen once in Eden that day).
2026-12-14 (owner: "Bau cry has no animation"): Eden runs today (also with the 12-13 build) showed no sand and no unit motion.
  A log build showed the game does run the motion (0x7BAE60) and the 141 effect (0x96F710) for Bau Cry, with proc +0x59F8 = 2 (map
  mode). Effect/Data/data_effect.elf + the particle packs (update romfs, read only): Onslaught_Bmap_SandWorm_Breath is the only set in
  OnslaughtBmapSandWorm.ptcl, a pack that is not resident on this map (no sandworm there), so nothing draws. BMAPモーション '計略' is
  not a name any vanilla skill uses there (vanilla: 補助, Thanks, Charge, BmapArtsM, BmapArtsS, ...); the step waited ~1.5 s (timeout).
  Now 141 = Bmap_Stratagem_Assault_1_3 (SID_前方攪乱's own trigger, pack StratagemBmapAssault, the same pack as War Cry's
  Bmap_Stratagem_Trigger_Assault) and BMAPモーション = BmapArtsM (as the game's own cone skill SID_冥炎波).
Backup bak_baucryfx/. In place, idempotent. ORDER: after pathcmd4.py and cmd_fx2_1213.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
X = Build('baucryfx'); S = X.S
assert X.sf[141] == '発動エフェクト'
FX = {'SID_FW_竜哮': 'Onslaught_Bmap_SandWorm_Breath'}   # was Bmap_Stratagem_Assault_1_3 (12-14 morning)
MO = {'SID_FW_竜哮': 'BmapArtsM'}
assert X.sf[148] == 'BMAPモーション'
for k, e in FX.items():
    X.st(k, 141, e)
for k, e in MO.items():
    X.st(k, 148, e)
X.save()
B, N = SK(X.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda Z, k: [Z.get(k, i) for i in range(len(Z.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= set(FX), diff
for k in FX: print(k, [(N.F[i][0], B.get(k, i), N.get(k, i)) for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)])
