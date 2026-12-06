"""Owner 2026-12-06: "Make it write units and inventory mounts battalions to part 3 clear data (DROP and NEVER write the
squad number) after beating the game".
Traced (research 2026-12-06, re-checked below): the Part 3 timeline block エンディング ends with type 75; ProcMainSeq jumps to
its label 31, which calls 0x6677F0 and then shows MID_Clear_Message ("Clear data saved. You can continue from before the
battle with Balor."). 0x6677F0 returns at once unless snapshot 4 (taken at the final battle) is valid; otherwise it
restores that snapshot (0x8B3D20(4, 0), w0 set at 0x667854) and tail-calls 0x880A00, which writes the slot's Auto save
(0x87BF30(.., 1, 2); file type 2 = Auto). The snapshot (de)serializers set [[0x222EB08]+0x21] = 1, and GameUserData then
skips its clear-data member (+0xB0) (save 0x71C9D4, load 0x71DC7C): records written before the restore survive it and
go into Auto.
Patch (base IPS, records bak_cdgameclear/written.json): 0x667854 'mov w0,#4' -> bl GC: the army walk of
UnitSupplyPart23::End (walk() from cleardata_gear_code.py) calls the slot-9 store helper 0x186094C (cleardata_gear_code
P3S: 0x8F9640(clear data +0x898, unit, 9): overwrite or new record, full unit copy 0x6C5460 incl. the item block +0x33C,
the mount slot +0x758 and the battalion slot +0x798..), then 'mov w0,#4' and ret (x19-x21 kept; x20 is used after).
Squad: both record paths of 0x8F9640 already go through cd_nosquad_code.py's stub (bits cleared, +0x1F5 = 0xFF).
The Part-change store (cleardata_gear_code patch B, 0x7186AC) is kept; this store overwrites every unit still in the army.
Not verified: nothing between the final battle and label 31 changes units; in game. In place; run again after any script
that rebuilds the IPS (and after cleardata_gear_code.py, whose helper it calls)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_cdgameclear/'; os.makedirs(BK, exist_ok=True)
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
H = 0x667854
chk(0x667820, 'cbz w8, #0x6678b4'); chk(0x667850, 'bl #0x8f1c40'); chk(H, 'mov w0, #4'); chk(0x667858, 'mov w1, wzr')
chk(0x66785c, 'bl #0x8b3d20'); chk(0x667860, 'ldr x8, [x20, #0xb10]')
assert cover(H) is None, hex(H)
# the slot-9 helper (cleardata_gear_code P3S) must be in the IPS as expected
RB = {a: v for a, v in RECS.items()}
def w(addr):
    o = addr + 0x100
    for a, v in RB.items():
        if a <= o < a + len(v): return bytes(v[o - a:o - a + 4])
HP = 0x186094c
seq = [next(md.disasm(w(HP + 4 * k), HP + 4 * k)) for k in range(4)]
assert [(i.mnemonic, i.op_str) for i in seq[:3]] == [('mov', 'x1, x0'), ('adrp', 'x8, #0x220a000'), ('ldr', 'x8, [x8, #0xb10]')], seq
gsrc = open('/home/claude/p1rec/cleardata_gear_code.py').read(); ns = {}
exec(gsrc[gsrc.index('def walk'):gsrc.index('items = [')], {}, ns); walk = ns['walk']
G = Gaps(0x1500000, 0x1600000)
items = [('L', 'GC'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]',
         'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{gcout}', 'ldr x9,[x8,#0xb0]', 'cbz x9,{gcout}'] + \
        walk('g', ['bl @0x186094c']) + \
        [('L', 'gcout'), 'ldr x21,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'mov w0,#4', 'ret']
labels, code = G.assemble(items)
code[H] = b(H, labels['GC'], True)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x) if isinstance(x, int) else x)
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
cur = open(BP, 'rb').read(); RB = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RB[a] = cur[p:p + n]; p += n
i = next(md.disasm(w(H), H)); assert i.mnemonic == 'bl' and int(i.op_str.lstrip('#'), 16) == labels['GC']
calls = [a for a in code if a != H and next(md.disasm(w(a), a)).op_str == '#0x186094c']
print('GC at', hex(labels['GC']), 'words', len(code), 'helper calls', len(calls))
