"""Learnset variety / synergy swaps for ten added units (owner 2026-12-06: audit "Draft all", then "Approve, update save").
28 rows, each an in-place swap of the art in one existing row (type and rank kept): p1rec/learnset_variety.json
[type, rank, old SID, new SID] per LID. Every new art is taught at that type / rank in some other list and is not already in
that type of the unit's list (asserted). Only the skill pointer (+40) of those rows changes; the result is diffed against the
backup. Backup p1rec/bak_variety/Growth.bin (first run); always rebuilds from it; idempotent."""
import sys, os, shutil, struct, json, collections
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from isfile import IsFile
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_variety/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Growth.bin'): shutil.copy(G + 'Growth.bin', BK + 'Growth.bin')
D = json.load(open('/home/claude/p1rec/learnset_variety.json'))
RS = 72
S = SK(G + 'Skill.bin')
def load(p): return IsFile(open(p, 'rb').read())
def name(K, n): return K.pstr(n) if not isinstance(n, str) else n
def lids(K): return [name(K, n) for lo, n in K.labels if name(K, n).startswith('LID_')]
def rows(K, nm):
    a = next(lo for lo, n in K.labels if name(K, n) == nm); return struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 0x20)[1]
def dump(K, nm):
    c, b = rows(K, nm)
    return [(K.data[b + RS * i + 0x20], K.data[b + RS * i + 0x21], K.data[b + RS * i + 0x22],
             K.target(b + RS * i + 40)[1] if b + RS * i + 40 in K.ptr else None) for i in range(c)]
K = load(BK + 'Growth.bin')
taught = collections.defaultdict(set)
for L in lids(K):
    for lv, ty, rk, s in dump(K, L):
        if lv == 0 and rk and s: taught[(ty, rk)].add(s)
for L, ch in D.items():
    c, b = rows(K, L); have = dump(K, L)
    for ty, rk, old, new in ch:
        assert new in S.rows, new
        hit = [i for i, r in enumerate(have) if r == (0, ty, rk, old)]
        assert len(hit) == 1, (L, ty, rk, old)
        assert not [r for r in have if r[0] == 0 and r[1] == ty and r[3] == new], (L, new)
        assert new in taught[(ty, rk)], (L, ty, rk, new)
        K.set_ptr(b + RS * hit[0] + 40, ('s', new))
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---- checks against the backup
B, N = load(BK + 'Growth.bin'), load(G + 'Growth.bin')
assert lids(B) == lids(N)
n = 0
for L in lids(B):
    exp = dump(B, L)
    for ty, rk, old, new in D.get(L, []):
        i = exp.index((0, ty, rk, old)); exp[i] = (0, ty, rk, new); n += 1
    assert dump(N, L) == exp, L
    cb, bb = rows(B, L); cn, bn = rows(N, L)
    for i in range(cb):
        assert bytes(B.data[bb + RS * i + 0x10:bb + RS * i + 0x28]) == bytes(N.data[bn + RS * i + 0x10:bn + RS * i + 0x28]), (L, i)
print('rows swapped', n)
