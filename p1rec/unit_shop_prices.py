"""Unit shops: row price by rarity. Rarity tier = max(価値, グレード) of the item (レア度 is 0 on all of them)."""
import sys, struct, collections
sys.path.insert(0, '/home/claude/p1rec'); sys.path.insert(0, '/home/claude/work72')
import shops
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
I = SK(P); N = [f[0] for f in I.F]; V = N.index('価値'); Gd = N.index('グレード')
TAB = {'Esmeralda': {1: 150, 2: 500, 3: 1500}, 'Majide': {1: 150, 2: 500, 3: 1500}, 'Mu': {1: 100, 2: 400, 3: 1200},
       'Leda': {1: 300}, 'Talimun': {1: 1000, 2: 3000, 3: 8000},
       'Credna': {1: 300, 2: 1000, 3: 3000, 4: 10000, 5: 30000},
       'Dietrich': {0: 5000, 1: 1000}, 'Fabio': {4: 10000, 5: 30000}}
SPECIAL = {'IID_ワンダーリーフ': 1500}
K, F, S = shops.load(P); n = 0; seen = collections.defaultdict(set)
for nm, o, tg, rows in S:
    u = nm.split('_')[1] if nm.startswith('FW_') else None
    if u not in TAB: continue
    for a, r in rows:
        k = str(r[1]); tier = max(I.get(k, V) or 0, I.get(k, Gd) or 0)
        p = SPECIAL.get(k, TAB[u][tier]); struct.pack_into('<H', K.data, a + 104, p); n += 1; seen[u].add((tier, p))
open(P, 'wb').write(K.encode())
print(n, {u: sorted(v) for u, v in seen.items()})
