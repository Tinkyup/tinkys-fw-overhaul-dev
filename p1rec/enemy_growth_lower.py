"""Owner 2026-12-07 ("enemies are having ridiculous stats"; choices "A bit stronger" = 300 / 350 / 400, "Remove it" = the named
enemies' +10). Run after enemy_tiers.py (which rebuilds Job.bin / Person.bin from 2026-12-04 backups; do not re-run it alone).
Job.bin generic growth (fields 56-63, HP..Res): each class total 400 / 450 / 500 -> 100 less, same spread (largest remainder).
The packed base-game values (fields 65 / 76, Original Difficulty) stay. Person.bin: the rows with the +10 marker (field 96 = 10,
bak_enemytiers/buffed.json): -10 on each own growth set, marker 0. In place, computed from bak_growthlower/, idempotent.
2026-12-07, owner: "Monsters shouldn't drop as they are not over leveled / Remove the 20% boost from older mod":
- Monster classes (rank 0 except JID_無職) keep 400 / 450 / 500; monster persons (monster class, or no class and a monster word in
  the ID) keep their growths, also Lyrah's dragon PID_SC00_14_ライラー竜 (one of the 193: its +10 and marker stay).
- Every other person without the roster flag whose own growths are the base game's x1.2: back to the base game's values. Rows
  placed only on the player's side (Dispos 軍 0, CmdBtl P / A, 進撃固定; guests) too, since the owner's "Remove 20% on guests too
  (NOT army units)" (2026-12-07); army units have the roster flag and are never touched. List: bak_growthlower/x12.json."""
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
J0, J = SK(BK + 'Job.bin'), SK(G + 'Job.bin')
MON = {k for k in J0.rows if k and J0.get(k, 3) == 0 and k != 'JID_無職' and sum(J0.get(k, 56 + i) for i in range(8))}
n = collections.Counter(); want = {}
for k in J0.rows:
    if not k: continue
    c = [J0.get(k, 56 + i) for i in range(8)]
    if not sum(c): continue
    assert sum(c) in (400, 450, 500), (k, sum(c)); T = sum(c) - (0 if k in MON else 100); n['monster' if k in MON else 'human', T] += 1
    for i, v in enumerate(scale(c, T)): want[k, 56 + i] = v
P0, P = SK(BK + 'Person.bin'), SK(G + 'Person.bin'); wp = {}
L = [k for k in P0.rows if k and P0.get(k, 96) == 10]; assert set(L) == set(json.load(open('/home/claude/p1rec/bak_enemytiers/buffed.json')))
WORDS = {k[4:] for k in MON if not k.startswith('JID_FW')} | {'スケルトン', 'タイタニス', 'マミー', 'ドラゴン', 'ヒュドラ', 'ゴーレム'}
def monster(k):
    c = P0.get(k, 7)
    return c in MON or (c in (None, '', 'JID_無職') and any(w in k for w in WORDS))
for k in L:
    if monster(k): print('monster among the named, kept:', k); continue
    wp[k, 96] = 0
    for i in range(9):
        v = P0.get(k, 87 + i)
        if v: assert v > 10, (k, i, v); wp[k, 87 + i] = v - 10
# ---- the older x1.2: sides as enemy_tiers.py reads them (its read-only part)
src = open('/home/claude/p1rec/enemy_tiers.py').read(); ns = {}
exec(src[src.index('import sys, os, shutil'):src.index("for f in ('Job.bin', 'Person.bin'):")] +
     src[src.index('# ---- who gets +10'):src.index("P0 = SK(BK + 'Person.bin'); P = SK")], ns)
side = ns['side']; PV = SK('/home/claude/gd/x/GameData/Person.bin'); x12 = []; guests = []; both = []; mons = 0
for k in P0.rows:
    if not k or k not in PV.rows or P0.get(k, 3) & 1: continue
    a = [wp.get((k, 87 + i), P0.get(k, 87 + i)) or 0 for i in range(9)]; b = [PV.get(k, 87 + i) or 0 for i in range(9)]
    if a == b or not all(x in (int(y * 1.2), round(y * 1.2), -(-y * 6 // 5)) for x, y in zip(a, b)): continue
    if monster(k): mons += 1; continue
    sd = side.get(k, set())
    if sd & {'m0', 'cP', 'cA'}:
        (both if sd & {'m1', 'gmap', 'cE', 'cB'} else guests).append(k)
    x12.append(k)
    for i in range(9): wp[k, 87 + i] = b[i]
json.dump({'removed': x12, 'of these, player side only (guests)': guests, 'of these, on both sides': both}, open(BK + 'x12.json', 'w'), ensure_ascii=False, indent=0)
print('x1.2 removed', len(x12), '(on both sides', len(both), both[:60], ') guests', len(guests), 'kept monsters', mons)
for T, W, f in ((J, want, 'Job.bin'), (P, wp, 'Person.bin')):
    for (k, j), v in W.items(): T.num(k, j, v)
    T.save(G + f); A, B = SK(BK + f), SK(G + f); assert list(A.rows) == list(B.rows)
    for k, j in W: assert B.get(k, j) == W[k, j], (k, j)
    d = [(k, A.F[j][0]) for k in A.rows if k for j in range(len(A.F)) if (k, j) not in W and A.get(k, j) != B.get(k, j)]
    print(f, 'cells set', len(W), 'other differences', len(d), d[:5])
print('classes', dict(n), 'named enemies', len(L))
