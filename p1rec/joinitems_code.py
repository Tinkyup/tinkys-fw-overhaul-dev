"""Report 2026-12-14: added recruits join with an empty inventory (e.g. Maria without the Moonstone, Fortuna without the
Levin Sword), although Person.bin 初期アイテム lists their gear.

Traced in code (vanilla main.mem):
- The scout recruit ScoutJoinProc 0xF89510 -> find-or-create 0x1231D40 -> fresh unit 0x6D9E50 (unit from person).
  0x6D9E50 asks 0x12A0740 for the person's growth list (Person 成長リスト, [person+0x130]) at the join level and gets a
  vector of items (begin/end/cap at [x29-0x28/-0x20/-0x18]); it copies the vector to ctx+0x70/0x78/0x80 and sets
  ctx+0x6b = 1 (0x6DA018 'mov w8,#1' ... 0x6DA020 'strb w8,[sp,#0x6b]').
- The unit setup 0x6D3200 (x20 = ctx, x22 = person) then gives the items: ctx+0x6b == 1 -> only the vector
  (0x6D3670-0x6D36AC); otherwise Person 初期アイテム ([person+0x78] count, [person+0x80] list, 16-byte entries,
  0x6D36B4-0x6D36EC). Nothing else reads ctx+0x6b (checked 0x6E68A0, 0x6E6BA0, 0x6E6F40, 0x6D3200).
- The other builder 0x6D9C40 (story joins, Join(pid) 0x1231B80, the Part 3 join prompt 0xF895B0) leaves ctx+0x6b at 0
  and so uses 初期アイテム.
- So a scouted unit gets only what its growth list hands out at the join level (Lv 1 in this pack). The game's own
  scout recruits (Noctula, Io, Pepe...) have item columns there; the added units have no growth list (Fortuna, Maria,
  Eishet, Castor, Long, Churness, Chiara, Shenlo, Baozi, Ganshin, Gilchris, Dyan, Lechner, Orpheus, Sorel) or a list
  with only the class column (the gods, Centurio, Aswan, Anna, Klapka, Tahonia, Troy, Gladius...), so they got nothing.

Patch (base IPS, in place, records in bak_joinitems/written.json): 0x6DA018 -> b stub. Stub: cmp x10,x9 (vector
begin / end) ; cset w8,ne ; stp x10,x9,[sp,#0x70] ; strb w8,[sp,#0x6b] ; b 0x6DA024. A non-empty growth-list result
is used as before; an empty one leaves the flag at 0, so the unit gets its Person 初期アイテム (the game's other path).
x0 = sp is already set at 0x6DA010; x8 is written before its next read in both paths. The vector is still stored, so
the routine frees it as before (0x6DA088).
Order: in place; run again after any script that rebuilds the base IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_joinitems/'; os.makedirs(BK, exist_ok=True)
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
# producer 0x6D9E50
chk(0x6d9f5c, 'ldr x20, [x20, #0x130]'); chk(0x6da004, 'bl #0x12a0740')
chk(0x6da008, 'ldp x9, x8, [x29, #-0x20]'); chk(0x6da00c, 'ldur x10, [x29, #-0x28]'); chk(0x6da010, 'mov x0, sp')
chk(0x6da014, 'str x8, [sp, #0x80]'); chk(0x6da018, 'mov w8, #1'); chk(0x6da01c, 'stp x10, x9, [sp, #0x70]')
chk(0x6da020, 'strb w8, [sp, #0x6b]'); chk(0x6da024, 'bl #0x6e68a0'); chk(0x6da054, 'ldr w8, [x19, #0x1a0]')
chk(0x6da08c, 'ldr x1, [sp, #0x70]')
# consumer 0x6D3200
chk(0x6d3228, 'ldr x22, [x1]'); chk(0x6d3234, 'mov x20, x1')
chk(0x6d3670, 'ldrb w8, [x20, #0x6b]'); chk(0x6d3674, 'cmp w8, #1'); chk(0x6d3678, 'b.ne #0x6d36b4')
chk(0x6d367c, 'ldp x21, x25, [x20, #0x70]'); chk(0x6d36b4, 'ldrh w21, [x22, #0x78]'); chk(0x6d36c0, 'ldr x8, [x22, #0x80]')
HK = 0x6da018
for a in (0x6da018, 0x6da01c, 0x6da020): assert cover(a) is None, hex(a)
it = [('L', 'ST'), 'cmp x10,x9', 'cset w8,ne', 'stp x10,x9,[sp,#0x70]', 'strb w8,[sp,#0x6b]', 'b @0x6da024']
G = Gaps(0x1400000, 0x1c00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['ST'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(code, HK, 12)
print('stub', hex(labels['ST']), 'words', len(new), 'records', len(RECS))
