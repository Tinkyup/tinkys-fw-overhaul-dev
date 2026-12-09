"""Owner 2026-12-09, after the % stacking change: "result min should be +1". Reading taken: when a stat multiplier above x1 applies, the
stat goes up by at least 1 in total (not per stack).
Traced: every stat / Hit / Avo / Crit read applies the multiplier the same way (38 copies, inlined): 'fcmp s0,s1(=1.0); b.le ...;
scvtf s1,<own stat>; scvtf s2,<flat bonus>; fmadd s0,s1,s0,s2; b <fcvtzs>' (main 0x6DF078 base stats, 0x6E0410.. Hit / Avo / Crit
etc., and their inlined copies). Each fmadd -> 'b F_k': s0 = max(own x mult + flat, own + flat + 1); 'b' back. s1 / s2 are dead after
the merge point (the other path defines s1 differently and never sets s2). Applies to every multiplier above x1, not only the stacking
abilities (a bonus that already gives +1 or more is unchanged). In place; records bak_minone/written.json."""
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
items = []
for k, a in enumerate(SITES):
    items += [('L', 'F%d' % k), 'fmul s0,s1,s0', 'fadd s0,s0,s2', 'fadd s1,s1,s2', 'fmov s2,#1.0', 'fadd s1,s1,s2', 'fmax s0,s0,s1',
              'b @%#x' % (a + 4)]
G = fwsw.make_gaps2(gapasm)(0x1500000, 0x15ff000)
labels, code = G.assemble(items)
for k, a in enumerate(SITES): code[a] = b(a, labels['F%d' % k], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(labels, open(BK + 'labels.json', 'w'))
print('sites', len(SITES), 'words', len(code))
