"""Dagsion market sells Wonder Leaves: one new row, no condition (Part 1 and Part 3), 500 G, unlimited stock."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/p1rec')
import shops
from isfile import IsFile
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
SHOP = '帝都ダグシオン_市場'; ITEM = 'IID_ワンダーリーフ'; PRICE = 500; RS = 112
K0, F0, S0 = shops.load(P)
assert not any(str(r[1]) == ITEM for nm, o, tg, rows in S0 if nm == SHOP for a, r in rows), 'already there'
K = IsFile(open(P, 'rb').read())
def grp():
    lo = [l for l, n in K.labels if n == SHOP][0]; return lo, struct.unpack_from('<H', K.data, lo + 0x12)[0], K.target(lo + 0x20)[1]
lo, c, b = grp(); tmpl = b
tb = bytes(K.data[tmpl:tmpl + RS]); tp = {t - tmpl: K.ptr[t] for t in K.ptr if tmpl <= t < tmpl + RS}
end = b + RS * c; K.insert(end, RS); lo, c, b = grp()
K.data[end:end + RS] = tb
for rel, v in tp.items(): K.ptr[end + rel] = v
gid = max(struct.unpack_from('<H', K.data, b + RS * k + 0x16)[0] for k in range(c))
struct.pack_into('<H', K.data, end + 0x10, c); struct.pack_into('<H', K.data, end + 0x16, gid + 1); struct.pack_into('<H', K.data, lo + 0x12, c + 1)
K.set_ptr(end + 40, ('s', ITEM))
K.ptr.pop(end + 64, None); struct.pack_into('<Q', K.data, end + 64, 0); struct.pack_into('<HH', K.data, end + 56, 0, 8)   # no condition
struct.pack_into('<H', K.data, end + 104, PRICE); K.data[end + 107] = 0; K.data[end + 108] = 0
open(P, 'wb').write(K.encode())
K1, F1, S1 = shops.load(P)
print([r for nm, o, tg, rows in S1 if nm == SHOP for a, r in rows][-2:])
a = {nm: [r for _, r in rows] for nm, o, tg, rows in S1}; b0 = {nm: [r for _, r in rows] for nm, o, tg, rows in S0}
print('changed shops:', [k for k in a if a[k] != b0.get(k)])
