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
NOPS = [0x1331360, 0x13313c8, 0x1331f80, 0x1331fe8]; HS = 0x8f1e54; HP = 0x7186ac
for a in NOPS: chk(a, 'bl #0x6dc780')
# UnitSupplyPart23::End has a second mode (a proc is passed: 0x9CCC80 / 0x9CC7A0) that runs the same three parts as
# deferred lambdas: battalion release 0x1331B20, story-weapon step 0x1331DD0, unit strip 0x1331F40 (bl 0x6DC780 at
# 0x1331F80 / 0x1331FE8). Both modes are patched. Battalion release (owner 2026-12-02: 'mounts and battalions should be
# written into clear data'): it erases every battalion-list entry whose flag byte (+2) has bit 0, which is how
# UnitSupplyPart2::Start (0x1331820) marks the battalions the game hands out at the start of Part 2 (entry 0x10000);
# player-owned battalions do not have it. Both release loops are skipped here (0x1331154 -> b 0x13312E0, 0x1331B3C ->
# b 0x1331CCC, after the two calls 0x719EC0 / 0x719FA0 that precede them) and REL runs the same release right after the
# clear-data store, before the unit strip. Mounts: nothing in this step touches the mount slot or mount list.
BR = {0x1331154: 0x13312e0, 0x1331b3c: 0x1331ccc}
chk(0x1331154, 'adrp x23, #0x216a000'); chk(0x1331150, 'bl #0x719fa0'); chk(0x13312e0, 'cbz w21, #0x1331334')
chk(0x1331b3c, 'adrp x21, #0x216a000'); chk(0x1331b38, 'bl #0x719fa0'); chk(0x1331ccc, 'ldp x20, x19, [sp, #0x20]')
chk(0x13311b0, 'bl #0x943be0'); chk(0x1331ba8, 'bl #0x943be0'); chk(0x133119c, 'bl #0x6ec380')
chk(HS, 'add x0, x21, #0x9a0'); chk(HS + 4, 'bl #0x8ef8c0'); chk(0x8f1e50, 'bl #0x8f9640'); chk(0x8f1dc0, 'cbz x0, #0x8f1e54')
chk(HP, 'bl #0x122f8e0'); chk(0x718694, 'tbnz w24, #0, #0x7187b8'); chk(0x7186a4, 'ldr x0, [x8, #0x18]')
chk(0x1331340, 'bl #0x6ec490'); chk(0x1331348, 'ldr x8, [x0, #0x1b0]'); chk(0x133145c, 'ldr x8, [x8, x11]')
U = used()
for a in NOPS + [HS, HP] + list(BR): assert a not in U, ('already patched', hex(a))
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
items = [('L', 'STRIP'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'bl {REL}'] + \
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
# owner 2026-12-02 ('skip the take-back for units recorded in the clear data, otherwise the gear duplicates'): also no
# hand-in when the store just wrote a record for the unit: roster lookup 0x8FD4E0(roster, person), roster = store-all's
# x20 (mgr + slot * 0xD8 + 0x100, unchanged through STRIP). Units the store skips (Person フラグ bit 0x08, 0x8534F0) hand in.
items += [('L', 'SU'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'ldr x8,[x0,#0x188]', 'cbz x8,{sudo}',
          'mov x0,x8', 'bl @0x6dc600', 'tst w0,#0xff', 'b.ne {suout}',
          'ldr x8,[sp,#0x10]', 'ldr x1,[x8,#0x188]', 'mov x0,x20', 'bl @0x8fd4e0', 'cbnz x0,{suout}',
          ('L', 'sudo'), 'ldr x0,[sp,#0x10]', 'bl @0x6dc780',
          ('L', 'suout'), 'ldp x29,x30,[sp],#0x20', 'ret']
# Part 3 timeline type 69 (0x8F3280) copies each lord's record into a unit and calls the lord reset 0x6DC9C0 from
# 0x8F3A10 (return address 0x8F3A14). Inside it: 0x6DCA6C-0x6DCAB4 deletes the 6 item slots, then 0x12E7580 builds the
# grant list: (a) the generic automatic-levelling weapon for the best rank (0x12E6D40, at 0x12E75AC), (b) the lord row
# of Growth.bin 自動成長主人公付与アイテム (from 0x12E77E0): 条件付き付与 items are looked up in a store (the lord's route
# stock or the convoy, upgraded forms included) and, if found, that stored item is taken out and given (0x12EA480);
# 無条件付与 (Concoction) is a fresh item. Adding to a full inventory fails (0x715100 returns 0) while a taken item is
# still removed from its store. For the call from 0x8F3A14 only (the saved return address in 0x6DC9C0's frame record,
# low 32 bits compared, so PAC bits and ASLR do not matter):
#  K1 (0x6DCA6C): skip the delete block -> the record's inventory stays;
#  K2 (0x12E75AC): no generic weapon;
#  K3 (0x12E77E0): the lord-row step runs only with at least 2 free item slots (Talimun's row has 2 conditional items),
#      otherwise it is skipped, so a lord weapon is never taken out of a store without room for it.
# Level / growth reset and everything else in 0x6DC9C0 unchanged; the other caller (0x8FB9A0) behaves as before.
RET = ['adrp x10,0x8f3000', 'add x10,x10,#0xa14', 'cmp w9,w10']
items += [('L', 'K1'), 'ldr x9,[x29,#8]'] + RET + ['b.ne {k1n}', 'add x8,sp,#0xa0', 'b @0x6dcab8',
          ('L', 'k1n'), 'ldrh w8,[x19,#0x33c]', 'b @0x6dca70']
# owner 2026-12-02: also in the clear-data join auto-growth 0x6DD200 ('Level up and recruit', the lords' later join
# prompts, the compare preview): its calls of 0x12E7580 return to 0x6DD9CC / 0x6DDC0C (0x12E7580's own frame record).
OWN = lambda t: ['ldr x9,[x29,#8]', 'adrp x10,0x6dd000', 'add x10,x10,#0x9cc', 'cmp w9,w10', 'b.eq {%s}' % t,
                 'add x10,x10,#0x240', 'cmp w9,w10', 'b.eq {%s}' % t]
items += [('L', 'K2')] + OWN('k2s') + ['ldr x9,[x29]', 'ldr x9,[x9,#8]'] + RET + ['b.eq {k2s}', 'b @0x12e6d40', ('L', 'k2s'), 'mov x0,#0', 'ret']
items += [('L', 'K3')] + OWN('k3c') + ['ldr x9,[x29]', 'ldr x9,[x9,#8]'] + RET + ['b.ne {k3n}', ('L', 'k3c'), 'ldr x9,[x25,#8]', 'add x9,x9,#0x33c', 'mov w10,#0'] + \
         sum([['ldrh w11,[x9,#%d]' % (8 * k), 'cmp w11,#0', 'cinc w10,w10,eq'] for k in range(6)], []) + \
         ['cmp w10,#2', 'b.ge {k3n}', 'b @0x12e851c', ('L', 'k3n'), 'adrp x8,0x216a000', 'b @0x12e77e4']
H1, H2, H3 = 0x6dca6c, 0x12e75ac, 0x12e77e0
chk(H1, 'ldrh w8, [x19, #0x33c]'); chk(0x6dcaac, 'add x8, sp, #0xa0'); chk(0x6dcab8, 'add x21, x8, #0x68'); chk(0x6dca70, 'cbz w8, #0x6dca78')
chk(H2, 'bl #0x12e6d40'); chk(H2 + 8, 'cbz x0, #0x12e77e0'); chk(0x12e75a0, 'add x29, sp, #0x60'); chk(0x6dc9e0, 'add x29, sp, #0x150')
chk(H3, 'adrp x8, #0x216a000'); chk(H3 + 4, 'ldr x8, [x8, #0xbd0]'); chk(0x12e851c, 'ldp x20, x19, [sp, #0xb0]'); chk(0x8f3a10, 'bl #0x6dc9c0')
for a in (H1, H2, H3): assert a not in U, ('already patched', hex(a))
# 0x6DD200 (callers 0x8F47AC, 0x8F48DC, 0x8F4A10, 0x8FCD5C: all copy a clear-data record into the unit first) deletes
# the 6 item slots when arg 1 = 1 ('Level up and recruit', 0x6DD270-0x6DD2B4) and for lords (0x6DD394-0x6DD3D8):
# both blocks are jumped over, so the record's items stay.
DB = {0x6dd270: 0x6dd2b8, 0x6dd394: 0x6dd3dc}
chk(0x6dd26c, 'tbz w21, #0, #0x6dd384'); chk(0x6dd270, 'ldrh w8, [x23]'); chk(0x6dd2b4, 'str xzr, [x23, #0x28]'); chk(0x6dd2b8, 'ldr w8, [x19, #0x1a0]')
chk(0x6dd394, 'ldrh w8, [x23]'); chk(0x6dd3d8, 'str xzr, [x23, #0x28]'); chk(0x6dd3dc, 'ldr w8, [x19, #0x1a0]')
chk(0x6dd9c8, 'bl #0x12e7580'); chk(0x6ddc08, 'bl #0x12e7580')
for a in DB: assert a not in U, ('already patched', hex(a))
# REL: the release loop of UnitSupplyPart23::End (0x1331154-0x13312DC) - battalion list [[0x216AFC0]+8], 300 entries of
# 8 bytes at +0x30; entry with kind (byte 0) and flag bit 0 (byte 2): owner = 0x6EC380(entry + 1) when byte 1 != 0,
# 0x943BE0(list, owner), entry cleared, used count (+0x48) recounted (entries with byte 0 != 0), as the game does.
items += [('L', 'REL'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]',
          'adrp x21,0x216a000', 'ldr x21,[x21,#0xfc0]', 'mov x20,#0',
          ('L', 'rl'), 'ldr x8,[x21]', 'ldr x19,[x8,#8]', 'ldr x9,[x19,#0x30]', 'add x9,x9,x20,lsl #3', 'ldrb w10,[x9]',
          'cbz w10,{rn}', 'ldrb w10,[x9,#2]', 'and w10,w10,#1', 'cbz w10,{rn}', 'str x9,[sp,#0x28]', 'mov x1,#0', 'ldrb w10,[x9,#1]',
          'cbz w10,{rr}', 'add x0,x9,#1', 'bl @0x6ec380', 'mov x1,x0',
          ('L', 'rr'), 'mov x0,x19', 'bl @0x943be0', 'ldr x9,[sp,#0x28]', 'str xzr,[x9]',
          'ldr x9,[x19,#0x30]', 'mov w10,#0', 'mov x11,#0',
          ('L', 'rc'), 'add x13,x9,x11,lsl #3', 'ldrb w12,[x13]', 'cmp w12,#0', 'cinc w10,w10,ne', 'add x11,x11,#1', 'cmp x11,#0x12c',
          'b.ne {rc}', 'str w10,[x19,#0x48]',
          ('L', 'rn'), 'add x20,x20,#1', 'cmp x20,#0x12c', 'b.ne {rl}',
          'ldr x21,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
labels, code = G.assemble(items)
for a, t in list(BR.items()) + list(DB.items()): code[a] = b(a, t, False)
code[H1] = b(H1, labels['K1'], False); code[H2] = b(H2, labels['K2'], True); code[H3] = b(H3, labels['K3'], False)
code[HS] = b(HS, labels['STRIP'], True); code[HP] = b(HP, labels['P3'], True)
for a in NOPS: code[a] = 0xD503201F
new = {}
for a, x in code.items():
    o = a + 0x100; assert not any(r <= o < r + len(v) for r, v in RECS.items()), hex(a)
    new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(dict(code), labels['P3S'], 14)
print('STRIP', hex(labels['STRIP']), 'SU', hex(labels['SU']), 'P3', hex(labels['P3']), 'P3S', hex(labels['P3S']), 'K1', hex(labels['K1']), 'K2', hex(labels['K2']), 'K3', hex(labels['K3']), 'words', len(code))
