"""Owner 2026-12-06: "All tiers generic weapons - can you make their handle part to be the character's primary color like
on class mounts" (scope "all of them": swords, lances, axes, bows, gauntlets, shields). Code half; models: weapon_handle_models.py.
CharacterBuilder::CommitMaterialParams callback 0x10A7320 (only caller of the ChangeColor setters 0xBEE6A0 / 0xBEE840 /
0xBEE9E0; research 2026-12-06) runs over the unit's 12 model slots, including the hand weapons (Loc_L/R_Weapon):
Mat_Dress and Mat_Acc get R0/G0/B0 from colour struct +0x38/+0x3C/+0x40 (マスク０-２), Mat_Wep gets only R0 from +0x7C.
The struct holds the AssetTable colour fields in schema order without 肌パターン, so +0x7C = 武器色 (18th colour; inferred
from the layout), which is 0 on almost every row (set on golem / spell rows).
Patch (base IPS, records bak_wepcol/written.json): 0x10A742C 'add x3,x21,#0x7c' -> b stub: x3 = +0x7C when that word is not
0 (golems etc. keep their weapon colour), else +0x38 (the unit's first colour マスク０); back to 0x10A7430. w8 is free there
(0x10A7430-0x10A7438 do not read it; the bl clobbers it). Shields use Mat_Acc and already get マスク０-２.
Owner test 2026-12-06 (diagnostic: green if +0x7C != 0, red otherwise -> handles green): +0x7C is NOT 0 for normal units
(it holds a default; the magenta first seen in game), so the != 0 test always kept it. Now +0x7C is used only when it
equals a 武器色 value some AssetTable row sets (read from the mod's table at run time: spell / golem colours, and 1 from
weapon_colour_guard.py), else +0x38. w9 is free there too (caller-saved, clobbered by the bl). Previous version
weapon_colour_code.before_whitelist.py.
In place; run again after any script that rebuilds the IPS."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_wepcol/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
H = 0x10a742c
chk(0x10a7394, 'ldr x21, [x0, #8]'); chk(0x10a73b0, 'add x3, x21, #0x38'); chk(H, 'add x3, x21, #0x7c')
chk(0x10a7430, 'mov w2, #7'); chk(0x10a7434, 'mov x0, x19'); chk(0x10a7438, 'bl #0xbee6a0')
assert cover(H) is None, hex(H)
G = Gaps(0x1500000, 0x1600000)
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from isfile import IsFile
from isschema import Schema
from dump import cell
_K = IsFile(open(R + 'Mods/romfs/GameData/AssetTable.bin', 'rb').read()); _i = Schema(_K).inst[0]; _t = Schema(_K).types[_i['type']]
_f = next(f for f in _t['fields'] if f[0] == '武器色')
WC = sorted({cell(_K, _i['rows'] + _t['rs'] * r, _f) for r in range(_i['count'])} - {None, 0})
assert 0 < len(WC) <= 12, WC
items = [('L', 'S'), 'ldr w8,[x21,#0x7c]', 'add x3,x21,#0x7c']
for v in WC:
    items += ['mov w9,#%#x' % (v & 0xffff)] + (['movk w9,#%#x,lsl #16' % (v >> 16)] if v >> 16 else []) + ['cmp w8,w9', 'b.eq {K}']
items += ['add x3,x21,#0x38', ('L', 'K'), 'b @0x10a7430']
print('weapon colours kept:', [hex(v) for v in WC])
labels, code = G.assemble(items)
code[H] = b(H, labels['S'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x) if isinstance(x, int) else x)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
cur = open(BP, 'rb').read(); RB = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RB[a] = cur[p:p + n]; p += n
i = next(md.disasm(RB[H + 0x100], H)); assert i.mnemonic == 'b' and int(i.op_str.lstrip('#'), 16) == labels['S']
print(hex(H), '->', hex(labels['S']), [(lambda j: j.mnemonic + ' ' + j.op_str)(next(md.disasm(RB[labels['S'] + 4 * k + 0x100], labels['S'] + 4 * k))) for k in range(4)])
