"""Owner 2026-12-13: "ensure full functionality as intended and full animation, vfx and sfx".
Eden log runs fx5log..fx8log (12-13, by me): for these self commands the game never runs 0x7B7BF0, so 発動エフェクト (141) is
not shown; what plays on the map is 命中エフェクト (144) on the unit (all three had the gold MartialArts_StatusUP_00 of their
Riposte clone source). 144 now carries each command's own effect:
  SID_FW_隠密 (Backstab) 144 -> Bmap_BrazeArts_ShadowVanish_Start (the game's shadow-vanish start)
  SID_FW_天翔 (Soar)     144 -> Onslaught_Bmap_Bird_MagicWind (its 141, the wind of the base game's SID_大旋風)
  SID_FW_疾走 (Rev Up)   144 -> Bmap_BrazeArts_BelAuraA_Speed_Burst_Start (the start of its own status aura BelAuraA_Speed_Loop)
Names are in romfs Effect/Data/data_effect.elf (read on the PC, 12-13). 141 / 151 left as they are.
Backup bak_cmdfx2/. In place, idempotent. ORDER: after cmd_fx_1213.py."""
import sys
sys.path.insert(0, '/home/claude/p1rec')
from pathcmd3_common import *
X = Build('cmdfx2'); S = X.S
assert X.sf[144] == '命中エフェクト'
FX = {'SID_FW_隠密': 'Bmap_BrazeArts_ShadowVanish_Start',
      'SID_FW_天翔': 'Onslaught_Bmap_Bird_MagicWind',
      'SID_FW_疾走': 'Bmap_BrazeArts_BelAuraA_Speed_Burst_Start'}
for k, e in FX.items():
    X.st(k, 144, e)
X.save()
B, N = SK(X.BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda Z, k: [Z.get(k, i) for i in range(len(Z.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= set(FX), diff
for k in FX: print(k, [(N.F[i][0], B.get(k, i), N.get(k, i)) for i in range(len(N.F)) if B.get(k, i) != N.get(k, i)])
