"""Owner 2026-12-02: the Dagsion certification vendor did not sell Master Licenses in NG+ chapter 5. Cause: its Part 1
Master License row (row 3) has 販売条件 ['1部','10章以降'].
Adds one row at the end of 帝都ダグシオン_手形屋: copy of row 3 (IID_最上級資格手形, 在庫数 5, 章補給 5) with
販売条件 ['1部','FW_周回','9章以前'] (FW_周回 = NG+ active, written at hub load by orpheus_roam_code.py). From chapter 10
row 3 takes over, so the two never show together. Every other row unchanged. Backup Item.before_mastercertng.bin.
Idempotent."""
import sys, struct, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
BK = '/home/claude/p1rec/Item.before_mastercertng.bin'
if not os.path.exists(BK): shutil.copy(G, BK)
SHOP = '帝都ダグシオン_手形屋'; COND = ['1部', 'FW_周回', '9章以前']; RS = 112
K = IsFile(open(G, 'rb').read())
def shops(F_):
    sc = Schema(F_); inst = [i for i in sc.inst if i['name'] == '店'][0]; fl = sc.types[inst['type']]['fields']
    return {key(F_, inst['rows'] + 48 * r): inst['rows'] + 48 * r for r in range(inst['count'])}, fl
S, FL = shops(K); IT, CO = FL[1], FL[2]
h = S[SHOP]; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
rows = [[cell(K, b + RS * i, f) for f in FL] for i in range(n)]
if any(r[1] == 'IID_最上級資格手形' and r[2] == COND for r in rows):
    print('already present'); sys.exit()
assert rows[3][1] == 'IID_最上級資格手形' and rows[3][2] == ['1部', '10章以降'], rows[3]
allids = []
for s, hh in S.items():
    c = struct.unpack_from('<H', K.data, hh + 0x12)[0]
    if c: bb = K.target(hh + 0x20)[1]; allids += [struct.unpack_from('<H', K.data, bb + RS * i + 0x16)[0] for i in range(c)]
nid = max(allids) + 1
old = [(bytes(K.data[b + RS * i:b + RS * (i + 1)]), {r: K.ptr[b + RS * i + r] for r in range(0, RS, 8) if (b + RS * i + r) in K.ptr}) for i in range(n)]
blk = K.append(bytes(RS * (n + 1)))
for i, (raw, ptrs) in enumerate(old + [old[3]]):
    o = blk + RS * i; K.data[o:o + RS] = raw
    for r, v in ptrs.items(): K.ptr[o + r] = v
o = blk + RS * n
struct.pack_into('<H', K.data, o + 0x10, n); struct.pack_into('<H', K.data, o + 0x16, nid)
a = o + CO[3]; K.ptr.pop(a + 8, None)
arr = K.append(bytes(8 * len(COND)))
for m, x in enumerate(COND): K.set_ptr(arr + 8 * m, ('s', x))
struct.pack_into('<HH', K.data, a, len(COND), 8); K.set_ptr(a + 8, ('d', arr))
struct.pack_into('<H', K.data, h + 0x12, n + 1); K.set_ptr(h + 0x20, ('d', blk))
open(G, 'wb').write(K.encode())
K = IsFile(open(G, 'rb').read()); S2, _ = shops(K); h = S2[SHOP]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
new = [[cell(K, b + RS * i, f) for f in FL] for i in range(c)]
print('old rows identical', new[:n] == rows)
for r in new[n:]: print('added', r)
B = IsFile(open(BK, 'rb').read()); SB, _ = shops(B)
same = 0
for s in SB:
    if s == SHOP: continue
    def rr(F_, M, s):
        hh = M[s]; c = struct.unpack_from('<H', F_.data, hh + 0x12)[0]
        if not c: return []
        bb = F_.target(hh + 0x20)[1]; return [[cell(F_, bb + RS * i, f) for f in FL] for i in range(c)]
    assert rr(B, SB, s) == rr(K, S2, s), s; same += 1
print('other shops unchanged', same)
