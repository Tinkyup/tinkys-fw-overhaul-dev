"""Always-on code patch (Mods/exefs), owner 2026-12-01: NG+ power score for the enemy-level average.
Owner approved: tiers ahead of curve, +5 levels per tier (expected tier: base below Lv 20, intermediate 20-34, advanced
35-44, master 45+; divine counts one tier above master); gear: the unit's best weapon adds its forge level (+1..+3,
capped at 3) and +3 if it is unique (Item 価値 5), gear capped at +5; gated like Elite Enemies (that boon bought and ON
and a route clear in the clear data).
Where: the enemy-level base routine 0x122F8E0 collects your units' levels (0x122F9B0 'ldrb w23,[x20,#0x1F2]', x20 = unit)
into a list, averages the top 10 and stores it in the game state (+0x44). That load goes through a stub that adds the
bonus (capped at 255); the unit itself is not changed.
- class: Job = unit +0x190, rank +0x31; ahead = rank - expected tier (1-4 by level), bonus 5 x ahead if > 0.
- gear: inventory 10 slots at unit +0x33C, stride 0x18 (u16 item index at +0, flag bit 0 at +3 = present, as the game's
  loop at 0x6D4900 reads them); item = [[0x22099F8] + 0x40][index]; weapons only (用途 +0x49 == 1); forge level = the digit
  after '+' in the item's 引数 string (+0x28, 'MID_Arms+N'); unique = 価値 (+0x54) == 5.
In place; drops its own earlier records (bak_power/written.json)."""
import os, sys, struct, json, shutil, re
sys.path.insert(0, '/home/claude/exefs'); here = os.getcwd(); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_power/'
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
SITE = 0x122f9b0
chk(SITE, 'ldrb w23, [x20, #0x1f2]'); chk(SITE + 4, 'ldp x24, x8, [sp, #0x18]'); chk(0x6d4918, 'add x20, x0, #0x33c')
chk(0x6d4950, 'ldurh w10, [x9, #-0x13]'); chk(0x6d4958, 'ldurb w11, [x9, #-0x10]'); chk(0x6d4960, 'ldr x11, [x8, #0x40]')
assert SITE + 0x100 not in recs
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h or 0xFFFFFFFFFFFFFFFF
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
INV = {'b.eq': 'b.ne', 'b.ne': 'b.eq', 'cbz': 'cbnz', 'cbnz': 'cbz', 'b.lt': 'b.ge', 'b.ge': 'b.lt', 'b.lo': 'b.hs',
       'b.hs': 'b.lo', 'b.hi': 'b.ls', 'b.ls': 'b.hi', 'b.le': 'b.gt', 'b.gt': 'b.le'}
q = [0]
def farify(items):
    far = []
    for it in items:
        if isinstance(it, str) and it.split()[0] in INV and '{' in it:
            op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
            far += [('PAIR', '%s %s{s%d}' % (INV[op], head, q[0]), 'b ' + tgt), ('L', 's%d' % q[0])]; q[0] += 1
        else: far.append(it)
    return far
LV, ST = fnv('因果報酬_レベル_3章以降'), fnv('因果報酬_状態_3章以降')
sv = ['sub sp,sp,#0xa0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['str x30,[sp,#0x90]']
rs_ = ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['ldr x30,[sp,#0x90]', 'add sp,sp,#0xa0']
E = [('L', 'E'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Eno}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Eno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Eno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Ecd}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Eno}',
     ('L', 'Ecd'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{Eno}', 'mov w15,#1',
     ('L', 'Ecl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {Eyes}',
     'add w15,w15,#1', 'cmp w15,#9', 'b.ls {Ecl}',
     ('L', 'Eno'), 'mov w0,#0', 'b {Eout}', ('L', 'Eyes'), 'mov w0,#1', ('L', 'Eout'), 'ldp x29,x30,[sp],#0x20', 'ret']
# stub: w23 = level (+ bonus when active)
S = [('L', 'S')] + sv + [
     'bl {E}', 'ldrb w23,[x20,#0x1f2]', 'cbz w0,{Sout}',
     # class
     'mov w9,#1', 'cmp w23,#20', 'b.lo {Sexp}', 'mov w9,#2', 'cmp w23,#35', 'b.lo {Sexp}', 'mov w9,#3', 'cmp w23,#45', 'b.lo {Sexp}', 'mov w9,#4',
     ('L', 'Sexp'), 'mov w16,#0', 'ldr x10,[x20,#0x190]', 'cbz x10,{Sgear}', 'ldrb w10,[x10,#0x31]', 'subs w10,w10,w9', 'b.le {Sgear}',
     'add w16,w10,w10,lsl #2',
     # gear: best weapon among 10 inventory slots
     ('L', 'Sgear'), 'mov w17,#0', 'adrp x8,0x2209000', 'ldr x8,[x8,#0x9f8]', 'cbz x8,{Sadd}', 'ldr x8,[x8,#0x40]', 'cbz x8,{Sadd}',
     'add x11,x20,#0x33c', 'mov w12,#0',
     ('L', 'Sl'), 'ldrh w13,[x11]', 'cbz w13,{Sn}', 'ldrb w14,[x11,#3]', 'tbz w14,#0,{Sn}',
     'ldr x13,[x8,x13,lsl #3]', 'cbz x13,{Sn}', 'ldrb w14,[x13,#0x49]', 'cmp w14,#1', 'b.ne {Sn}',
     'mov w15,#0', 'ldr x14,[x13,#0x28]', 'cbz x14,{Sval}',
     ('L', 'Sch'), 'ldrb w10,[x14],#1', 'cbz w10,{Sval}', 'cmp w10,#0x2b', 'b.ne {Sch}', 'ldrb w10,[x14]', 'sub w10,w10,#0x30',
     'cmp w10,#9', 'b.hi {Sval}', 'mov w15,w10', 'cmp w15,#3', 'b.ls {Sval}', 'mov w15,#3',
     ('L', 'Sval'), 'ldrb w10,[x13,#0x54]', 'cmp w10,#5', 'b.ne {Sbest}', 'add w15,w15,#3',
     ('L', 'Sbest'), 'cmp w15,w17', 'b.ls {Sn}', 'mov w17,w15',
     ('L', 'Sn'), 'add x11,x11,#0x18', 'add w12,w12,#1', 'cmp w12,#10', 'b.lo {Sl}',
     'cmp w17,#5', 'b.ls {Sadd}', 'mov w17,#5',
     ('L', 'Sadd'), 'add w23,w23,w16', 'add w23,w23,w17', 'cmp w23,#0xff', 'b.ls {Sout}', 'mov w23,#0xff',
     ('L', 'Sout')] + rs_ + ['b @%#x' % (SITE + 4)]
G = Gaps(0x600000, 0x1a00000)
def assemble(items):
    seq = []; labels = {}; pend = []; g = None; k = 6
    def newgap():
        nonlocal g, k
        ng = G.G[G.i]; G.i += 1
        if g is not None: seq.append((g + 4 * k, 'b @%#x' % ng))
        g = ng; k = 0
    def slot():
        nonlocal g, k
        if k == 6:
            ng = G.G[G.i]; G.i += 1
            if g is not None: seq.append((g + 24, 'b @%#x' % ng))
            g = ng; k = 0
        a = g + 4 * k; k += 1; return a
    for it in items:
        if isinstance(it, tuple) and it[0] == 'L': pend.append(it[1]); continue
        texts = list(it[1:]) if isinstance(it, tuple) else [it]
        if len(texts) == 2 and 3 < k < 6: newgap()
        for t in texts:
            a = slot()
            for p_ in pend: labels[p_] = a
            pend = []; seq.append((a, t))
    assert not pend
    out = {}
    for a, t in seq:
        t = re.sub(r'\{(\w+)\}', lambda m: '@%#x' % labels[m.group(1)], t)
        m = re.match(r'(bl?) @(0x[0-9a-f]+)$', t)
        if m: out[a] = b(a, int(m.group(2), 16), m.group(1) == 'bl'); continue
        m = re.match(r'adrp x(\d+),(0x[0-9a-f]+)$', t)
        if m: out[a] = adrp(a, int(m.group(2), 16), int(m.group(1))); continue
        m = re.match(r'(cbz|cbnz) ([wx])(\d+),@(0x[0-9a-f]+)$', t)
        if m:
            d = int(m.group(4), 16); assert abs(d - a) < 0xff000, t
            out[a] = cbz(a, d, int(m.group(3)), m.group(2) == 'x') | (0x01000000 if m.group(1) == 'cbnz' else 0); continue
        m = re.match(r'b\.(\w\w) @(0x[0-9a-f]+)$', t)
        if m:
            d = int(m.group(2), 16); assert abs(d - a) < 0xff000, t
            out[a] = bcond(a, d, COND[m.group(1)]); continue
        m = re.match(r'tbz w(\d+),#0,@(0x[0-9a-f]+)$', t)
        if m:
            d = int(m.group(2), 16); assert abs(d - a) < 0x7000, t
            out[a] = 0x36000000 | ((((d - a) >> 2) & 0x3fff) << 5) | int(m.group(1)); continue
        out[a] = asm(t)
    for a in out: assert struct.unpack_from('<I', mem, a)[0] == 0, hex(a)
    return labels, out
# tbz with a far label is not safe: make it a tst + b.eq pair
S = [('tst w14,#1' if it == 'tbz w14,#0,{Sn}' else it) for it in S]
k_ = S.index('tst w14,#1'); S.insert(k_ + 1, 'b.eq {Sn}')
labels, code = assemble(farify(E + S))
code = dict(code); code[SITE] = b(SITE, labels['S'], False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); wr(recs)
show(dict(code), labels['S'], 30)
print('words', len(code), 'records', len(recs))
os.chdir(here)
