"""Owner 2026-12-09: "can you refine dagda's club?" then "can you make it add hit too". Reading taken: each refine step of Dagda's Club
also adds Hit. No weapon in the game gains Hit on refining (113 refine chains checked, all +0), so the amount is my pick: +10 per step
(Item 命中, field 36: 5 -> 15 / 25 / 35 for +1 / +2 / +3). The unrefined club and Dagda's Dark Club keep 5.
Backup Item.before_dagdahit.bin (first run); idempotent (values from the vanilla Hit); diffs the result against the backup."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'
BK = '/home/claude/p1rec/Item.before_dagdahit.bin'
if not os.path.exists(BK): shutil.copy(G + 'Item.bin', BK)
I, VI, B = SK(G + 'Item.bin'), SK(V + 'Item.bin'), SK(BK)
assert I.F[36][0] == '命中' and I.F[36][1] in ('s8', 's16', 'u8', 'u16'), I.F[36]
K = ['IID_ダグザの棍棒' + s for s in ('', '＋１', '＋２', '＋３')]
base = VI.get(K[0], 36); assert base == 5 and all(VI.get(k, 36) == base for k in K)
for n, k in enumerate(K): I.num(k, 36, base + 10 * n)
I.save(G + 'Item.bin')
I = SK(G + 'Item.bin')
diff = [(k, j, B.get(k, j), I.get(k, j)) for k in I.rows if k for j in range(len(I.F)) if B.get(k, j) != I.get(k, j)]
for d in diff: print(d)
assert {d[0] for d in diff} <= set(K[1:]) and all(d[1] == 36 for d in diff)
print('changed', len(diff))
