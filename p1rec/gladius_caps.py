"""Owner 2026-12-04 (Gladius recruit plan): Gladius's personal stat caps (Person.bin fields 98-106, HP..Cha) 99 -> 255,
as for the other recruits (CHANGES "Stat caps raised from 99 to 255"; he was not among the 73 units then). The game uses
the lower of person and class cap; class caps are already 255. Backup bak_gladius_caps/Person.bin; idempotent."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_gladius_caps/'
if not os.path.isdir(BK): os.makedirs(BK); shutil.copy(G + 'Person.bin', BK + 'Person.bin')
P = SK(G + 'Person.bin'); PID = 'PID_グラディウス'
assert [P.F[98 + j][0] for j in range(9)] == ['HP', '力', '魔力', '技', '速さ', '幸運', '守備', '魔防', '魅力']
assert all(P.get(PID, 98 + j) in (99, 255) for j in range(9))
for j in range(9): P.num(PID, 98 + j, 255)
P.save(G + 'Person.bin')
P0 = SK(BK + 'Person.bin'); P = SK(G + 'Person.bin')
d = [(k, P.F[j][0], j) for k in P.rows if k for j in range(len(P.F)) if P.get(k, j) != P0.get(k, j)]
assert list(P.rows) == list(P0.rows) and all(k == PID and 98 <= j <= 106 for k, _, j in d), d
print(PID, [P0.get(PID, 98 + j) for j in range(9)], '->', [P.get(PID, 98 + j) for j in range(9)], 'fields changed', len(d))
