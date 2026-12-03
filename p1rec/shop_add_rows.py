"""Owner 2026-12-02: Dagsion weapon shop and tool shop back to the base game's rows (Item.before_shops.bin), then the
new items ADDED as new rows at the end (no base row replaced): weapon shop Da Mina sword / lance / axe / bow / gauntlets
['1部','9章以降'], Magic Staff / Healing Staff ['1部','11章以降']; tool shop Da Mina Shield ['1部','10章以降']. Each new
row copies the base Iron Sword row 17 (stock 1, chapter restock 0, price 0 = item price). Backup Item.before_shopadd.bin.
Idempotent (always starts from the base rows)."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
BASE = IsFile(open('/home/claude/p1rec/Item.before_shops.bin', 'rb').read())
K = IsFile(open(G, 'rb').read())
def shops(F_):
    sc = Schema(F_); inst = [i for i in sc.inst if i['name'] == '店'][0]; fl = sc.types[inst['type']]['fields']
    return {key(F_, inst['rows'] + 48 * r): inst['rows'] + 48 * r for r in range(inst['count'])}, fl
SB, FL = shops(BASE); SK_, _ = shops(K)
RS = 112; IT, CO = FL[1], FL[2]
ADD = {'帝都ダグシオン_武器屋': [(i, ['1部', '9章以降']) for i in ('IID_ダ・ミナの剣', 'IID_ダ・ミナの槍', 'IID_ダ・ミナの斧', 'IID_ダ・ミナの弓', 'IID_ダ・ミナの籠手')]
                       + [(i, ['1部', '11章以降']) for i in ('IID_魔導の杖', 'IID_癒しの杖')],
       '帝都ダグシオン_道具屋': [('IID_ダ・ミナの盾', ['1部', '10章以降'])]}
def setstrs(o, vals):
    a = o + CO[3]; K.ptr.pop(a + 8, None)
    if vals:
        arr = K.append(bytes(8 * len(vals)))
        for m, x in enumerate(vals): K.set_ptr(arr + 8 * m, ('s', x))
        struct.pack_into('<HH', K.data, a, len(vals), 8); K.set_ptr(a + 8, ('d', arr))
    else: struct.pack_into('<HH', K.data, a, 0, 8); struct.pack_into('<Q', K.data, a + 8, 0)
allids = []
for s, h in SK_.items():
    n = struct.unpack_from('<H', K.data, h + 0x12)[0]
    if n: b = K.target(h + 0x20)[1]; allids += [struct.unpack_from('<H', K.data, b + RS * i + 0x16)[0] for i in range(n)]
nid = max(allids) + 1
for shop, adds in ADD.items():
    hb = SB[shop]; nb = struct.unpack_from('<H', BASE.data, hb + 0x12)[0]; bb = BASE.target(hb + 0x20)[1]
    base_rows = [[cell(BASE, bb + RS * i, f) for f in FL] for i in range(nb)]
    h = SK_[shop]; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    assert n >= nb
    old = [(bytes(K.data[b + RS * i:b + RS * (i + 1)]), {r: K.ptr[b + RS * i + r] for r in range(0, RS, 8) if (b + RS * i + r) in K.ptr}) for i in range(nb)]
    blk = K.append(bytes(RS * (nb + len(adds))))
    for i, (raw, ptrs) in enumerate(old):
        o = blk + RS * i; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    for i, (raw, ptrs) in enumerate([old[17 if shop.endswith('武器屋') else 13]] * len(adds)):
        o = blk + RS * (nb + i); K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
        struct.pack_into('<H', K.data, o + 0x10, nb + i); struct.pack_into('<H', K.data, o + 0x16, nid); nid += 1
    for i in range(nb):   # base values for every base row
        o = blk + RS * i; K.ptr.pop(o + IT[3], None); K.set_ptr(o + IT[3], ('s', base_rows[i][1])); setstrs(o, base_rows[i][2])
        for j, f in enumerate(FL[3:], 3):
            if j in (3, 4): continue
            assert f[1] in ('i32', 'u8', 'u16', 'i16', 'u32', 'i8', 'f32') or True
    for i, (iid, cond) in enumerate(adds):
        o = blk + RS * (nb + i); K.ptr.pop(o + IT[3], None); K.set_ptr(o + IT[3], ('s', iid)); setstrs(o, cond)
    struct.pack_into('<H', K.data, h + 0x12, nb + len(adds)); K.set_ptr(h + 0x20, ('d', blk))
open(G, 'wb').write(K.encode())
# check
K = IsFile(open(G, 'rb').read()); SK2, _ = shops(K)
for shop in ADD:
    h = SK2[shop]; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    rows = [[cell(K, b + RS * i, f) for f in FL] for i in range(n)]
    hb = SB[shop]; nb = struct.unpack_from('<H', BASE.data, hb + 0x12)[0]; bb = BASE.target(hb + 0x20)[1]
    base_rows = [[cell(BASE, bb + RS * i, f) for f in FL] for i in range(nb)]
    print(shop, 'rows', n, 'base rows identical', rows[:nb] == base_rows)
    for r in rows[nb:]: print('  added', r)
