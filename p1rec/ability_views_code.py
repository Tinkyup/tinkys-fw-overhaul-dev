"""Owner 2026-12-02: the Abilities (equip) menu and the battle unit window should list the hidden-ability display rows
like the Stats page does. Both build their personal section through the game's 'skills of one kind' walk 0x6D9940(unit,
kind, callback) (callers: Abilities menu 0x15ECBBC with the section kind from table 0x22995B0, personal = 10; battle
unit window 0x1702D5C with its section kinds; the Stats page uses its own scan and asks 0x6D9940 only for kinds 1 and 11).
Patch (base IPS, records in bak_abilview/written.json):
  0x6D9A40 'tst w8,#0xffff' -> stub A: the walk normally stops when the unit has no skill of that kind (unit +0x720 kind
      bits); for kind 10 it goes on (a unit may have display rows and no personal).
  0x6D9AA8 'ldrb w11,[x11,#0x68]' -> stub B: a skill is taken when its kind bit is in the mask (as before) or, for kind 10
      only (mask 0x400), when it is a display row (Skill +0x27A == 0xED, hidden_display.py). Same list (+0x6F0), same
      order, so a unit's personal comes first and its display rows after it.
Other kinds unchanged. Display rows are inert skills (種類 0, no timing, no effect)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_abilview/'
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
A, B = 0x6d9a40, 0x6d9aa8
chk(0x6d9a24, 'lsl w11, w8, w1'); chk(0x6d9a38, 'ldrh w8, [x19, #0x720]'); chk(0x6d9a3c, 'and w8, w8, w11')
chk(A, 'tst w8, #0xffff'); chk(A + 4, 'b.eq #0x6d9afc'); chk(0x6d9a48, 'ldr x9, [x19, #0x6f8]')
chk(0x6d9a64, 'and w23, w11, #0xffff'); chk(B, 'ldrb w11, [x11, #0x68]'); chk(B + 4, 'lsr w11, w23, w11')
chk(B + 8, 'tbz w11, #0, #0x6d9a80'); chk(0x6d9ab4, 'ldr x0, [sp, #0x20]'); chk(0x6d9a80, 'sub x11, x9, x8')
for h in (A, B): assert cover(h) is None, hex(h)
G = Gaps(0x600000, 0x1a00000)
items = [('L', 'SA'), 'tst w8,#0xffff', 'b.ne {Ago}', 'cmp w11,#0x400', 'b.eq {Ago}', 'b @0x6d9afc',
         ('L', 'Ago'), 'b @0x6d9a48',
         ('L', 'SB'), 'ldrb w13,[x11,#0x68]', 'lsr w13,w23,w13', 'and w13,w13,#1', 'cbnz w13,{Bok}',
         'cmp w23,#0x400', 'b.ne {Bno}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xed', 'b.eq {Bok}',
         ('L', 'Bno'), 'b @0x6d9a80',
         ('L', 'Bok'), 'b @0x6d9ab4']
labels, code = G.assemble(items)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(x if isinstance(x, bytes) else struct.pack('<I', x))
new[A + 0x100] = bytearray(struct.pack('<I', b(A, labels['SA'], False)))
new[B + 0x100] = bytearray(struct.pack('<I', b(B, labels['SB'], False)))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('SA', hex(labels['SA']), 'SB', hex(labels['SB']), 'words', len(new))
