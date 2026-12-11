"""Owner 2026-12-10 test of repair_motion_test.py (Repair BMAPモーション 'Thanks'): "nothing at all, she does the same raising the
right hand gesture". So Repair's BMAPモーション is never read.
Traced (main.mem, read only): 0x7B4100(seq) picks the map gesture of a non-attack action. Action type ([seq+0xA8]+0x18) 4 with an
item whose +0x49 & 0xFE == 8 ([action+0x20], or the default item [0x220A348] when 0) plays hash 0x141A7 "Rod" (the staff gesture,
the raised right hand) through 0x76F150 and returns (0x7B414C..0x7B417C); only other actions reach 0x7B41C4, which calls 0x7BAE60
(BMAPモーション, the path repair_hammer_code.py hooks at 0x7BAF18). Repair runs as such an action.
Patch (main IPS, in place, records bak_repairgesture/written.json): 0x7B4148 'b.ne 0x7B4180' -> b HR: not the staff case -> 0x7B4180
as before. Staff case: if the action's skill ([action+0x28] & 0x7FFF, table [0x22099F0]+0x40) has 配置確率 (+0x27A) 0xF5 (only
SID_FW_修理, set by repair_gesture.py), [seq+0xF8] is that skill and [seq+0xD8] (the unit) is set: w8 = skill index, go to 0x7B41C4
(0x7BAE60 with the skill: its BMAPモーション). Otherwise the Rod gesture as before (0x7B414C).
Run after the other in-place code scripts, then skill_limit_code.py. Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_repairgesture/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x7b4100, 'ldr x8, [x0, #0xa8]'); chk(0x7b4144, 'cmp w9, #8'); chk(0x7b4148, 'b.ne #0x7b4180'); chk(0x7b414c, 'ldr x1, [x0, #0xd8]')
chk(0x7b4170, 'movk w2, #1, lsl #16'); chk(0x7b41b0, 'ldr x1, [x0, #0xd8]'); chk(0x7b41b4, 'ldr x8, [x0, #0xf8]')
chk(0x7b41bc, 'ldrh w8, [x8, #0x10]'); chk(0x7b41c4, 'pacibsp '); chk(0x7b41dc, 'bl #0x7bae60'); chk(0x7b3d24, 'add x8, x8, #0x9f0')
# Owner 2026-12-10 (after the 22-39 video): "Orchel still doing the raised hand gesture" -> the first version's checks never all held.
# Now Repair is looked for in three places, first match wins: the action's skill [action+0x28], the skill pointer [seq+0xF8], and the
# global action record's skill [[0x220D168]+0x38] (warcry_taunt_code.py's trace). The unit [seq+0xD8] must be set (the Rod path needs it too).
C = [('L', 'HR'), 'b.eq {R1}', 'b @0x7b4180',
     ('L', 'R1'), 'ldr x1,[x0,#0xd8]', 'cbz x1,{R0}', 'adrp x10,0x2209000', 'add x10,x10,#0x9f0', 'ldr x10,[x10]', 'cbz x10,{R0}',
     'ldr x12,[x10,#0x40]',
     # 1: [action+0x28]
     'ldr w9,[x8,#0x28]', 'and x9,x9,#0x7fff', 'cbz w9,{R2}', 'ldr x11,[x12,x9,lsl #3]', 'cbz x11,{R2}', 'ldrb w13,[x11,#0x27a]',
     'cmp w13,#0xf5', 'b.eq {Rok}',
     # 2: [seq+0xF8]
     ('L', 'R2'), 'ldr x11,[x0,#0xf8]', 'cbz x11,{R3}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xf5', 'b.eq {Rok}',
     # 3: [[0x220D168]+0x38]
     ('L', 'R3'), 'adrp x13,0x220d000', 'ldr x13,[x13,#0x168]', 'cbz x13,{R0}', 'ldr w9,[x13,#0x38]', 'and x9,x9,#0x7fff', 'cbz w9,{R0}',
     'ldr x11,[x12,x9,lsl #3]', 'cbz x11,{R0}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xf5', 'b.ne {R0}',
     ('L', 'Rok'), 'ldrh w8,[x11,#0x10]', 'and w8,w8,#0x7fff', 'b @0x7b41c4',
     ('L', 'R0'), 'b @0x7b414c']
# TEMPORARY route test (owner 2026-12-10: the 'WinPStart' BMAP test still gave the raised hand): with REPAIR_ROUTE_TEST=1 in the
# environment, the staff case plays a different gesture for each check instead of BMAPモーション: [action+0x28] match -> WinPStart,
# [seq+0xF8] match -> Charge, record match -> BreakStart, no match -> DamageB (every staff use, while the test lasts).
if os.environ.get('REPAIR_ROUTE_TEST') == '1':
    def jh(t):
        v = 0
        for c in t.encode(): v = (v * 31 + c) & 0xffffffff
        return v
    def play(lab, name):
        v = jh(name)
        return [('L', lab), 'mov w16,#0x59f8', 'ldrb w16,[x0,x16]', 'cbz w16,{Rret}', 'adrp x8,0x216b000', 'ldr x8,[x8,#0x2b0]', 'ldr x8,[x8]',
                'ldr s0,[x8,#0x1c8]', 'movz w2,#%#x' % (v & 0xffff), 'movk w2,#%#x,lsl #16' % (v >> 16), 'b @0x76f150']
    C = [('L', 'HR'), 'b.eq {R1}', 'b @0x7b4180',
         ('L', 'R1'), 'ldr x1,[x0,#0xd8]', 'cbz x1,{Rret}', 'adrp x10,0x2209000', 'add x10,x10,#0x9f0', 'ldr x10,[x10]', 'cbz x10,{Rret}',
         'ldr x12,[x10,#0x40]',
         'ldr w9,[x8,#0x28]', 'and x9,x9,#0x7fff', 'cbz w9,{R2}', 'ldr x11,[x12,x9,lsl #3]', 'cbz x11,{R2}', 'ldrb w13,[x11,#0x27a]',
         'cmp w13,#0xf5', 'b.eq {TA}',
         ('L', 'R2'), 'ldr x11,[x0,#0xf8]', 'cbz x11,{R3}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xf5', 'b.eq {TB}',
         ('L', 'R3'), 'adrp x13,0x220d000', 'ldr x13,[x13,#0x168]', 'cbz x13,{TN}', 'ldr w9,[x13,#0x38]', 'and x9,x9,#0x7fff', 'cbz w9,{TN}',
         'ldr x11,[x12,x9,lsl #3]', 'cbz x11,{TN}', 'ldrb w13,[x11,#0x27a]', 'cmp w13,#0xf5', 'b.eq {TC}', 'b {TN}'] + \
        play('TA', 'WinPStart') + play('TB', 'Charge') + play('TC', 'BreakStart') + play('TN', 'DamageB') + [('L', 'Rret'), 'ret']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000); labels, code = G.assemble(C)
s = 0x7b4148; assert cover(s) is None, hex(s); code[s] = b(s, labels['HR'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('HR',)}, 'words', len(code))
