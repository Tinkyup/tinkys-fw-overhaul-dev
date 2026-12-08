"""Owner 2026-12-08: "shouldn't her avoid get a flat +50 ?" (Leda) / "what about bertrand and orchel's hit +50 bonuses?". The three SID_[e]FW_OB_*_combat rows were in-combat rows
(timing 4) that needed the lord's own strikes (1026 >= 1). Now permanent bonuses like the game's Celestial Flow (SID_流気功１): timing 2, no condition but SID_ブレイズ中.
They go into unit+0x2A4 (Hit) / +0x2AC (Avo), read by the stat screens and combat (0x6E06E0, 0x79EE00). Leaving Overblaze (0x6CC640) removes SID_ブレイズ中 and
rebuilds the sums from zero (0x6CF3B0 -> 0x6C89A0 -> 0x902300 / 0x902540), so they end with it.
Was overblaze_leda_avo.py. Backup bak_obledaavo/ (first run). Idempotent."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'; B = '/home/claude/p1rec/bak_obledaavo/Skill.bin'
os.makedirs(os.path.dirname(B), exist_ok=True)
if not os.path.exists(B): shutil.copy(F, B)
S = SK(F); assert S.F[19][0] == 'タイミング'
for n, f in (('Leda', 62), ('Bertrand', 61), ('Orchel', 61)):
    K = 'SID_[e]FW_OB_%s_combat' % n; assert S.get(K, f) == 50 and S.get(K, 30) == [['SID_ブレイズ中']]
    for j, v in {19: 2, 26: 3, 27: 0, 28: 0, 29: 0, 37: S.get('SID_[e]FW_OB_' + n, 37)}.items():
        if S.get(K, j) != v: S.num(K, j, v)
S.save(F)
X, Y = SK(B), SK(F); print([(k, Y.F[j][0], j, X.get(k, j), Y.get(k, j)) for k in Y.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)])
