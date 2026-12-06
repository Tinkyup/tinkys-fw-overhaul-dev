"""Owner 2026-12-06: Enemy Level Bonus boon works as a slider (enemy_level_boon.py: kind 68, levels 1..21 = +0..+20; not
set = +5). Checked in code (patched image):
- Boon row class game::facility::ObeliskCausationMenuItem, vtable 0x21537E0; item+0x60 = kind; レベル handles at
  [0x2238620] + kind * 0x28 (read 0x65CD00(store [[0x220AB10]+0x30], handle) -> +0x20, write 0x719980(handle, value),
  as the toggle 0x19640E0 and the buy routine 0x9ECD60 do); redraw = 0x19658C0(item) + 0x1965380(item, focused) as the
  toggle 0x19641A8-0x19641C4.
- Slots 39 / 40 (+0x138 / +0x140, words 0x2153918 / 0x2153920) are the game's 'return 0' defaults 0x874DC0 / 0x874DD0.
  The menu controller 0x1A25C10 / 0x1A25C90 asks the focused item's slot 39 / 40 before moving the cursor +1 / -1 along the
  [vt+0x60] axis (0x1A25BD0 / 0x1A25BF0 move along [vt+0x58] without asking the item), the way the config volume gauges
  (GaugeMenuItem 0x16A73B0 / 0x16A74F0) take left / right; item returns 1 -> input taken (0xD). So 39 = +1, 40 = -1
  (inferred: which physical button each is, and that this menu's controller reaches them, are NOT verified in game).
  The two words are RELR-relocated (bitmap 0x1AA3428), so the stored value is the function's offset, as now.
- A (slot 25, 0x19636C0 'buy next level') for kind 68: 0x19636E0 'adrp x22,#0x2238000' -> AH: kind 68 -> step +1, wrapping
  +20 -> +0, return 0xD (the toggle's 'handled' code) through the epilogue 0x19640BC; other kinds: the original instruction.
  So no buy dialog for this boon (it costs 0); the toggle (ON / OFF) is unchanged. Not set (レベル 0) steps from +5.
Records p1rec/bak_enemylvc/written.json (in place; IPS backup base.ips).
- 2026-12-06 crash on PC (ObeliskChamber): slot stubs reached only through the vtable were never lifted; the A hook's
  other-kinds path now calls them directly (harmless for kinds other than 68) so they are known functions. The crash
  also showed the controller 0x1A25C10 (lr 0x1A25C78) does call slot 39 on this menu."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_enemylvc/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == txt, (hex(a), i.mnemonic, i.op_str)
KIND, TOP = 68, 21
VT = 0x21537E0; S39, S40 = VT + 39 * 8, VT + 40 * 8
assert struct.unpack_from('<Q', mem, VT + 25 * 8)[0] == 0x19636c0 and struct.unpack_from('<Q', mem, VT + 27 * 8)[0] == 0x19640e0
assert struct.unpack_from('<Q', mem, S39)[0] == 0x874dc0 and struct.unpack_from('<Q', mem, S40)[0] == 0x874dd0
chk(0x874dc0, 'mov w0, wzr'); chk(0x874dc4, 'ret'); chk(0x874dd0, 'mov w0, wzr'); chk(0x874dd4, 'ret')
chk(0x1a25c70, 'ldr x8, [x8, #0x138]'); chk(0x1a25cf0, 'ldr x8, [x8, #0x140]')
chk(0x19636e0, 'adrp x22, #0x2238000'); chk(0x19636e4, 'ldrb w20, [x0, #0x60]'); chk(0x19640bc, 'ldp x20, x19, [sp, #0x1b0]')
chk(0x19636d8, 'stp x20, x19, [sp, #0x1b0]'); chk(0x19636d4, 'stp x22, x21, [sp, #0x1a0]')
assert struct.unpack_from('<Q', mem, VT + 55 * 8)[0] == 0x19643a0; chk(0x19643c4, 'mov x20, x0'); chk(0x1964aac, 'ldr x8, [x8, #0x1d0]')
chk(0x19641a4, 'bl #0x719980'); chk(0x19641ac, 'bl #0x19658c0'); chk(0x19641c4, 'bl #0x1965380'); chk(0x196410c, 'ldr x8, [x23, #0x620]')
for a in (S39, S39 + 4, S40, S40 + 4, 0x19636e0): assert cover(a) is None, hex(a)
sys.path.insert(0, '/home/claude/p1rec'); import gapasm, fwsw
G = fwsw.make_gaps2(gapasm)(0x1900000, 0x1a00000)
items = [
    # STEP: x19 = item, w20 = delta (+1 / -1), w21 = 1 wrap / 0 clamp. Saves x22, x30.
    ('L', 'STEP'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x22,[sp,#0x10]',
    'adrp x8,0x2238000', 'ldr x8,[x8,#0x620]', 'mov w9,#0x28', 'mov w10,#%d' % KIND, 'umaddl x22,w10,w9,x8',
    'ldr x8,[x22]', 'cbz x8,{So}',
    'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{So}', 'ldr x0,[x8,#0x30]', 'mov x1,x22', 'bl @0x65cd00', 'cbz x0,{So}',
    'ldr w8,[x0,#0x20]', 'cbnz w8,{Sh}', 'mov w8,#6',                      # not set: +5 = level 6
    ('L', 'Sh'), 'add w8,w8,w20',
    'cmp w8,#1', 'b.ge {Slo}', 'mov w8,#1', 'cbz w21,{Sset}', 'mov w8,#%d' % TOP, 'b {Sset}',
    ('L', 'Slo'), 'cmp w8,#%d' % TOP, 'b.le {Sset}', 'mov w8,#%d' % TOP, 'cbz w21,{Sset}', 'mov w8,#1',
    ('L', 'Sset'), 'mov x0,x22', 'mov w1,w8', 'bl @0x719980',
    'mov x0,x19', 'bl @0x19658c0',
    'ldr x8,[x19,#8]', 'ldr x8,[x8,#0x150]', 'cmp x8,x19', 'cset w1,eq', 'mov x0,x19', 'bl @0x1965380',
    # full row refresh = the item's own slot 55 (0x19643A0: current / next level rows, value text, calls slot 58 and
    # 0x1965380); without it the value on screen did not follow the change (owner 2026-12-06: "there is no sliders").
    'mov x0,x19', 'bl @0x19643a0',
    ('L', 'So'), 'ldr x22,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret',
    # slots 39 / 40
    ('L', 'R39'), 'ldrb w8,[x0,#0x60]', 'cmp w8,#%d' % KIND, 'b.eq {R39g}', 'mov w0,wzr', 'ret',
    ('L', 'R39g'), 'mov w9,#1', 'b {LR}',
    ('L', 'L40'), 'ldrb w8,[x0,#0x60]', 'cmp w8,#%d' % KIND, 'b.eq {L40g}', 'mov w0,wzr', 'ret',
    ('L', 'L40g'), 'movn w9,#0', 'b {LR}',
    ('L', 'LR'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]',
    'mov x19,x0', 'mov w20,w9', 'mov w21,wzr', 'bl {STEP}', 'mov w0,#1',
    'ldp x19,x20,[sp,#0x10]', 'ldr x21,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret',
    # A
    ('L', 'AH'), 'ldrb w8,[x0,#0x60]', 'cmp w8,#%d' % KIND, 'b.ne {Ao}',
    'mov x19,x0', 'mov w20,#1', 'mov w21,#1', 'bl {STEP}', 'mov w0,#0xd', 'b @0x19640bc',
    # Other kinds: call R39 / L40 directly (for a kind other than 68 they only set w8 / w0 and return 0). ObeliskChamber's
    # setup lifts only code reached by a direct branch; the stubs were reached only through the vtable words, so the
    # first Right press crashed ('indirect call to an address that is not a known function (0x710196bcd4)', owner's
    # log 2026-12-06). x19 is saved by the prologue (0x19636D8) and set to x0 by the game at 0x19636F0 anyway.
    ('L', 'Ao'), 'mov x19,x0', 'bl {R39}', 'mov x0,x19', 'bl {L40}', 'mov x0,x19',
    'adrp x22,0x2238000', 'b @0x19636e4']
labels, code = G.assemble(items)
code[0x19636e0] = b(0x19636e0, labels['AH'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
for slot, lab in ((S39, 'R39'), (S40, 'L40')):
    new[slot + 0x100] = bytearray(struct.pack('<Q', labels[lab]))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
show(dict(code), 0x19636e0, 90)
print({k: hex(v) for k, v in labels.items() if k in ('STEP', 'R39', 'L40', 'AH')}, 'records', len(new))
