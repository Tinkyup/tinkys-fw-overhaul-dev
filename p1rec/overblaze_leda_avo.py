"""Owner 2026-12-08: "Leda did not get the overblaze boost when she uses control over blaze to enter over blaze". SID_[e]FW_OB_Leda_combat (Avo+50) was a copy of an
Atk skill and tested its own strikes (対象 3, 1026 >= 1): off whenever Leda can't strike in that combat. Now the foe's strikes (対象 0), as the game's
SID_心の余裕 (Avo skill). One cell. Backup bak_obledaavo/ (first run). Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; B = '/home/claude/p1rec/bak_obledaavo/Skill.bin'; K = 'SID_[e]FW_OB_Leda_combat'
os.makedirs(os.path.dirname(B), exist_ok=True)
if not os.path.exists(B): shutil.copy(F, B)
S = SK(F); assert S.F[26][0] == '対象' and [S.get(K, j) for j in (27, 28, 29, 62)] == [1026, 4, 1, 50] and [S.get('SID_心の余裕', j) for j in (26, 27, 28, 29)] == [0, 1026, 4, 1]
if S.get(K, 26) != 0: S.num(K, 26, 0); S.save(F)
X, Y = SK(B), SK(F); print([(k, Y.F[j][0], j, X.get(k, j), Y.get(k, j)) for k in Y.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)])
