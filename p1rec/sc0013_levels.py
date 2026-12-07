"""Owner 2026-12-07: "i restarted the battle but enemies are still level 130+" (Part 3, Shenlo's map SC00_13). Every
PID_SC00_13_* row had the older mod base's blanket +10 on 相対成長; back to the base game's value (Shenlo 15 -> 5, Anatolia /
Sha Lan / Titanis 14 -> 4, soldiers 13 -> 3). In place, backup bak_sc0013/Person.bin, idempotent, diffed."""
import sys, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
F = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin'; BK = '/home/claude/p1rec/bak_sc0013/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Person.bin'): shutil.copy(F, BK + 'Person.bin')
P = SK(F); V = SK('/home/claude/gd/x/GameData/Person.bin'); j = [i for i, f in enumerate(P.F) if f[0] == '相対成長'][0]
rows = [k for k in P.rows if k and k.startswith('PID_SC00_13_')]
for k in rows:
    if P.get(k, j) != V.get(k, j): P.num(k, j, V.get(k, j))
P.save(F)
A, B = SK(BK + 'Person.bin'), SK(F)
d = [(k, B.F[i][0], A.get(k, i), B.get(k, i)) for k in B.rows for i in range(len(B.F)) if A.get(k, i) != B.get(k, i)]
assert all(k in rows and n == '相対成長' and a - b == 10 for k, n, a, b in d), d
print(len(rows), 'rows,', len(d), 'changed', [(k[12:], b) for k, n, a, b in d])
