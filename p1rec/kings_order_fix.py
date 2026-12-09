"""Owner 2026-12-08: "Gilchris king's order has a stall and looks a bit off". SID_FW_王命:
  攻撃 3 -> 0: these bits keep the user's commands open after the skill (0x749320 / 0x7484F0). The game's songs have them only together with 継続行動条件 (SID_即興); King's Order
  had no condition, so his command menu always came back after the act-again. The game's own command arts (号令) and Dance have 0.
  命中エフェクト stays MartialArts_StatusUP_00, as all 号令 arts (owner 2026-12-09: "king's order has no effects"). It was Rod_Dance for a day: that one is only in
  CombatMagic.bprop (battle scene), not in the map effect list data_effect.elf, so nothing showed on the map. The map code plays this cell for every target (0x75F100, 0x7B4FA4).
  表示 7 -> 3 (owner 2026-12-08: "make king's order skip animation like the other order skills"): bit 4 off = no battle scene, played on the map (0x7B3D50, 0x7B755C), as all 号令 arts.
Backup bak_kingsorder/ (first run). Idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd']
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; B = '/home/claude/p1rec/bak_kingsorder/Skill.bin'; os.makedirs(os.path.dirname(B), exist_ok=True)
if not os.path.exists(B): shutil.copy(F, B)
S = SK(F); K = 'SID_FW_王命'; assert S.F[56][0] == '攻撃' and S.get('SID_踊る', 38) == S.get(K, 38) == 12 and S.get('SID_踊る', 56) == 0
assert S.F[140][0] == '表示' and S.get('SID_反撃の号令', 140) == 3; S.num(K, 56, 0); S.num(K, 140, 3); S.sptr(K, 144, S.get('SID_反撃の号令', 144)); S.save(F)
X, Y = SK(B), SK(F); print([(k, Y.F[j][0], X.get(k, j), Y.get(k, j)) for k in Y.rows if k in X.rows and k for j in range(len(Y.F)) if k == K and X.get(k, j) != Y.get(k, j)])
