"""Data half of repair_gesture_code.py (owner 2026-12-10: Repair plays the staff gesture, not the forge clip). SID_FW_修理 配置確率
0 -> 0xF5 (unused value; the code hook's trigger), and BMAPモーション back to 'Dance' (the forge clip, repair.py; undoes the
temporary repair_motion_test.py). Backup bak_repairgesture/Skill.bin (first run). In place, idempotent. Not tested in game."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_repairgesture/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
A = 'SID_FW_修理'
S = SK(G + 'Skill.bin'); assert (S.F[130][0], S.F[130][3], S.F[148][0]) == ('配置確率', 0x27A, 'BMAPモーション')
assert S.get(A, 130) in (0, 0xF5) and all(S.get(k, 130) != 0xF5 for k in S.rows if k != A)
if S.get(A, 130) != 0xF5: S.num(A, 130, 0xF5)
if S.get(A, 148) != 'Dance': S.sptr(A, 148, 'Dance')
S.save(G + 'Skill.bin')
B = SK(BK + 'Skill.bin'); N = SK(G + 'Skill.bin')
diff = [(k, N.F[j][0], B.get(k, j), N.get(k, j)) for k in N.rows for j in range(len(N.F)) if N.get(k, j) != (B.get(k, j) if k in B.rows else None)]
for d in diff: print(d)
assert all(d[0] == A and d[1] in ('配置確率', 'BMAPモーション') for d in diff), diff
print('repair gesture data: ok', len(diff), 'cells')
