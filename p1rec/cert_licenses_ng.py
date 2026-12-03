"""Owner 2026-12-03 (chose "Yes, all from start"): with no exam level requirement in NG+, the Dagsion certification vendor
also sells the Beginner, Intermediate and Advanced Licenses from the start of NG+ (Master: master_cert_ng.py, 2026-12-02).
Part 1 rows: 0 Beginner ['1部','4章以降'], 1 Intermediate ['1部','6章以降'], 2 Advanced ['1部','10章以降'].
Adds three rows at the end of 帝都ダグシオン_手形屋, each a copy of its normal row (same stock / restock), with
販売条件 ['1部','FW_周回','3章以前'] / ['1部','FW_周回','5章以前'] / ['1部','FW_周回','9章以前'] (FW_周回 = NG+ active,
written at hub load by orpheus_roam_code.py; the N章以前 keys are the game's own, strings 0x1B174E3 / 0x1B0BE58 /
0x1B362B1, used by vanilla Item.bin shop rows). From the chapter where the normal row starts it takes over, so the two never
show together. Existing rows unchanged (added rows only). Backup Item.before_certng.bin. Idempotent."""
import sys, struct, os, shutil
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
from isfile import IsFile; from isschema import Schema; from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Item.bin'
BK = '/home/claude/p1rec/Item.before_certng.bin'
if not os.path.exists(BK): shutil.copy(G, BK)
SHOP = '帝都ダグシオン_手形屋'; RS = 112
ADD = [(0, 'IID_下級資格手形', ['1部', '4章以降'], ['1部', 'FW_周回', '3章以前']),
       (1, 'IID_中級資格手形', ['1部', '6章以降'], ['1部', 'FW_周回', '5章以前']),
       (2, 'IID_上級資格手形', ['1部', '10章以降'], ['1部', 'FW_周回', '9章以前'])]
K = IsFile(open(G, 'rb').read())
def shops(F_):
    sc = Schema(F_); inst = [i for i in sc.inst if i['name'] == '店'][0]; fl = sc.types[inst['type']]['fields']
    return {key(F_, inst['rows'] + 48 * r): inst['rows'] + 48 * r for r in range(inst['count'])}, fl
S, FL = shops(K); IT, CO = FL[1], FL[2]
h = S[SHOP]; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
rows = [[cell(K, b + RS * i, f) for f in FL] for i in range(n)]
if all(any(r[1] == it and r[2] == co for r in rows) for _, it, _, co in ADD):
    print('already present'); sys.exit()
assert not any(any(r[1] == it and r[2] == co for r in rows) for _, it, _, co in ADD), 'partly present'
for src, it, oc, _ in ADD: assert rows[src][1] == it and rows[src][2] == oc, rows[src]
allids = []
for s, hh in S.items():
    c = struct.unpack_from('<H', K.data, hh + 0x12)[0]
    if c: bb = K.target(hh + 0x20)[1]; allids += [struct.unpack_from('<H', K.data, bb + RS * i + 0x16)[0] for i in range(c)]
nid = max(allids) + 1
old = [(bytes(K.data[b + RS * i:b + RS * (i + 1)]), {r: K.ptr[b + RS * i + r] for r in range(0, RS, 8) if (b + RS * i + r) in K.ptr}) for i in range(n)]
blk = K.append(bytes(RS * (n + len(ADD))))
for i, (raw, ptrs) in enumerate(old + [old[a[0]] for a in ADD]):
    o = blk + RS * i; K.data[o:o + RS] = raw
    for r, v in ptrs.items(): K.ptr[o + r] = v
for k, (_, _, _, COND) in enumerate(ADD):
    o = blk + RS * (n + k)
    struct.pack_into('<H', K.data, o + 0x10, n + k); struct.pack_into('<H', K.data, o + 0x16, nid + k)
    nm = o + FL[0][-1]; K.ptr.pop(nm, None); K.data[nm:nm + 8] = bytes(8)   # 名前 only on the shop's first row
    a = o + CO[3]; K.ptr.pop(a + 8, None)
    arr = K.append(bytes(8 * len(COND)))
    for m, x in enumerate(COND): K.set_ptr(arr + 8 * m, ('s', x))
    struct.pack_into('<HH', K.data, a, len(COND), 8); K.set_ptr(a + 8, ('d', arr))
struct.pack_into('<H', K.data, h + 0x12, n + len(ADD)); K.set_ptr(h + 0x20, ('d', blk))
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
