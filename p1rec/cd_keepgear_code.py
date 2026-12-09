"""Owner 2026-12-09 (Part 2 skip and clear: records had no weapons; chose 'B, strip after the save').
Traced 2026-12-09: UnitSupplyPart23::End (timeline type 68, 0x1331080; second mode 0x1331B20) calls 0x719EC0 before the
clear-data store (type 46, in 2部クリア). 0x719EC0 first calls 0x8A4AE0, which walks the army list (0x6EC490 kind 0x11) and
hands each unit's 6 item slots to the convoy (0x715640(unit + 0x33C), 0x8A4B50), then copies the convoy into the stock
Part 3 uses. So every record was stored without items on every path (skip or played); cleardata_gear_code.py only
removed the later strip 0x6DC780. 0x8A4AE0 is also reached from 0x719A4C (no direct callers found).
Patch (base IPS, in place, records bak_keepgear/written.json): 'bl 0x715640' at 0x8A4B50 -> bl KG. Only when
0x8A4AE0 was called from 0x719EC0 (its saved return address, low 32 bits, = 0x719EE0), the unit keeps its items if it is
one the clear-data walk keeps them for: a lord (0x6DC600, as cleardata_gear_code SU), or a unit the store records
(0x8F9640 skips a unit with skill [[0x216B370]+0x1AC] & 0xFFF (0x8534F0 on +0x6D0) or Person +0x31 bit 3). Everyone
else hands in as before, before the convoy copy. The store then records the kept items; the post-store strip (SU) keeps
them too (lord, or a record now exists), so nothing is handed in after the copy.
Not verified in game. Run after cleardata_gear_code.py and any script that rebuilds the IPS."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_keepgear/'; os.makedirs(BK, exist_ok=True)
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
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
H = 0x8a4b50
chk(H, 'bl #0x715640'); chk(H - 8, 'add x0, x19, #0x33c'); chk(0x8a4ae8, 'stp x29, x30, [sp, #0x10]'); chk(0x8a4af4, 'add x29, sp, #0x10')
chk(0x719edc, 'bl #0x8a4ae0'); chk(0x719a5c, 'bl #0x8a4ae0'); chk(0x133114c, 'bl #0x719ec0'); chk(0x1331b34, 'bl #0x719ec0')
chk(0x8f9670, 'ldr x8, [x8, #0x370]'); chk(0x8f9674, 'ldr w8, [x8, #0x1ac]'); chk(0x8f9680, 'bl #0x8534f0')
chk(0x8f968c, 'ldrb w9, [x8, #0x31]'); chk(0x8f9690, 'tbnz w9, #3, #0x8f9874')
assert cover(H) is None, hex(H)
G = Gaps(0x1500000, 0x1600000)
items = [('L', 'KG'), 'ldr x9,[x29,#8]', 'adrp x10,0x719000', 'add x10,x10,#0xee0', 'cmp w9,w10', 'b.ne {kgv}',
         'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]',
         'ldr x0,[x19,#0x188]', 'cbz x0,{kgh}', 'bl @0x6dc600', 'tst w0,#0xff', 'b.ne {kgk}',
         'ldr x8,[x19,#0x188]', 'ldrb w9,[x8,#0x31]', 'tst w9,#8', 'b.ne {kgh}',
         'adrp x8,0x216b000', 'ldr x8,[x8,#0x370]', 'ldr w8,[x8,#0x1ac]', 'and w8,w8,#0xfff', 'str w8,[sp,#0x18]',
         'add x0,x19,#0x6d0', 'add x1,sp,#0x18', 'bl @0x8534f0', 'tst w0,#1', 'b.ne {kgh}',
         ('L', 'kgk'), 'ldp x29,x30,[sp],#0x20', 'ret',
         ('L', 'kgh'), 'ldr x0,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20',
         ('L', 'kgv'), 'b @0x715640']
labels, code = G.assemble(items)
code[H] = b(H, labels['KG'], True)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(dict(code), labels['KG'], 40)
print('KG at', hex(labels['KG']), 'words', len(code))
