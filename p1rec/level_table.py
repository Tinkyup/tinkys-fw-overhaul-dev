"""Owner 2026-12-01 (No Level Cap boon, max level 255): Growth.bin EID_ユニットレベル gets levels 100-255.
Verified layout: group header at data +64 (u16 +0x12 = row count 99, data pointer +0x20 -> rows at +256); rows are 40
bytes: +0x10 u16 index, +0x12/+0x14 u16 1/1, +0x16 u16 id, +0x20 LV (u8), +0x22 必要経験 (u16). Levels 2-99 need 100
each. New rows: copies of the level-99 row, LV 100..255, 必要経験 100, index 99..254, ids above the file's largest.
The game builds its level table (vector at 0x2219A18) from this group; level_cap_code.py keeps the cap at 99 unless the
boon is bought. Idempotent (does nothing if the group already has 255 rows)."""
import sys, struct
sys.path.insert(0, '/home/claude')
from isfile import IsFile
from isschema import Schema
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'
K = IsFile(open(P, 'rb').read())
H = K.find_label('EID_ユニットレベル'); assert H == 64
n = struct.unpack_from('<H', K.data, H + 0x12)[0]
base = K.ptr[H + 0x20][1]; RS = 40; TOP = 255
if n == 99:
    last = base + RS * 98
    assert K.data[last + 0x20] == 99 and struct.unpack_from('<H', K.data, last + 0x22)[0] == 100
    nxt = base + RS * 99
    assert K.ptr[112 + 0x20] == ('d', nxt)                     # next group's rows start right after ours
    S = Schema(K); ids = []
    for x in S.inst:
        t = S.types[x['type']]
        ids += [struct.unpack_from('<H', K.data, x['rows'] + t['rs'] * r + 0x16)[0] for r in range(x['count'])]
    for h in (64, 112, 160, 208):
        b = K.ptr[h + 0x20][1]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        ids += [struct.unpack_from('<H', K.data, b + RS * r + 0x16)[0] for r in range(c)]
    gid = max(ids)
    add = TOP - 99
    K.insert(nxt, RS * add)
    src = bytes(K.data[last:last + RS]); sp = {sl - last: v for sl, v in K.ptr.items() if last <= sl < last + RS}
    for k in range(add):
        a = nxt + RS * k
        K.data[a:a + RS] = src
        for o, v in sp.items(): K.ptr[a + o] = v; K.slot_order.append(a + o)
        struct.pack_into('<H', K.data, a + 0x10, 99 + k)
        struct.pack_into('<H', K.data, a + 0x16, gid + 2 + k)
        K.data[a + 0x20] = 100 + k
    struct.pack_into('<H', K.data, H + 0x12, TOP)
    open(P, 'wb').write(K.encode())
K = IsFile(open(P, 'rb').read()); d = K.data
n = struct.unpack_from('<H', d, 64 + 0x12)[0]; base = K.ptr[64 + 0x20][1]
rows = [(d[base + 40 * r + 0x20], struct.unpack_from('<H', d, base + 40 * r + 0x22)[0]) for r in range(n)]
assert [r[0] for r in rows] == list(range(1, 256)) and rows[0][1] == 0 and all(r[1] == 100 for r in rows[1:])
nb = K.ptr[112 + 0x20][1]
print('levels', n, rows[:2], rows[98:101], rows[-1], 'next group first row LV', d[nb + 0x20], struct.unpack_from('<H', d, nb + 0x22)[0])
