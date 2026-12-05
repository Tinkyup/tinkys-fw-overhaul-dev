"""Always-on code patch (Mods/exefs), owner 2026-12-01: No Level Cap boon -> units can level past 99, up to 255.
Found: a unit's level is a byte at unit +0x1F2 (u8, so 255 is the ceiling). The game caps it at 99 with an immediate in
every place that sets or derives a level: EXP add + level from the table (0x8B49F4 / 0x8CD5C4: total EXP capped at
table[min(size, 99) - 1]), the set-level routines (0x6D35AC, 0x6D3778.., 0x6D766C, 0x6DC408, 0x6DCD50, 0x6DDB4C,
0x6DE2BC), level-up loops (0x7FFA44, 0x177ACE8), person base level + offsets (Person +0x1BB / +0x1C0, many copies),
spawn descriptors, the drill level (0x959894), the EXP gauge / level-up screens and the level number widgets
(mov w3,#99 before 0x18C4AE0-style calls). List: p1rec/level_cap_sites.json (175 instructions), collected by scanning
every `cmp wN,#99` paired with a `mov wM,#99` + csel lt/lo next to a level access, plus hand-checked ones. Left alone:
#99/#100 that are not levels (hit/percent maths at 0x96A6xx, rounding in the drill formula 0x80535C, discount rates
0x954470 / 0x9567D0, counters 0x8F1E80 / 0x8F29B0).
Patch: each listed `mov wM,#99` loads the cap instead, each `cmp wN,#99` (#98 / #100: cap -1 / +1) compares with it,
through a 5-6 word trampoline (stp x0,x30 ; bl CAP ; ... ; ldp ; b back). CAP returns 255 when the boon variable
因果報酬_レベル_2章以降 >= 1 and 因果報酬_状態_2章以降 != 1 (1 = switched OFF), else 99; it saves x1-x18, x30, q0-q7,
q16-q31 and the flags, so the patched spot sees only the one register / flag change it had before.
Growth.bin has levels 100-255 (level_table.py), 100 EXP each. In place; drops its own earlier records (written.json)."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_levelcap/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): recs.pop(a, None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + rs[a]
    open(P, 'wb').write(bytes(o + b'EEOF'))
wr(recs)
SITES = [(a, v) for a, v in json.load(open('/home/claude/p1rec/level_cap_sites.json'))]
for a, v in SITES:
    if v[0] == 'L': chk(a, 'mov %s, #0x63' % v[1])
    else: chk(a, 'cmp %s, #%#x' % (v[1], 0x63 + v[2]))
    assert v[1] not in ('w0', 'w30')
    assert a + 0x100 not in recs, ('site already patched', hex(a))
def fnv1(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
INV = {'b.eq': 'b.ne', 'b.ne': 'b.eq', 'cbz': 'cbnz', 'cbnz': 'cbz'}
def farify(items):
    far = []; q = [0]
    for it in items:
        if isinstance(it, str) and it.split()[0] in INV and '{' in it:
            op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
            far += ['%s %s{s%d}' % (INV[op], head, q[0]), 'b ' + tgt, ('L', 's%d' % q[0])]; q[0] += 1
        else: far.append(it)
    return far
G = Gaps(0x1000000, 0x1a00000)
LV, ST = fnv1('因果報酬_レベル_2章以降'), fnv1('因果報酬_状態_2章以降')
SZ = 0x230
save = ['sub sp,sp,#%#x' % SZ] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * (r - 1)) for r in range(1, 19, 2)] + \
       ['mrs x1,nzcv', 'stp x30,x1,[sp,#0x90]'] + \
       ['stp q%d,q%d,[sp,#%#x]' % (q, q + 1, 0xa0 + 0x10 * i) for i, q in enumerate(list(range(0, 8, 2)) + list(range(16, 32, 2)))]
NQ = 0xa0 + 0x10 * 12; assert NQ + 0x10 <= SZ                      # key slot at NQ
restore = ['ldp q%d,q%d,[sp,#%#x]' % (q, q + 1, 0xa0 + 0x10 * i) for i, q in enumerate(list(range(0, 8, 2)) + list(range(16, 32, 2)))] + \
          ['ldp x30,x1,[sp,#0x90]', 'msr nzcv,x1'] + ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * (r - 1)) for r in range(1, 19, 2)] + \
          ['add sp,sp,#%#x' % SZ, 'ret']
cap = save + ['adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{n99}'] + mov64(9, LV) + ['str x9,[sp,#%#x]' % NQ,
       'ldr x0,[x8,#0x30]', 'add x1,sp,#%#x' % NQ, 'bl @0x65cd00', 'cbz x0,{n99}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.lt {n99}',
       'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#%#x]' % NQ,
       'ldr x0,[x8,#0x30]', 'add x1,sp,#%#x' % NQ, 'bl @0x65cd00', 'cbz x0,{n255}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {n99}',
       ('L', 'n255'), 'mov w0,#0xff', 'b {out}', ('L', 'n99'), 'mov w0,#0x63', ('L', 'out')] + restore
# b.lt is not in INV: make it gap-safe by hand
cap = [('b.ge {lt%d}' % i if it == 'b.lt {n99}' else it) for i, it in enumerate(cap)]
k = [i for i, it in enumerate(cap) if isinstance(it, str) and it.startswith('b.ge {lt')][0]
cap[k + 1:k + 1] = ['b {n99}', ('L', cap[k][6:-1])]
labels, capc = G.assemble([('L', 'entry')] + farify(cap)); first_gap = labels['entry']
code = dict(capc)
for a, v in SITES:
    if v[0] == 'L':
        body = ['stp x0,x30,[sp,#-0x10]!', 'bl @%#x' % first_gap, 'mov %s,w0' % v[1], 'ldp x0,x30,[sp],#0x10', 'b @%#x' % (a + 4)]
    else:
        d = v[2]
        body = ['stp x0,x30,[sp,#-0x10]!', 'bl @%#x' % first_gap] + (['add w0,w0,#%d' % d] if d > 0 else ['sub w0,w0,#%d' % -d] if d < 0 else []) + \
               ['cmp %s,w0' % v[1], 'ldp x0,x30,[sp],#0x10', 'b @%#x' % (a + 4)]
    lb, t = G.assemble([('L', 'e')] + body)
    code.update(t); code[a] = b(a, lb['e'], False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w'))
wr(recs)
show({a: w for a, w in capc.items()}, first_gap, 200)
print('CAP at', hex(first_gap), 'sites', len(SITES), 'records', len(recs))
