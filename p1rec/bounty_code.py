"""Always-on code patch (Mods/exefs), owner 2026-12-01: NG+ Karma Bounty.
Owner: part of the NG+ switch (Elite Enemies boon ON and a route clear in the clear data); the karma shards the game
gives after each story chapter x20 (vanilla 20 -> 400; the two Part 3 chapters with 30 -> 600, the one with 25 -> 500).
Found: timeline command 種類 28 (60 rows in Timeline_Part*.bin, 引数 '20' / '25' / '30') is case 28 of the timeline
command handler 0x894B20 (jump table 0x1B85282): 0x895048 'ldr w9,[x9,#0x178]' reads the amount, 0x89504C adds it to
the karma shards [[0x220AB10]+0x50], capped at 99999 by the game. That load goes through a stub that multiplies by 20
when the switch is active. Paralogue clears (SideStoryReward native 0x11AF2F0) add 400 when the switch
is active (paralogues have no chapter karma). In place; drops its own earlier records (bak_bounty/written.json)."""
import os, sys, struct, json, shutil, re
sys.path.insert(0, '/home/claude/exefs'); here = os.getcwd(); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_bounty/'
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
SITE = 0x895048
chk(SITE, 'ldr w9, [x9, #0x178]'); chk(SITE + 4, 'add w9, w10, w9'); chk(SITE - 4, 'ldr w10, [x8, #0x50]'); chk(SITE + 0x1c, 'str w9, [x8, #0x50]')
assert SITE + 0x100 not in recs
S = [('L', 'S')] + sv + ['bl {E}', 'str w0,[sp,#0x98]'] + rs_ + [
     'ldr w9,[x9,#0x178]', 'str x11,[sp,#-0x10]!', 'ldr w11,[sp,#-0x8+0x10]' if False else 'nop',
     'ldr x11,[sp],#0x10']
# simpler: keep the flag in x16/x17-free way: recompute after restore is not possible, so carry it on the stack
S = [('L', 'S'), 'sub sp,sp,#0xb0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['str x30,[sp,#0x90]',
     'bl {E}', 'str w0,[sp,#0xa0]'] + ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['ldr x30,[sp,#0x90]',
     'ldr w9,[x9,#0x178]', 'ldr w11,[sp,#0xa0]', 'cbz w11,{Sx}', 'mov w11,#20', 'mul w9,w9,w11',
     ('L', 'Sx'), 'ldr x11,[sp,#0x58]', 'add sp,sp,#0xb0', 'b @%#x' % (SITE + 4)]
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
# Paralogue clears (owner 2026-12-01: "Paralogue karma"): paralogues have no chapter karma row, so the native
# SideStoryReward(ssid) (registered at 0x11B1370 -> 0x11AF2F0; the paralogue map scripts call it on clear, the game
# then pays SideStory.bin's gold / renown / item) also adds PARA karma shards when the switch is active (cap 99999 as
# the game). Its first instruction (pacibsp) moves into the stub, which jumps back to 0x11AF2F4.
KSITE = 0x11af2f0; PARA = 400
chk(KSITE, 'pacibsp '); chk(KSITE + 4, 'sub sp, sp, #0x50'); chk(0x11b1370, 'adr x13, #0x11af2f0')
assert KSITE + 0x100 not in recs
K = [('L', 'K'), 'sub sp,sp,#0xb0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['str x30,[sp,#0x90]',
     'bl {E}', 'cbz w0,{Kx}', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Kx}', 'ldr w9,[x8,#0x50]',
     'mov w10,#%d' % PARA, 'add w9,w9,w10', 'mov w10,#0x869f', 'movk w10,#1,lsl #16', 'cmp w9,w10', 'csel w9,w9,w10,ls',
     'str w9,[x8,#0x50]',
     ('L', 'Kx')] + ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['ldr x30,[sp,#0x90]',
     'add sp,sp,#0xb0', 'pacibsp', 'b @%#x' % (KSITE + 4)]
labels, code = assemble(farify(E + S + K))
code = dict(code); code[SITE] = b(SITE, labels['S'], False); code[KSITE] = b(KSITE, labels['K'], False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); wr(recs)
show(dict(code), labels['S'], 50)
print('words', len(code), 'records', len(recs))
os.chdir(here)
