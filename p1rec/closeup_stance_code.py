"""Owner 2026-12-11: "you did not fix riposte animation in free cam zoom"; 2026-12-11 night: "Don't move to the next one until you fix
the close up pose". The right-stick close-up shows a unit in a stance (Riposte, Defense / Resist / Bulwark Stance) in the regular idle.
Measured in Eden with closeup_motion_log.py (2026-12-12): entering the close-up builds a detailed model object H for every unit and
soldier; its motion start 0xD31BD0(H, clip hash, ...) is called from 0xD33510 with IdleStart (0xDDBB78CE) and then from 0xD33D70 with
IdleLoop (0x0723D4B8). ctrl = [[[H+8]+0xE8]+0x48] is the unit's map motion controller (same pointer as in the map's start-motion
calls), and its +0x70 (idle after a motion) still holds GuardLoop (0x6C4E9EC9), which stance_idle_code.py makes the map choose.
Patch (main IPS, in place, records bak_closeupstance/written.json): 0xD31BD0 'pacibsp' -> b CS. CS: if the asked clip is IdleLoop,
IdleStart, IdleDLoop (0xDCD61D94) or IdleDStart (0xBE524B72) and ctrl+0x70 is GuardLoop, the clip becomes GuardLoop; then 'pacibsp'
and back to 0xD31BD4. Every other call is unchanged. 2026-12-13: ctrl+0x70 == StrokeLoop (Channel's Tai Chi, CHCLIP) is swapped the same way, and ProvokeLoop (Dual Wield's tome idle, DWCLIP) too. Only x8 / x9 / w1 are touched (x8 / x9 are overwritten at 0xD31BF8 / 0xD31C14).
Run after the other in-place code scripts, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_closeupstance/'; os.makedirs(BK, exist_ok=True)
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
chk(0xd31bd0, 'pacibsp '); chk(0xd31bd4, 'sub sp, sp, #0x170'); chk(0xd31bf8, 'ldr x8, [x0, #8]'); chk(0xd31bfc, 'str w1, [x0, #0x168]')
chk(0xd31c14, 'ldr x9, [x8, #0xe8]'); chk(0x109815c, 'ldr w20, [x19, #0x70]')
def H(s):
    h = 0
    for ch in s.encode(): h = (h * 31 + ch) & 0xffffffff
    return h
assert (H('GuardLoop'), H('IdleLoop'), H('IdleStart'), H('IdleDLoop'), H('IdleDStart')) == (0x6c4e9ec9, 0x0723d4b8, 0xddbb78ce, 0xdcd61d94, 0xbe524b72)
CHCLIP = 'StrokeLoop'   # Channel's stance slot, the same as stance_idle_code.py's CHCLIP
DWCLIP = 'ProvokeLoop'   # Dual Wield's stance slot (2026-12-13), the same as stance_idle_code.py's DWCLIP
AMCLIP = 'GambitLoop'   # Aim's stance slot (2026-12-13), the same as stance_idle_code.py's AMCLIP
def k(reg, v): return ['movz %s,#%#x' % (reg, v & 0xffff), 'movk %s,#%#x,lsl #16' % (reg, v >> 16)]
C = [('L', 'CS'), 'cbz x0,{o}']
for n in ('IdleLoop', 'IdleStart', 'IdleDLoop', 'IdleDStart'): C += k('w9', H(n)) + ['cmp w1,w9', 'b.eq {t}']
C += ['b {o}', ('L', 't'), 'ldr x8,[x0,#8]', 'cbz x8,{o}', 'ldr x8,[x8,#0xe8]', 'cbz x8,{o}', 'ldr x8,[x8,#0x48]', 'cbz x8,{o}',
      'ldr w8,[x8,#0x70]'] + k('w9', H('GuardLoop')) + ['cmp w8,w9', 'b.eq {g}'] + k('w9', H(CHCLIP)) + ['cmp w8,w9', 'b.eq {g}'] + k('w9', H(DWCLIP)) + ['cmp w8,w9', 'b.eq {g}'] + k('w9', H(AMCLIP)) + ['cmp w8,w9', 'b.ne {o}',
      ('L', 'g'), 'mov w1,w9', ('L', 'o'), 'pacibsp', 'b @0xd31bd4']
G = fwsw.make_gaps2(gapasm)(0x700000, 0x7ff000); labels, code = G.assemble(C)
s = 0xd31bd0; assert cover(s) is None, hex(s); code[s] = b(s, labels['CS'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k2) is not None for k2 in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k2: hex(labels[k2]) for k2 in ('CS',)}, 'words', len(code))
