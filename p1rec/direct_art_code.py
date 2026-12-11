"""Owner 2026-12-10 test of the path commands: Dance "an icon (with no icon) flashing unlike the vanilla dance, then the game stalls
until i press skip"; Repair "the generic hands in the air animation, and the game also stalls after"; Shield Ally "hangs afterwards".
Traced (main.mem, read only): MapUnitCommandMenu::CreateBind 0x1A2D520 builds one item class per skill kind. The top-level item for
a 種類 2 skill with コマンド名 is DirectSkillMenuItem (vtable 0x2168CE0, made at 0x1A334E0, skill handle at item +0x54); its A-press
0x1A336A0 sets only the target position, action kind [[0x216B010]]+0x14 = vfunc +0x260 = 0x12 and [[0x220F890]]+0x98 = vfunc
+0x280 = 0x18: the map-gimmick sequence the game uses for Calm / Throw Feed / Quell Sandstorm (Skill 表示 1, no gesture). The
Combat Arts item (vtable 0x2166428, made at 0x1A2DB64, kind mask 1 << 2) presses through 0x1A30B00: it also sets the action up
with 0x77B5A0(action +8, unit, 5, 0), puts the skill in [action +0x30] (15 bits, skill_limit layout), [action +0x34] from vfunc
+0x248, calls the action's vfunc +0x18, and uses kind 5 / sequence 0xE. Vanilla Dance (表示 7, gesture) ran that way.
Patch (main IPS, in place, records bak_directart/written.json): 0x1A336F0 'adrp x20, #0x216b000' (in 0x1A336A0 after its three
enable checks passed; x19 = item) -> b HK: when the item's skill has 表示 (Skill +0x2F2) bit 1 (BMAP gesture; the six path
commands have 3 or 7, the game's own direct gimmicks 1), run the Combat Arts press body (as 0x1A30B00 with kind 5 / 0xE and the
skill from item +0x54), then 0x1A33754 (the shared tail: [0x21B62A8] = item +0x28, return 2); else the original.
Run after the other in-place code scripts, before skill_limit_code.py. Not tested in game.
Owner test 2026-12-10: WRONG, the commands open the Combat Arts list (sequence 0xE is the arts picker). Taken out with
`--remove` (drops this script's records); do not run it without that flag."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_directart/'; os.makedirs(BK, exist_ok=True)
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
if '--remove' in sys.argv:
    json.dump([], open(WR, 'w')); print('direct art: removed'); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
for a, t in ((0x1a336f0, 'adrp x20, #0x216b000'), (0x1a336f4, 'mov x0, x19'), (0x1a336f8, 'ldr x20, [x20, #0x10]'),
             (0x1a33754, 'ldr w8, [x19, #0x28]'), (0x1a33764, 'b #0x1a3376c'),
             (0x1a336ac, 'stp x20, x19, [sp, #0x20]'), (0x1a336a8, 'str x21, [sp, #0x10]'),
             (0x1a30b28, 'adrp x8, #0x216b000'), (0x1a30b30, 'ldr x8, [x8, #0x30]'), (0x1a30b80, 'bl #0x77b5a0'),
             (0x1a30b9c, 'ldr w8, [x21, #0x30]'), (0x1a30bc4, 'ldr x8, [x8, #0x248]'), (0x1a30bd4, 'ldr x8, [x8, #0x20]'),
             (0x1a30be8, 'str w0, [x21, #0x34]'), (0x1a30bf0, 'ldr x8, [x8, #0x18]'), (0x1a30c38, 'strb w0, [x20, #0x14]'),
             (0x1a30c58, 'str w0, [x8, #0x98]'), (0x1a2fd24, 'ldr w8, [x0, #0x54]'), (0x1a2fd28, 'ldr x9, [x9, #0x8c0]'),
             (0x1a336e8, 'blr x8'), (0x1a336ec, 'tbz w0, #0, #0x1a33768')):
    chk(a, t)
vt = lambda v, o: struct.unpack_from('<Q', mem, v + o)[0]
assert (vt(0x2168ce0, 0xc8), vt(0x2166428, 0xc8)) == (0x1a336a0, 0x1a30b00)
assert vt(0x2168ce0, 0x238) == vt(0x2166428, 0x238) and vt(0x2168ce0, 0x248) == vt(0x2166428, 0x248)
C = [('L', 'HK'), 'ldr w16,[x19,#0x54]', 'and x16,x16,#0x7fff', 'cbz x16,{O}', 'adrp x17,0x216a000', 'ldr x17,[x17,#0x8c0]', 'ldr x17,[x17]',
     'ldr x17,[x17,#0x40]', 'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{O}', 'ldrh w16,[x17,#0x2f2]', 'and w16,w16,#2', 'cbnz w16,{A}',
     ('L', 'O'), 'adrp x20,0x216b000', 'b @0x1a336f4',
     ('L', 'A'), 'adrp x8,0x216b000', 'ldr x8,[x8,#0x30]', 'ldr x21,[x8]',
     'ldr x8,[x19]', 'ldr x8,[x8,#0x238]', 'mov x0,x19', 'blr x8', 'mov x20,x0',
     'add x0,x21,#8', 'mov x1,x20', 'mov w2,#5', 'mov x3,#0', 'bl @0x77b5a0',
     'ldr w9,[x19,#0x54]', 'ldr w8,[x21,#0x30]', 'bfxil w8,w9,#0,#15', 'str w8,[x21,#0x30]',
     'ldr x8,[x19]', 'ldr x8,[x8,#0x248]', 'mov x0,x19', 'blr x8', 'cbz x0,{A1}', 'ldr x8,[x0]', 'ldr x8,[x8,#0x20]', 'blr x8', 'b {A2}',
     ('L', 'A1'), 'mov w0,#-1',
     ('L', 'A2'), 'ldr x8,[x21,#8]', 'str w0,[x21,#0x34]', 'add x0,x21,#8', 'ldr x8,[x8,#0x18]', 'blr x8',
     'adrp x20,0x216b000', 'ldr x20,[x20,#0x10]', 'ldr x21,[x20]', 'ldr x8,[x19]', 'ldr x8,[x8,#0x238]', 'mov x0,x19', 'blr x8',
     'cbz x0,{A3}', 'ldrsb w8,[x0,#0x248]', 'ldrsb w9,[x0,#0x249]', 'stp w8,w9,[x21,#0xc]',
     ('L', 'A3'), 'ldr x20,[x20]', 'mov w0,#5', 'strb w0,[x20,#0x14]',
     'adrp x8,0x220f000', 'ldr x8,[x8,#0x890]', 'cbz x8,{A4}', 'mov w0,#0xe', 'str w0,[x8,#0x98]',
     ('L', 'A4'), 'b @0x1a33754']
GA = fwsw.make_gaps2(gapasm)(0x1000000, 0x1400000); labels, code = GA.assemble(C)
assert cover(0x1a336f0) is None
code[0x1a336f0] = b(0x1a336f0, labels['HK'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK', 'A')}, 'words', len(code))
