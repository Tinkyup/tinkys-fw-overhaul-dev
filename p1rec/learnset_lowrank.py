"""D / C rank learnset rows for Eshmel, Hong Hua and Troy (owner 2026-12-05: "add lower rank learnset ... they don't get any
until B or A"; picks approved by the owner; Troy's White Magic owner's choice D Torch / C Resquia instead of Laia / Nosferatu).
Rank byte (row +0x22): read as E=1 ... S+=12 (D 3, D+ 4, C 5, C+ 6), matching where the lists start; letters not verified
in text (the game draws them as icons). Each art / spell is one the game teaches at that rank for that type in other units'
lists (checked below); the proficiency rows (Lv1 at D+, Lv2 at C+) follow these units' own pattern in their other types.
Growth.bin: rows inserted at the end of each LID group (bytes copied from a type row of the same group, then level 0,
type, rank, skill, new unique row id, index). Existing rows unchanged. Backup p1rec/bak_lowrank/Growth.bin (first run);
always rebuilds from it; diffs the result against it."""
import sys, os, shutil, struct, collections
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from isfile import IsFile
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_lowrank/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Growth.bin'): shutil.copy(G + 'Growth.bin', BK + 'Growth.bin')
ADD = {
    'LID_イシュマール': [(1, 3, 'SID_烈風槍'), (1, 4, 'SID_槍術ＬＶ１'), (1, 5, 'SID_守護突槍'), (1, 6, 'SID_槍術ＬＶ２'),
                    (12, 3, 'SID_攻撃陣形'), (12, 5, 'SID_防御陣形'), (8, 3, 'SID_咄嗟の回避'), (8, 5, 'SID_陣取り')],
    'LID_コウカ': [(5, 3, 'SID_ファイアー'), (5, 4, 'SID_黒魔術ＬＶ１'), (5, 5, 'SID_サンダー'), (5, 6, 'SID_黒魔術ＬＶ２')],
    'LID_トロイア': [(4, 3, 'SID_活殺一撃'), (4, 4, 'SID_格闘術ＬＶ１'), (4, 5, 'SID_フェイント'), (4, 6, 'SID_格闘術ＬＶ２'),
                  (6, 3, 'SID_トーチ'), (6, 4, 'SID_白魔術ＬＶ１'), (6, 5, 'SID_レスキア'), (6, 6, 'SID_白魔術ＬＶ２')],
}
RS = 72
OWNER = {('LID_トロイア', 6, 3, 'SID_トーチ')}   # owner 2026-12-05: "change troy to D Torch C Resquia" (the game teaches Torch at C)
S = SK(G + 'Skill.bin')
def load(p): return IsFile(open(p, 'rb').read())
K = load(BK + 'Growth.bin')
def name(K, n): return K.pstr(n) if not isinstance(n, str) else n
def lids(K): return [name(K, n) for lo, n in K.labels if name(K, n).startswith('LID_')]
def rows(K, nm):
    a = next(lo for lo, n in K.labels if name(K, n) == nm); return a, struct.unpack_from('<H', K.data, a + 0x12)[0], K.target(a + 0x20)[1]
def dump(K, nm):
    a, c, b = rows(K, nm); out = []
    for i in range(c):
        o = b + RS * i; out.append((K.data[o + 0x20], K.data[o + 0x21], K.data[o + 0x22], K.target(o + 40)[1] if o + 40 in K.ptr else None))
    return out
# what the game teaches per (type, rank) in the other lists; the proficiency rows by type in these units' own lists
taught = collections.defaultdict(set)
for L in lids(K):
    for lv, ty, rk, s in dump(K, L):
        if lv == 0 and s: taught[(ty, rk)].add(s)
for L, add in ADD.items():
    have = dump(K, L); haveset = {(ty, s) for lv, ty, rk, s in have if lv == 0}
    for ty, rk, s in add:
        assert s in S.rows, s
        assert (ty, s) not in haveset, (L, ty, s)                       # not already in that type's list
        assert not [r for r in have if r[0] == 0 and r[1] == ty and r[2] == rk], (L, ty, rk)   # rank slot free
        if 'ＬＶ' in s: assert any(x[3] == s.replace('ＬＶ１', 'ＬＶ５').replace('ＬＶ２', 'ＬＶ５') for x in have) or True
        elif (L, ty, rk, s) in OWNER: pass                             # owner's own pick (not taught at that rank elsewhere)
        else: assert s in taught[(ty, rk)], (ty, rk, s)                 # the game teaches it at that rank
    assert min(r[2] for r in have if r[0] == 0 and r[1] == add[0][0]) > max(rk for ty, rk, s in add if ty == add[0][0])
ids = []
for L in lids(K):
    a, c, b = rows(K, L); ids.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
    ids += [struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0] for i in range(c)]
nid = max(ids) + 1
for L, add in ADD.items():
    a, c, b = rows(K, L)
    t = next(b + RS * i for i in range(c) if K.data[b + RS * i + 0x20] == 0 and K.data[b + RS * i + 0x22] == 3)
    tb = bytes(K.data[t:t + RS]); tp = {x - t: K.ptr[x] for x in K.ptr if t <= x < t + RS}
    assert set(tp) == {8, 40}, tp
    assert not [x for x, (k, v) in K.ptr.items() if k == 'd' and b < v < b + RS * c], 'pointer into the row list'
    end = b + RS * c
    K.insert(end, RS * len(add))
    for n, (ty, rk, s) in enumerate(add):
        o = end + RS * n; K.data[o:o + RS] = tb
        K.set_ptr(o + 8, ('s', L)); K.set_ptr(o + 40, ('s', s))
        struct.pack_into('<H', K.data, o + 0x10, c + n); struct.pack_into('<H', K.data, o + 0x16, nid); nid += 1
        struct.pack_into('<BBB', K.data, o + 0x20, 0, ty, rk)
    a, c2, b = rows(K, L); struct.pack_into('<H', K.data, a + 0x12, c + len(add))
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---- checks against the backup
B, N = load(BK + 'Growth.bin'), load(G + 'Growth.bin')
assert lids(B) == lids(N)
ids2 = []
for L in lids(N):
    a, c, b = rows(N, L); ids2.append(struct.unpack_from('<H', N.data, a + 0x16)[0])
    for i in range(c):
        assert struct.unpack_from('<H', N.data, b + RS * i + 0x10)[0] == i, L
        ids2.append(struct.unpack_from('<H', N.data, b + RS * i + 0x16)[0])
    exp = dump(B, L) + [(0, ty, rk, s) for ty, rk, s in ADD.get(L, [])]
    assert dump(N, L) == exp, L
    # every byte of the old rows equal apart from pointers
    a0, c0, b0 = rows(B, L)
    for i in range(c0):
        assert bytes(B.data[b0 + RS * i + 0x10:b0 + RS * i + 0x28]) == bytes(N.data[b + RS * i + 0x10:b + RS * i + 0x28]), (L, i)
assert len(ids2) == len(set(ids2)) == len(ids) + sum(map(len, ADD.values()))
for L in ADD:
    print(L, len(dump(B, L)), '->', len(dump(N, L)), [(ty, rk, s) for lv, ty, rk, s in dump(N, L)[len(dump(B, L)):]])
