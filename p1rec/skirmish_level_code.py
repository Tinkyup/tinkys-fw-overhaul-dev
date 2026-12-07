"""Owner 2026-12-06: the Enemy Level Bonus slider did not change skirmish enemies ("It was a skirmish").
Checked in code: skirmish enemies are made by 0x1364AA0 -> 0x9A38E0, which builds each unit in a scratch unit on its stack
(sp: 0x6C4630 init, then 0x6D8AD0(unit, data, level) for type 1 or 0x6DE600 for type 2) and copies it into the list
(0x6C4F50 / 0x9A4020). None of 0x9A38E0, 0x6D8AD0, 0x6D2FF0, 0x6D8D30, 0x6D9C40 calls the Hard bonus (0x6D8460 /
0x6D9300 / 0x6D8F40), so skirmish units never got Hard's bonus, in the base game either.
Hook 0x9A39D8 (both build paths meet; the unit at sp is complete and not yet copied) 'ldp x23, x8, [x19, #0x10]' -> SK:
  x23 = sp (x23 is reloaded by the replaced instruction); Hard only ([[0x220AB10]+0xD] == 2, the byte the deploy loops
  copy into unit +0x270 and 0x6D84E4 tests); w16 = fwsw.el_sub (the boon: not set 5, else 0..20, OFF 0); if w16 != 0:
  level byte +0x1F2 += w16 (max 255) and 0x6D8F40(unit, w16) (the Hard bonus routine: growth x w16 / 100 per stat);
  then the replaced instruction, back to 0x9A39DC. The game's own Hard +5 is not added (skirmish units never had it).
x30 is saved by the prologue (0x9A38E4); caller-saved registers are dead at 0x9A39D8 (x1 is set at 0x9A39DC, x8 by the
replaced load). el_sub pushes below sp, the unit lies above it.
Base IPS, in place, records p1rec/bak_skirmlv/written.json (first-run IPS backup base.ips).
RETIRED 2026-12-06 (ENABLED = False: the script only removes its records): skirmish units are deployed by 0x73DF60
(0x13664C0 collects the group's stored units, group +0x238), which copies each onto the map (0x6C5460), sets +0x270 and
calls 0x6D8460, so they get the bonus at deployment (HA, or IA for SID_難易度_無効 units, pack_switch_dispos_code.py).
This creation hook would have added it a second time and stored it in the group's units (stacking on every restart).
RE-ENABLED 2026-12-07 (owner: the world map enemy preview still shows Lv 106 while the battle shows 126): the preview's
units are the group's stored units (0x1365C20 picks the leader from group +0x238), made here. So the boon now goes into the
stored units once, at creation, and the deployment call (0x73E700) no longer adds it (pack_switch_dispos_code.py ELVD).
Changes from the retired version: difficulty byte != 0 (Hard = 1, Lunatic = 2; the old '== 2' never matched Hard), and
current HP follows max HP: old max = 0x6DEC50(unit, &zero byte, 1) before, new max after 0x6D8F40, current HP (s16
+0x1EC) += the increase, at most the new max. Own 0x20-byte frame below sp (the unit lies at the old sp, x23); w16 and the
old max kept there across the calls. Groups made before this version keep their units without the boon (and the deploy
call no longer adds it), until new encounters appear. Previous version .before_store.py.
RETIRED AGAIN 2026-12-07 (owner: still 20 levels less): the world map troop plate reads the troop's own level field
(group +0x50, GmapTroopInfo 0x102E8E4), not its units, so storing the bonus in the units didn't change it and made
older troops fight without it. The plate now adds it at display (preview_level_code.py PC) and deployment adds it to
every troop again (pack_switch_dispos_code.py back to ELV; the ELVD version is kept as .elvd_unused.py)."""
ENABLED = False
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_skirmlv/'; os.makedirs(BK, exist_ok=True)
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
if not ENABLED:
    json.dump([], open(WR, 'w')); print('removed; records 0'); raise SystemExit
sys.path.insert(0, '/home/claude/p1rec')
from fwsw import el_sub
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == txt, (hex(a), i.mnemonic, i.op_str)
chk(0x9a38e4, 'stp x29, x30, [sp, #-0x60]!'); chk(0x9a3990, 'mov x0, sp'); chk(0x9a3994, 'bl #0x6c4630')
chk(0x9a39b0, 'mov x0, sp'); chk(0x9a39bc, 'bl #0x6d8ad0'); chk(0x9a39c0, 'b #0x9a39d8'); chk(0x9a39d4, 'bl #0x6de600')
chk(0x9a39d8, 'ldp x23, x8, [x19, #0x10]'); chk(0x9a39dc, 'mov x1, sp'); chk(0x9a39e0, 'cmp x23, x8')
chk(0x6d8f40, 'cbz w1, #0x6d92ec'); chk(0x6d84dc, 'ldrb w8, [x19, #0x270]'); chk(0x6d84e4, 'cmp w8, #2')
chk(0x6d84c8, 'add x1, x29, #0x1c'); chk(0x6d84cc, 'mov w2, #1'); chk(0x6d84d8, 'bl #0x6dec50'); chk(0x6d8a68, 'ldrsh w9, [x19, #0x1ec]')
chk(0x73e6f4, 'ldrb w8, [x8, #0xd]'); chk(0x73e6f8, 'strb w8, [x23, #0x270]')
assert cover(0x9a39d8) is None
sys.path.insert(0, '/home/claude/p1rec'); import gapasm, fwsw
G = fwsw.make_gaps2(gapasm)(0x900000, 0xa00000)    # 2026-12-07: the 0x1900000 window is full
items = [('L', 'SK'), 'mov x23,sp',
         'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{SKo}', 'ldrb w8,[x8,#0xd]', 'cbz w8,{SKo}',
         'bl {SKV}', 'cbz w16,{SKo}',
         'sub sp,sp,#0x20', 'str w16,[sp,#8]',
         'add x1,sp,#0x10', 'mov w2,#1', 'strb wzr,[sp,#0x10]', 'mov x0,x23', 'bl @0x6dec50', 'str w0,[sp,#0xc]',
         'ldr w16,[sp,#8]', 'ldrb w9,[x23,#0x1f2]', 'add w9,w9,w16', 'cmp w9,#0xff', 'b.ls {SKk}', 'mov w9,#0xff',
         ('L', 'SKk'), 'strb w9,[x23,#0x1f2]', 'mov x0,x23', 'mov w1,w16', 'bl @0x6d8f40',
         'add x1,sp,#0x10', 'mov w2,#1', 'strb wzr,[sp,#0x10]', 'mov x0,x23', 'bl @0x6dec50',
         'ldr w9,[sp,#0xc]', 'subs w9,w0,w9', 'b.le {SKh}', 'ldrsh w10,[x23,#0x1ec]', 'add w10,w10,w9', 'cmp w10,w0',
         'csel w10,w10,w0,le', 'strh w10,[x23,#0x1ec]',
         ('L', 'SKh'), 'add sp,sp,#0x20',
         ('L', 'SKo'), 'ldp x23,x8,[x19,#0x10]', 'b @0x9a39dc'] + el_sub('SKV')
labels, code = G.assemble(items)
code[0x9a39d8] = b(0x9a39d8, labels['SK'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(v) for k, v in labels.items() if k in ('SK', 'SKV')}, 'records', len(new))
