"""Owner 2026-12-07: "the levels are working but in map preview it is not updated - it is still showing old levels".
Found in code: the battle hint / map preview (0x16DA000 -> 0x15C7180, text pane 'T_Lv') shows one enemy level computed
from the battle row, not from units: fixed level (+0x112) + offset (+0x111) or the army base ([[0x220AB10]+0x44]) + offset,
clamped 1..99 (0x15C71D8-0x15C71F4 -> w21, printed '%d' by 0x159F690 at 0x15C722C). The same formula at 0x16840E0
(0x168426C-0x168427C -> w1, passed to 0x1683430; caller not identified). Neither adds the Hard bonus, which is applied to
the units only (pack_switch_dispos_code.py HC / HD).
Change: 0x15C71D8 / 0x168426C 'cmp w8, #1' -> PA / PB: when the difficulty byte [[0x220AB10]+0xD] != 0 (Hard; Lunatic)
and the boon's levels (fwsw.el_sub copy PV, w16) != 0: w8 += w16, clamp 1..255 (the mod's enemy level cap) into w21 /
w1 and continue after the game's clamp (A: also x0 = x19, x1 = 'T_Lv' as 0x15C71E0-0x15C71E8); else the replaced cmp and
back. x16 / x17 unused in both functions (0x15C7180-0x15C7A08, 0x16840E0-0x16842E4); x30 saved by both prologues; w9 dead
after both clamps. Base IPS, in place, records p1rec/bak_prevlv/written.json, first-run IPS backup base.ips.
Owner 2026-12-07 ("the level thing is still not fixed tho? still showing 20 levels less", world map troop plate
"动物群 LV 106"): the world map troop plate is gameui::control::GmapTroopInfo (vtable 0x203F440); 0x102E720 prints
'T_NumLv' from the troop's own level field, 0x102E8E4 'ldr w21, [x8, #0x50]' (x8 = troop, [x21 + 8]), then 0x159F690
at 0x102E91C. It never reads the units. PC: the replaced load, then on Hard with boon != 0: w21 += w16, at most 255; back
to 0x102E8E8. x0 / x1 (arguments of 0x1592200) kept: PV preserves every register but w16 / flags; x16 / x17 unused in
0x102E720-0x102EC40; x30 saved by the prologue (0x102E728). Gap window moved to 0xD00000 (0x1900000 full). Previous
version .before_plate.py. The stored-units approach (skirmish_level_code.py) is retired again: the plate doesn't use it."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_prevlv/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/p1rec')
from fwsw import el_sub
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import md, mem, b
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == txt, (hex(a), i.mnemonic, i.op_str)
for a, t in ((0x15c71d0, 'ldrsb w9, [x20, #0x111]'), (0x15c71d4, 'add w8, w8, w9'), (0x15c71d8, 'cmp w8, #1'), (0x15c71dc, 'mov w9, #0x63'),
             (0x15c71e0, 'adrp x1, #0x1af9000'), (0x15c71e4, 'add x1, x1, #0xb1'), (0x15c71e8, 'mov x0, x19'), (0x15c71ec, 'csinc w8, w8, wzr, gt'),
             (0x15c71f0, 'cmp w8, #0x63'), (0x15c71f4, 'csel w21, w8, w9, lt'), (0x15c71f8, 'bl #0x1592200'), (0x15c7188, 'stp x29, x30, [sp, #0x90]'),
             (0x168426c, 'cmp w8, #1'), (0x1684270, 'mov w9, #0x63'), (0x1684274, 'csinc w8, w8, wzr, gt'), (0x1684278, 'cmp w8, #0x63'),
             (0x168427c, 'csel w1, w8, w9, lt'), (0x1684280, 'ldp x8, x19, [x19]'), (0x16840e8, 'stp x29, x30, [sp, #0x10]'),
             (0x102e8d4, 'ldr x8, [x21, #8]'), (0x102e8e4, 'ldr w21, [x8, #0x50]'), (0x102e8e8, 'bl #0x1592200'), (0x102e728, 'stp x29, x30, [sp, #0x60]')):
    chk(a, t)
assert bytes(mem[0x1af90b1:0x1af90b6]) == b'T_Lv\0'
import re
for lo, hi in ((0x15c7180, 0x15c7a08), (0x16840e0, 0x16842e4), (0x102e720, 0x102ec40)):
    assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in md.disasm(bytes(mem[lo:hi]), lo)), hex(lo)
for a in (0x15c71d8, 0x168426c, 0x102e8e4): assert cover(a) is None, hex(a)
G = fwsw.make_gaps2(gapasm)(0xd00000, 0xe00000)
def site(t, back, dst, out, extra):
    return [('L', t), 'adrp x16,0x220a000', 'ldr x16,[x16,#0xb10]', 'cbz x16,{%so}' % t, 'ldrb w16,[x16,#0xd]', 'cbz w16,{%so}' % t,
            'bl {PV}', 'cbz w16,{%so}' % t, 'add w8,w8,w16', 'cmp w8,#1', 'csinc w8,w8,wzr,gt', 'mov w9,#0xff', 'cmp w8,#0xff',
            'csel %s,w8,w9,lt' % dst] + extra + ['b @%#x' % out, ('L', t + 'o'), 'cmp w8,#1', 'b @%#x' % back]
items = (site('PA', 0x15c71dc, 'w21', 0x15c71f8, ['adrp x1,0x1af9000', 'add x1,x1,#0xb1', 'mov x0,x19']) +
         site('PB', 0x1684270, 'w1', 0x1684280, []) +
         [('L', 'PC'), 'ldr w21,[x8,#0x50]', 'adrp x16,0x220a000', 'ldr x16,[x16,#0xb10]', 'cbz x16,{PCo}', 'ldrb w16,[x16,#0xd]',
          'cbz w16,{PCo}', 'bl {PV}', 'add w21,w21,w16', 'cmp w21,#0xff', 'b.ls {PCo}', 'mov w21,#0xff', ('L', 'PCo'), 'b @0x102e8e8'] +
         el_sub('PV'))
labels, code = G.assemble(items)
code[0x15c71d8] = b(0x15c71d8, labels['PA'], False)
code[0x168426c] = b(0x168426c, labels['PB'], False)
code[0x102e8e4] = b(0x102e8e4, labels['PC'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(v) for k, v in labels.items() if k in ('PA', 'PB', 'PC', 'PV')}, 'records', len(new))
