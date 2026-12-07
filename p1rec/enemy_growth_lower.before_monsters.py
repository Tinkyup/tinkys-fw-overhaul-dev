"""Owner 2026-12-07 ("enemies are having ridiculous stats"; choices "A bit stronger" = 300 / 350 / 400, "Remove it" = the named
enemies' +10). Run after enemy_tiers.py (which rebuilds Job.bin / Person.bin from 2026-12-04 backups; do not re-run it alone).
Job.bin generic growth (fields 56-63, HP..Res): each class total 400 / 450 / 500 -> 100 less, same spread (largest remainder).
The packed base-game values (fields 65 / 76, Original Difficulty) stay. Person.bin: the rows with the +10 marker (field 96 = 10,
bak_enemytiers/buffed.json): -10 on each own growth set, marker 0. In place, computed from bak_growthlower/, idempotent."""
import sys, os, shutil, json, collections
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_growthlower/'; os.makedirs(BK, exist_ok=True)
for f in ('Job.bin', 'Person.bin'):
    if not os.path.exists(BK + f): shutil.copy(G + f, BK + f)
def scale(vals, T):
    s = sum(vals); raw = [v * T / s for v in vals]; out = [int(x) for x in raw]
    for i in sorted(range(len(vals)), key=lambda i: -(raw[i] - out[i]))[:T - sum(out)]: out[i] += 1
    assert sum(out) == T; return out
J0, J = SK(BK + 'Job.bin'), SK(G + 'Job.bin'); n = collections.Counter(); want = {}
for k in J0.rows:
    if not k: continue
    c = [J0.get(k, 56 + i) for i in range(8)]
    if not sum(c): continue
    assert sum(c) in (400, 450, 500), (k, sum(c)); T = sum(c) - 100; n[T] += 1
    for i, v in enumerate(scale(c, T)): want[k, 56 + i] = v
P0, P = SK(BK + 'Person.bin'), SK(G + 'Person.bin'); wp = {}
L = [k for k in P0.rows if k and P0.get(k, 96) == 10]; assert set(L) == set(json.load(open('/home/claude/p1rec/bak_enemytiers/buffed.json')))
for k in L:
    wp[k, 96] = 0
    for i in range(9):
        v = P0.get(k, 87 + i)
        if v: assert v > 10, (k, i, v); wp[k, 87 + i] = v - 10
for T, W, f in ((J, want, 'Job.bin'), (P, wp, 'Person.bin')):
    for (k, j), v in W.items(): T.num(k, j, v)
    T.save(G + f); A, B = SK(BK + f), SK(G + f); assert list(A.rows) == list(B.rows)
    for k, j in W: assert B.get(k, j) == W[k, j], (k, j)
    d = [(k, A.F[j][0]) for k in A.rows if k for j in range(len(A.F)) if (k, j) not in W and A.get(k, j) != B.get(k, j)]
    print(f, 'cells set', len(W), 'other differences', len(d), d[:5])
print('classes', dict(n), 'named enemies', len(L))
