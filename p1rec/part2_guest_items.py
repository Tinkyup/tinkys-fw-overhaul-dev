"""Part 2 per-chapter copies get their base-game starting items back (owner 2026-12-06: "all guests units only have a
weapon lootbox in their inventory"; owner chose "Vanilla items").
Undoes the Person part of "Part 2: lootboxes instead of the per-chapter weapons (2026-11-24)": every PID_SC30_* row whose
初期アイテム is a single weapon box (IID_*武具箱) and differs from the base game (gd/x/GameData/Person.bin) gets the base
game's list again (61 rows expected).
Code traced 2026-12-06 (agent report, CHANGES): 初期アイテム are only added by unit setup 0x6D3200 (loop 0x6D36B4) to a unit
that was just reset; the Part 2 deploy loop (0x741740) reuses an existing unit without setup, or builds a separate copy
from the row. Exact-person lookups (0x6EC820), so a copy never adds items to your own unit.
Person.bin backup p1rec/bak_p2items/Person.bin (first run); always rebuilds from it; diffs the result against it."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_p2items/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Person.bin'): shutil.copy(G + 'Person.bin', BK + 'Person.bin')
P = SK(BK + 'Person.bin'); V = SK('/home/claude/gd/x/GameData/Person.bin'); I = SK(G + 'Item.bin')
FI = next(i for i, f in enumerate(P.F) if f[0] == '初期アイテム'); assert P.F[FI][1:3] == ('data[]', 16), P.F[FI]
plan = {}
for k in P.rows:
    if not isinstance(k, str) or not k.startswith('PID_SC30_') or k not in V.rows: continue
    a, b = P.get(k, FI) or [], V.get(k, FI) or []
    if a != b and len(a) == 1 and a[0].endswith('武具箱'):
        for x in b: assert x in I.rows, (k, x)
        plan[k] = b
assert len(plan) == 61, len(plan)
for k, b in plan.items(): P.strs(k, FI, b)
P.save(G + 'Person.bin')
# ---- checks against the backup
B, N = SK(BK + 'Person.bin'), SK(G + 'Person.bin')
assert list(B.rows) == list(N.rows)
for k in B.rows:
    for j in range(len(B.F)):
        if k in plan and j == FI: assert N.get(k, j) == plan[k], k
        else: assert B.get(k, j) == N.get(k, j), (k, B.F[j][0])
print('rows restored', len(plan))
for k, b in list(plan.items())[:5]: print(' ', k, b)
