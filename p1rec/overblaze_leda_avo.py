"""Owner 2026-12-08: "Leda did not get the overblaze boost when she uses control over blaze to enter over blaze" / "shouldn't her avoid get a flat +50 ?".
SID_[e]FW_OB_Leda_combat (Avo+50) was an in-combat row (timing 4) that needed her own strikes (1026 >= 1). Now a permanent bonus like the game's Celestial Flow
(SID_流気功１): timing 2, no condition but SID_ブレイズ中; it goes into unit+0x2AC, read by the stat screens and the combat Avo (0x79EE00).
Backup bak_obledaavo/ (first run). Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; B = '/home/claude/p1rec/bak_obledaavo/Skill.bin'; K = 'SID_[e]FW_OB_Leda_combat'
os.makedirs(os.path.dirname(B), exist_ok=True)
if not os.path.exists(B): shutil.copy(F, B)
S = SK(F); assert S.get(K, 62) == 50 and S.get(K, 30) == [['SID_ブレイズ中']] and S.F[19][0] == 'タイミング'
W = {19: 2, 26: 3, 27: 0, 28: 0, 29: 0, 37: S.get('SID_[e]FW_OB_Leda', 37)}
for j, v in W.items():
    if S.get(K, j) != v: S.num(K, j, v)
S.save(F)
X, Y = SK(B), SK(F); print([(k, Y.F[j][0], j, X.get(k, j), Y.get(k, j)) for k in Y.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)])
