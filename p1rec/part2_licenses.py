"""Owner 2026-12-08: "add licenses to a Part 2 shop", NG+ only.
No shop sells licenses in Part 2 and the Part 2 hubs have no license seller. Their exam proctors stand in the war camp (Hub_200
キャラ_A1, chapters 2-4) and in Megaera (Hub_Btl_012 キャラ_A1_2部, chapter 1).
Item.bin: four rows at the end of 帝都ダグシオン_手形屋, copies of its Part 1 rows 0 / 1 / 2 / 3 (Beginner, Intermediate, Advanced,
Master; stock unlimited, owner 2026-12-08) with 販売条件 ['2部','FW_周回'].
Hub_200.bin / Hub_Btl_012.bin (new in the mod, from the update's files): one row each, the Dagsion license seller
(PID_拠点_手形屋受付) beside the proctor, with Dagsion's scripts (slots 1-3 conditions, slot 4 action): 施設アクセス可拡張 Shop,
施設アクセス可 ClassExaminer, フラグチェック FW_周回 | 施設開始拡張. Access check 0x101B140: Shop has no Part test and ends in the same
shop lookup as LedDrink, the drink vendor of both hubs. His lines are in Shop.msbt, like the stable's and drink vendor's there.
Positions: about 2.3 from each proctor, not checked on screen.
Backup bak_part2lic/Item.bin. Idempotent."""
import sys, struct, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
GD = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; VAN = '/home/claude/gd/x/GameData/'
G = GD + 'Item.bin'; BK = '/home/claude/p1rec/bak_part2lic/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Item.bin'): shutil.copy(G, BK + 'Item.bin')
SHOP = '帝都ダグシオン_手形屋'; COND = ['2部', 'FW_周回']; RS = 112
ADD = [(0, 'IID_下級資格手形'), (1, 'IID_中級資格手形'), (2, 'IID_上級資格手形'), (3, 'IID_最上級資格手形')]
def shops(K):
    sc = Schema(K); i = [i for i in sc.inst if i['name'] == '店'][0]; fl = sc.types[i['type']]['fields']; out = {}
    for r in range(i['count']):
        h = i['rows'] + 48 * r; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1] if n else None
        out[key(K, h)] = (h, n, b, [[cell(K, b + RS * q, f) for f in fl] for q in range(n)])
    return out, fl
K = IsFile(open(G, 'rb').read()); S, FL = shops(K); h, n, b, rows = S[SHOP]
have = [r for r in rows if r[2] == COND]
if not have:
    for src, it in ADD: assert rows[src][1] == it and rows[src][2][0] == '1部', rows[src]
    nid = max(struct.unpack_from('<H', K.data, v[2] + RS * q + 0x16)[0] for v in S.values() for q in range(v[1])) + 1
    old = [(bytes(K.data[b + RS * i:b + RS * (i + 1)]), {r: K.ptr[b + RS * i + r] for r in range(0, RS, 8) if (b + RS * i + r) in K.ptr}) for i in range(n)]
    blk = K.append(bytes(RS * (n + 4)))
    for i, (raw, ptrs) in enumerate(old + [old[s] for s, _ in ADD]):
        o = blk + RS * i; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    for k in range(4):
        o = blk + RS * (n + k); struct.pack_into('<H', K.data, o + 0x10, n + k); struct.pack_into('<H', K.data, o + 0x16, nid + k)
        K.data[o + FL[7][3]] = K.data[o + FL[8][3]] = 0      # 在庫数 / 章補給 0 / 0 = unlimited (the game's wooden weapons)
        K.ptr.pop(o + FL[0][3], None); struct.pack_into('<Q', K.data, o + FL[0][3], 0)      # 名前: only a shop's first row has it
        a = o + FL[2][3]; K.ptr.pop(a + 8, None); arr = K.append(bytes(8 * len(COND)))
        for m, x in enumerate(COND): K.set_ptr(arr + 8 * m, ('s', x))
        struct.pack_into('<HH', K.data, a, len(COND), 8); K.set_ptr(a + 8, ('d', arr))
    struct.pack_into('<H', K.data, h + 0x12, n + 4); K.set_ptr(h + 0x20, ('d', blk))
    open(G, 'wb').write(K.encode())
A, _ = shops(IsFile(open(BK + 'Item.bin', 'rb').read())); B, _ = shops(IsFile(open(G, 'rb').read())); assert list(A) == list(B)
for s in A:
    if s != SHOP: assert A[s][3] == B[s][3], s
new = B[SHOP][3]; k0 = A[SHOP][1]; assert new[:k0] == A[SHOP][3] and len(new) == k0 + 4
for (src, it), r in zip(ADD, new[k0:]): assert r[0] is None and r[1] == new[src][1] and r[3:7] == new[src][3:7] and r[7:] == [0, 0] and r[2] == COND; print('added', r)
# other tables of Item.bin
def tabs(f):
    K = IsFile(open(f, 'rb').read()); sc = Schema(K); out = {}
    for i in sc.inst:
        if i['name'] == '店': continue
        t = sc.types[i['type']]; L = []
        for r in range(i['count']):
            for q in t['fields']:
                try: L.append(cell(K, i['rows'] + t['rs'] * r, q))
                except Exception: L.append('?')
        out[i['name']] = L
    return out
assert tabs(BK + 'Item.bin') == tabs(G); print('Item.bin: other shops and tables unchanged')
SRC = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]; P0 = "P='%sHubDispos/Hub_000.bin'" % GD; assert P0 in SRC
def load(f): ns = {}; exec(SRC.replace(P0, 'P=%r' % f), ns); return ns
def dump(ns):
    rs, sl = ns['CH']; out = {}
    for _, name in ns['F'].labels:
        if not name.startswith('キャラ'): continue
        lo, c, b = ns['grp'](name); out[name] = [(ns['s'](b + rs * k + 32), ns['s'](b + rs * k + 40), bytes(ns['F'].data[b + rs * k + 80:b + rs * k + 96]), [(ns['s'](b + rs * k + so), ) for so, ao in sl], ns['get_scripts'](b + rs * k, sl)) for k in range(c)]
    return out
SC = [('施設アクセス可拡張', ['Shop', SHOP]), ('施設アクセス可', ['ClassExaminer']), ('フラグチェック', ['FW_周回']), ('施設開始拡張', ['1_Dagsion_ShopBill01_m01', 'Shop', SHOP])]
for f, grp, lab, pos in (('Hub_200', 'キャラ_A1', '資格試験担当官', (131.9, 0.41, 99.3, -29.6)), ('Hub_Btl_012', 'キャラ_A1_2部', '資格試験担当官', (69.2, -0.19, 56.2, -100.0))):
    P = GD + 'HubDispos/%s.bin' % f; V = VAN + 'HubDispos/%s.bin' % f
    ns = load(V); rs, sl = ns['CH']; assert len(sl) == 6
    t = ns['find_rows'](grp, rs, lab); assert len(t) == 1, t
    assert ns['s'](t[0] + sl[0][0]) == '施設アクセス可' and ns['s'](t[0] + sl[3][0]) == '施設開始拡張', 'slots'
    o = ns['append_row'](grp, rs, t[0]); F = ns['F']
    F.set_ptr(o + 32, ('s', 'PID_拠点_手形屋受付')); F.set_ptr(o + 40, ('s', '手形')); struct.pack_into('<4f', F.data, o + 80, *pos); ns['set_scripts'](o, sl, SC)
    open(P, 'wb').write(F.encode())
    a, b = dump(load(V)), dump(load(P)); assert list(a) == list(b)
    for g in a: assert b[g][:len(a[g])] == a[g] and len(b[g]) == len(a[g]) + (g == grp), g
    print(f, 'added', b[grp][-1][0], struct.unpack('<4f', b[grp][-1][2]), b[grp][-1][4])
