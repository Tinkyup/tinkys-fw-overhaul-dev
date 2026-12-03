"""Clear data keeps gear (owner 2026-12-02: 'Strip right after the save'; 'Part 3 save every Part 3 chapter').

Game code (see CHANGES.md, 2026-12-02):
- End of Part 2: Timeline_Com runs command type 68 = UnitSupplyPart23::End (0x1331080) before 2部クリア runs type 46 =
  clear-data store-all (0x8F1D40 / 0x8F1D50). Type 68 calls 0x6DC780 for every unit of the army list: the 6 item slots
  go to the convoy store (0x715640 -> 0x8A25C0) and the unit gets one Growth.bin 自動成長付与アイテム weapon. So the
  clear data held only that weapon. Type 46 is only used in 2部クリア; every path into 2部クリア runs type 68 first.
- Store-all is reached only from type 46 (0x89AB20, directly or through its UI proc 0x8F1F20).

Patch A (base IPS): the two 'bl 0x6DC780' in UnitSupplyPart23::End (0x1331360, 0x13313C8) -> nop, and store-all's
  'add x0, x21, #0x9a0' after its unit loop (0x8F1E54) -> bl stub STRIP: the same army walk as UnitSupplyPart23 (code
  0x1331334-0x13313CC transcribed), calling 0x6DC780 per unit, then the replaced instruction. So the clear data is
  written with the units' gear and the game's own strip follows straight after; Part 3 gets the gear in the convoy as
  before. (Known: 'Recruit as is' in the same run gives the unit its recorded gear while the convoy also has it.)
Patch B (base IPS): chapter-change routine 0x718380, 'bl 0x122F8E0' at 0x7186AC (only reached when the chapter
  changed) -> bl stub P3: when game state Part (+0x3C) == 3, the same army walk calls the game's per-unit store
  0x8F9640(roster slot 9, unit, 9) - slot 9 is the Part 3 slot ([game state +0xB0] + 0x100 + 9 * 0xD8); the store's
  slot-9 branch overwrites an existing record (0x6C5460 copy) and creates missing ones. Then 0x122F8E0 as before.
Records listed in bak_cdgear/written.json; the base IPS without them is rebuilt from the current file each run."""
import os, sys, json, struct, shutil, glob
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_cdgear/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *          # used() now = pack without this patch
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
NOPS = [0x1331360, 0x13313c8]; HS = 0x8f1e54; HP = 0x7186ac
for a in NOPS: chk(a, 'bl #0x6dc780')
chk(HS, 'add x0, x21, #0x9a0'); chk(HS + 4, 'bl #0x8ef8c0'); chk(0x8f1e50, 'bl #0x8f9640'); chk(0x8f1dc0, 'cbz x0, #0x8f1e54')
chk(HP, 'bl #0x122f8e0'); chk(0x718694, 'tbnz w24, #0, #0x7187b8'); chk(0x7186a4, 'ldr x0, [x8, #0x18]')
chk(0x1331340, 'bl #0x6ec490'); chk(0x1331348, 'ldr x8, [x0, #0x1b0]'); chk(0x133145c, 'ldr x8, [x8, x11]')
U = used()
for a in NOPS + [HS, HP]: assert a not in U, ('already patched', hex(a))
# no other code in the pack calls store-all (the strip must pair with the type-46 store only)
for f in glob.glob(R + '**/*.ips', recursive=True):
    d = open(f, 'rb').read(); q = 5
    while d[q:q + 4] != b'EEOF':
        a, n = struct.unpack_from('>IH', d, q); q += 6
        for k in range(0, n - 3, 4):
            x = struct.unpack_from('<I', d, q + k)[0]
            if (x & 0xFC000000) in (0x94000000, 0x14000000):
                off = x & 0x3FFFFFF; off = off - (1 << 26) if off & (1 << 25) else off
                t = a - 0x100 + k + off * 4
                assert t not in (0x8f1d40, 0x8f1d50), (f, hex(a - 0x100 + k))
        q += n
G = Gaps(0x1800000, 0x1900000)
def walk(tag, per):
    """army walk of UnitSupplyPart23::End (0x1331334-0x13313CC); per(unit in x0) uses x0-x18 only"""
    L = lambda s: '{%s%s}' % (tag, s)
    return ['sub sp,sp,#0x10', 'mov w8,#0x11', 'str w8,[sp]', 'mov x0,sp', 'bl @0x6ec490', 'add sp,sp,#0x10',
            'cbz x0,' + L('fin'), 'ldr x8,[x0,#0x1b0]', 'cbz x8,' + L('n41c'),
            (('L', tag + 'n350')), 'mov w21,#0x7c40', 'movk w21,#8,lsl #16',
            (('L', tag + 'n35c')), 'mov x19,x8'] + per + ['ldr x8,[x19,#0x1b0]', 'mov x0,x19', 'cbnz x8,' + L('n35c'),
            'ldr x8,[x19,#0x1b8]', 'cbz x8,' + L('n3c4'), 'ldrb w8,[x8,#0x10]', 'cmp w8,#8', 'b.hi ' + L('n3c4'),
            'adrp x9,0x220a000', 'ldr x9,[x9,#0x350]', 'sub w10,w8,#3', 'b ' + L('n3ac'),
            ('L', tag + 'n3a0'), 'add w10,w10,#1', 'cmp w10,#6', 'b.eq ' + L('n3c4'),
            ('L', tag + 'n3ac'), 'cbnz w10,' + L('n3a0'), 'ldr x8,[x9,#0x38]', 'ldr x8,[x8,x21]', 'cbz x8,' + L('n3a0'),
            'mov x0,x19', 'b ' + L('n35c'),
            ('L', tag + 'n3c4'), 'mov x0,x19'] + per + ['b ' + L('fin'),
            ('L', tag + 'n41c'), 'ldr x8,[x0,#0x1b8]', 'cbz x8,' + L('n3c8'), 'ldrb w8,[x8,#0x10]', 'cmp w8,#8', 'b.hi ' + L('n3c8'),
            'adrp x9,0x220a000', 'mov w11,#0x7c40', 'sub w10,w8,#3', 'ldr x9,[x9,#0x350]', 'movk w11,#8,lsl #16', 'b ' + L('n454'),
            ('L', tag + 'n448'), 'add w10,w10,#1', 'cmp w10,#6', 'b.eq ' + L('n3c8'),
            ('L', tag + 'n454'), 'cbnz w10,' + L('n448'), 'ldr x8,[x9,#0x38]', 'ldr x8,[x8,x11]', 'cbz x8,' + L('n448'),
            'b ' + L('n350'),
            ('L', tag + 'n3c8')] + per + [('L', tag + 'fin')]
items = [('L', 'STRIP'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]'] + \
    walk('s', ['bl {SU}']) + \
    ['ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'add x0,x21,#0x9a0', 'ret']
items += [('L', 'P3'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x0,[sp,#0x20]',
          'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{p3out}', 'ldr w9,[x8,#0x3c]', 'cmp w9,#3', 'b.ne {p3out}',
          'ldr x9,[x8,#0xb0]', 'cbz x9,{p3out}'] + \
    walk('p', ['bl {P3S}']) + \
    [('L', 'p3out'), 'ldp x21,x0,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'b @0x122f8e0']
# per-unit store into slot 9: 0x8F9640(roster, unit, 9) (tail call; the walk's bl returns to it)
items += [('L', 'P3S'), 'mov x1,x0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{p3sx}', 'ldr x8,[x8,#0xb0]',
          'cbz x8,{p3sx}', 'add x0,x8,#0x898', 'mov w2,#9', 'b @0x8f9640', ('L', 'p3sx'), 'ret']
# per-unit hand-in, lords excepted (owner 2026-12-02: lords join the Dagda battle with their own inventory): 0x6DC600(person)
# is the game's test for the 8 lords + Eshmel (list 0x1FD9B58) used by the Part 3 lord reset 0x6DC9C0; for them the gear
# stays on the unit and in its record, so the Part 3 copy can keep it without a second copy in the convoy.
items += [('L', 'SU'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'ldr x8,[x0,#0x188]', 'cbz x8,{sudo}',
          'mov x0,x8', 'bl @0x6dc600', 'tst w0,#0xff', 'b.ne {suout}', ('L', 'sudo'), 'ldr x0,[sp,#0x10]', 'bl @0x6dc780',
          ('L', 'suout'), 'ldp x29,x30,[sp],#0x20', 'ret']
# Part 3 timeline type 69 (0x8F3280) copies each lord's record into a unit and calls the lord reset 0x6DC9C0 (0x8F3A10),
# which deletes the 6 item slots and adds automatic-levelling weapons. Stub LR: keep the 6 slots (unit +0x33C, 6 x 8
# bytes) across that call, put them back, then the game's own post-item updates (as in 0x6DC780: 0x6D4900, 0x6DF620,
# 0x6DF7A0, 0x6C60F0) and its HP clamp (as at the end of 0x6DC9C0: 0x6DEC50 x2, +0x1EE / +0x1EC). The reset's level,
# growth and other work are unchanged; the other caller of 0x6DC9C0 (0x8FB9A0, GameConverge CommitStartBind) is untouched.
items += [('L', 'LR'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'mov x19,x0', 'add x9,x0,#0x33c',
          'ldr x8,[x9]', 'str x8,[sp,#0x20]', 'ldr x8,[x9,#8]', 'str x8,[sp,#0x28]', 'ldr x8,[x9,#0x10]', 'str x8,[sp,#0x30]',
          'ldr x8,[x9,#0x18]', 'str x8,[sp,#0x38]', 'ldr x8,[x9,#0x20]', 'str x8,[sp,#0x40]', 'ldr x8,[x9,#0x28]', 'str x8,[sp,#0x48]',
          'bl @0x6dc9c0',
          'add x9,x19,#0x33c', 'ldr x8,[sp,#0x20]', 'str x8,[x9]', 'ldr x8,[sp,#0x28]', 'str x8,[x9,#8]', 'ldr x8,[sp,#0x30]',
          'str x8,[x9,#0x10]', 'ldr x8,[sp,#0x38]', 'str x8,[x9,#0x18]', 'ldr x8,[sp,#0x40]', 'str x8,[x9,#0x20]',
          'ldr x8,[sp,#0x48]', 'str x8,[x9,#0x28]',
          'mov x0,x19', 'bl @0x6d4900', 'mov x0,x19', 'bl @0x6df620', 'mov x0,x19', 'bl @0x6df7a0', 'mov x0,x19', 'bl @0x6c60f0',
          'str xzr,[sp,#0x50]', 'add x1,sp,#0x50', 'mov w2,#1', 'mov x0,x19', 'bl @0x6dec50', 'mov w20,w0',
          'str xzr,[sp,#0x50]', 'add x1,sp,#0x50', 'mov w2,#1', 'mov x0,x19', 'bl @0x6dec50',
          'ldrsh w8,[x19,#0x1ee]', 'cbz w8,{lr1}', 'cmp w20,w8', 'b.eq {lr1}', 'strh wzr,[x19,#0x1ee]',
          ('L', 'lr1'), 'ldrsh w9,[x19,#0x1ec]', 'cmp w0,w20', 'csel w8,w0,w20,lt', 'cmp w20,#0', 'csel w8,wzr,w8,lt',
          'cmp w8,w9', 'b.eq {lr2}', 'strh w8,[x19,#0x1ec]',
          ('L', 'lr2'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'ret']
HL = 0x8f3a10; chk(HL, 'bl #0x6dc9c0'); chk(HL - 8, 'bl #0x6c5460'); assert HL not in U, 'already patched'
labels, code = G.assemble(items)
code[HL] = b(HL, labels['LR'], True)
code[HS] = b(HS, labels['STRIP'], True); code[HP] = b(HP, labels['P3'], True)
for a in NOPS: code[a] = 0xD503201F
new = {}
for a, x in code.items():
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), hex(a)
    new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(dict(code), labels['P3S'], 14)
print('STRIP', hex(labels['STRIP']), 'SU', hex(labels['SU']), 'P3', hex(labels['P3']), 'P3S', hex(labels['P3S']), 'LR', hex(labels['LR']), 'words', len(code))
