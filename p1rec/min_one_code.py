"""Owner 2026-12-09, after the % stacking change: "result min should be +1", then "i meant +1 per stack" and "hit avo atk crit should
use after calculation stat in the permanent side". Previous version (minimum +1 in total): min_one_code.before_perstack.py.
Traced: every stat read applies the multiplier the same way (38 copies, inlined): 'fcmp s0,s1(=1.0); b.le; scvtf s1,<value>;
scvtf s2,<flat bonus>; fmadd s0,s1,s0,s2; b <fcvtzs>'. <value> is the base stat at 0x6DEF30 (unit block +0x2CC, 8 bytes per stat) and
the calculated permanent value for the combat ones (block +0x284: Atk phys / mag, Prt, Rsl, Hit, Avo, Crit, Ddg, AS; e.g. Hit 0x6E070C =
weapon Hit + (Dex + Lck) / 2 or Dex, Atk 0x6E0410 = Str/Mag + might + bonuses), so Hit / Avo / Atk / Crit % already use the calculated
permanent stat (no change needed for that).
Now: each fmadd -> F_k (saves x30, x16 = unit, x17 = the stat's entry, bl C, back). C counts N = the stacks of the unit's skills with
重複数 5 and a multiplier other than 1 for that stat (unit list +0x6F0 / +0x6F8, u32 entries: skill = table[w & 0x7FFF], stacks = bits
22-26 + 1, the skill_limit_code.py layout; the stack_pct rows) and returns s0 = max(value x mult + flat, value + flat + max(N, 1)): at least +1 per stack of the %
abilities, at least +1 for any other multiplier above x1. Registers other than x16 / x17 / s1 / s2 preserved (s1 / s2 are dead after the
merge point; no x16 / x17 use within 400 bytes of any site). In place; records bak_minone/written.json."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_minone/'; os.makedirs(BK, exist_ok=True)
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
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
import numpy as np
m = np.frombuffer(bytes(mem[:0x1a00000]), dtype='<u4')
SITES = []
for i in np.nonzero(m == 0x1f000820)[0]:   # fmadd s0, s1, s0, s2
    a = int(i) * 4
    t = [x.mnemonic + ' ' + x.op_str for x in md.disasm(bytes(mem[a - 32:a + 8]), a - 32)]
    if any(s.startswith('scvtf s2') for s in t[:-2]) and any(s.startswith('fcmp s0, s1') for s in t[:-2]):
        assert t[-1].startswith('b #'), (hex(a), t[-1]); assert t[-3].startswith('scvtf s2'), hex(a)
        SITES.append(a)
assert len(SITES) == 38 and 0x6df078 in SITES, len(SITES)
import re
UNIT = {0x6df078: ('x21', 'x24'), 0x6e0510: ('x19', 'x9')}   # (unit, entry) where the flat is read through an entry pointer
items = []
for k, a in enumerate(SITES):
    if a in UNIT: u, e = UNIT[a]; ent = ['mov x17,%s' % e]
    else:
        t = [x.mnemonic + ' ' + x.op_str for x in md.disasm(bytes(mem[a - 16:a]), a - 16)]
        mm = re.match(r'ldrsh w8, \[(x\d+), #(0x[0-9a-f]+)\]$', t[-2]); assert mm, (hex(a), t)
        u = mm.group(1); off = int(mm.group(2), 16); assert 0x284 <= off <= 0x2c4 and off % 8 == 4, hex(a)
        ent = ['add x17,%s,#%#x' % (u, off)]
    items += [('L', 'F%d' % k), 'str x30,[sp,#-0x10]!', 'mov x16,%s' % u] + ent + ['bl {C}', 'ldr x30,[sp],#0x10', 'b @%#x' % (a + 4)]
items += [('L', 'C'), 'stp x0,x1,[sp,#-0x40]!', 'stp x2,x3,[sp,#0x10]', 'stp x4,x5,[sp,#0x20]', 'stp x6,x7,[sp,#0x30]',
          'sub x2,x17,x16', 'cmp x2,#0x2cc', 'b.lo {Cc}', 'sub x2,x2,#0x2cc', 'lsr x2,x2,#3', 'lsl x2,x2,#2', 'add x2,x2,#0x198', 'b {Cg}',
          ('L', 'Cc'), 'sub x2,x2,#0x284', 'lsr x2,x2,#3', 'lsl x2,x2,#2', 'add x2,x2,#0x15c',
          ('L', 'Cg'), 'mov w3,#0', 'ldr x4,[x16,#0x6f0]', 'ldr x5,[x16,#0x6f8]', 'adrp x6,0x216a000', 'ldr x6,[x6,#0x8c0]', 'ldr x6,[x6]',
          'ldr x6,[x6,#0x40]',
          ('L', 'Cl'), 'cmp x4,x5', 'b.hs {Cd}', 'ldr w7,[x4],#4', 'and x0,x7,#0x7fff', 'ldr x0,[x6,x0,lsl #3]', 'cbz x0,{Cl}',
          'ldrb w1,[x0,#0x119]', 'cmp w1,#5', 'b.ne {Cl}', 'ldr w1,[x0,x2]', 'eor w1,w1,#0x3f800000', 'cbz w1,{Cl}',
          'ubfx w1,w7,#22,#5', 'add w1,w1,#1', 'add w3,w3,w1', 'b {Cl}',
          ('L', 'Cd'), 'cmp w3,#0', 'csinc w3,w3,wzr,ne', 'fmul s0,s1,s0', 'fadd s0,s0,s2', 'fadd s1,s1,s2', 'scvtf s2,w3', 'fadd s1,s1,s2',
          'fmax s0,s0,s1', 'ldp x6,x7,[sp,#0x30]', 'ldp x4,x5,[sp,#0x20]', 'ldp x2,x3,[sp,#0x10]', 'ldp x0,x1,[sp],#0x40', 'ret']
G = fwsw.make_gaps2(gapasm)(0x1500000, 0x15ff000)
labels, code = G.assemble(items)
for k, a in enumerate(SITES): code[a] = b(a, labels['F%d' % k], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(labels, open(BK + 'labels.json', 'w'))
print('sites', len(SITES), 'words', len(code))
