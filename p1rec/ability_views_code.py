"""Owner 2026-12-02: the Abilities (equip) menu and the battle unit window should list the hidden-ability display rows
like the Stats page does. Both build their personal section through the game's 'skills of one kind' walk 0x6D9940(unit,
kind, callback) (callers: Abilities menu 0x15ECBBC with the section kind from table 0x22995B0, personal = 10; battle
unit window 0x1702D5C with its section kinds; unit-detail ability panel 0x15B1D80 (call 0x15B2188, kinds 10 / 11 / 1);
the Stats page uses its own scan and asks 0x6D9940 only for kinds 1 and 11; class change 0x16E82B0 asks for kind 1).
Owner 2026-12-03 (approved): the unit's REAL personal skill is listed before the display rows on every screen. The
list +0x6F0 has the Person 強制スキル (forced, where the display rows are) before learned skills, so a single pass in
list order put a forced display row above a learned personal.
Patch (base IPS, records in bak_abilview/written.json):
  0x6D9A40 'tst w8,#0xffff' -> stub A: the walk normally stops when the unit has no skill of that kind (unit +0x720 kind
      bits); for kind 10 it goes on (a unit may have display rows and no personal).
  0x6D9AA8 'ldrb w11,[x11,#0x68]' -> stub B: pass 1 (mask w23 as the game set it) takes a skill when its kind bit is in
      the mask, as the game does; pass 2 (w23 = 0x10000, only reached for kind 10) takes a skill when it is a display
      row (Skill +0x27A == 0xED, hidden_display.py) and not a personal-type skill (+0x68 != 10).
  0x6D9A90 'cmp x21,w11,sxtw' -> stub C: loop end test; when pass 1 of a kind-10 walk (w23 == 0x400) ends, restart the
      loop at index 0 with w23 = 0x10000 (pass 2). w23 is only 1 << kind & 0xFFFF in the game, so 0x10000 never occurs.
Result for kind 10: personal-type skills in list order, then display rows in list order. Other kinds: one pass, as the
game. Display rows are inert skills (種類 0, no timing, no effect).
2026-12-07 (Dante showed Stage Directions, the prestige and Stage Directions again): pass 1 of the kind-10 walk skips a
skill when the unit's list also has a higher tier of it: personal type (+0x68 == 10), same tier group ([skill+0x18]+0x468,
0x6FF7C0), higher 習得優先 (+0x6C). Display only. Previous version .before_tierhide.py."""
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
import gapasm
from gapasm import *
# llvm-mc (gapasm.asm) is not installed on every PC: these words are hand-encoded and each is checked against capstone
ENC = {'tst w8,#0xffff': (0x72003d1f, 'tst w8, #0xffff'), 'cmp w11,#0x400': (0x7110017f, 'cmp w11, #0x400'),
       'cmp w23,#16,lsl #12': (0x714042ff, 'cmp w23, #0x10, lsl #12'), 'ldrb w13,[x11,#0x68]': (0x3941a16d, 'ldrb w13, [x11, #0x68]'),
       'lsr w13,w23,w13': (0x1acd26ed, 'lsr w13, w23, w13'), 'and w13,w13,#1': (0x120001ad, 'and w13, w13, #1'),
       'cmp w13,#0xa': (0x710029bf, 'cmp w13, #0xa'), 'ldrb w13,[x11,#0x27a]': (0x3949e96d, 'ldrb w13, [x11, #0x27a]'),
       'cmp w13,#0xed': (0x7103b5bf, 'cmp w13, #0xed'), 'cmp x21,w11,sxtw': (0xeb2bc2bf, 'cmp x21, w11, sxtw'),
       'cmp w23,#0x400': (0x711002ff, 'cmp w23, #0x400'), 'cmp w11,#1': (0x7100057f, 'cmp w11, #1'),
       'mov w23,#0x10000': (0x52a00037, 'mov w23, #0x10000'), 'mov x20,xzr': (0xaa1f03f4, 'mov x20, xzr'),
       'mov x21,xzr': (0xaa1f03f5, 'mov x21, xzr')}
for t, (w, txt) in ENC.items():
    i = next(md.disasm(struct.pack('<I', w), 0)); assert (i.mnemonic + ' ' + i.op_str) == txt, (t, i.mnemonic, i.op_str)
_asm = gapasm.asm
gapasm.asm = lambda t: ENC[t][0] if t in ENC else _asm(t)
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
A, B, C = 0x6d9a40, 0x6d9aa8, 0x6d9a90
chk(0x6d9a24, 'lsl w11, w8, w1'); chk(0x6d9a38, 'ldrh w8, [x19, #0x720]'); chk(0x6d9a3c, 'and w8, w8, w11')
chk(A, 'tst w8, #0xffff'); chk(A + 4, 'b.eq #0x6d9afc'); chk(0x6d9a48, 'ldr x9, [x19, #0x6f8]')
chk(0x6d9a64, 'and w23, w11, #0xffff'); chk(B, 'ldrb w11, [x11, #0x68]'); chk(B + 4, 'lsr w11, w23, w11')
chk(B + 8, 'tbz w11, #0, #0x6d9a80'); chk(0x6d9ab4, 'ldr x0, [sp, #0x20]'); chk(0x6d9a80, 'sub x11, x9, x8')
chk(0x6d9a84, 'add x21, x21, #1'); chk(0x6d9a88, 'add x20, x20, #4'); chk(0x6d9a8c, 'lsr x11, x11, #2')
chk(C, 'cmp x21, w11, sxtw'); chk(C + 4, 'b.ge #0x6d9adc'); chk(0x6d9a98, 'ldr w11, [x8, x20]')
assert struct.unpack_from('<I', mem, C)[0] == ENC['cmp x21,w11,sxtw'][0] and struct.unpack_from('<I', mem, A)[0] == ENC['tst w8,#0xffff'][0]
# x13 / w13 is not used anywhere in the walk (0x6D9940-0x6D9B24), so the stubs may use it
import re
assert not any(re.search(r'\b[xw]1[34567]\b', i.op_str) for i in md.disasm(bytes(mem[0x6d9940:0x6d9b28]), 0x6d9940))
for h in (A, B, C): assert cover(h) is None, hex(h)
sys.path.insert(0, '/home/claude/p1rec')
import fwsw
G = fwsw.make_gaps2(gapasm)(0xd00000, 0xe00000)
items = [('L', 'SA'), 'tst w8,#0xffff', 'b.ne {Ago}', 'cmp w11,#0x400', 'b.eq {Ago}', 'b @0x6d9afc',
         ('L', 'Ago'), 'b @0x6d9a48',
         ('L', 'SB'), 'cmp w23,#16,lsl #12', 'b.eq {B2}',
         'ldrb w13,[x11,#0x68]', 'lsr w13,w23,w13', 'and w13,w13,#1', 'cbnz w13,{Bt}', 'b @0x6d9a80',
         ('L', 'Bt'), 'cmp w23,#0x400', 'b.ne {Bok}', 'ldrb w13,[x11,#0x6c]', 'cbz w13,{Bok}', 'ldr x14,[x11,#0x18]',
         'ldr w14,[x14,#0x468]', 'mov x15,x8',
         ('L', 'Blp'), 'cmp x15,x9', 'b.hs {Bok}', 'ldr w16,[x15],#4', 'and x16,x16,#0xfff', 'ldr x16,[x12,x16,lsl #3]',
         'ldrb w17,[x16,#0x6c]', 'cmp w17,w13', 'b.ls {Blp}', 'ldrb w17,[x16,#0x68]', 'cmp w17,#0xa', 'b.ne {Blp}',
         'ldr x16,[x16,#0x18]', 'ldr w16,[x16,#0x468]', 'cmp w16,w14', 'b.ne {Blp}', 'b @0x6d9a80',
         ('L', 'B2'), 'ldrb w13,[x11,#0x68]', 'cmp w13,#0xa', 'b.eq {Bno}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xed', 'b.eq {Bok}',
         ('L', 'Bno'), 'b @0x6d9a80',
         ('L', 'Bok'), 'b @0x6d9ab4',
         ('L', 'SC'), 'cmp x21,w11,sxtw', 'b.ge {Cend}', 'b @0x6d9a98',
         ('L', 'Cend'), 'cmp w23,#0x400', 'b.ne {Cx}', 'cmp w11,#1', 'b.lt {Cx}',
         'mov w23,#0x10000', 'mov x20,xzr', 'mov x21,xzr', 'b @0x6d9a98',
         ('L', 'Cx'), 'b @0x6d9adc']
labels, code = G.assemble(items)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(x if isinstance(x, bytes) else struct.pack('<I', x))
new[A + 0x100] = bytearray(struct.pack('<I', b(A, labels['SA'], False)))
new[B + 0x100] = bytearray(struct.pack('<I', b(B, labels['SB'], False)))
new[C + 0x100] = bytearray(struct.pack('<I', b(C, labels['SC'], False)))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('SA', hex(labels['SA']), 'SB', hex(labels['SB']), 'SC', hex(labels['SC']), 'words', len(new))
for a in sorted(code):
    i = next(md.disasm(struct.pack('<I', code[a]), a)); print('  %08x %s %s' % (a, i.mnemonic, i.op_str))
