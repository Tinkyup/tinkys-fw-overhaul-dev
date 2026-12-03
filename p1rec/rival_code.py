"""Always-on code patch (Mods/exefs), owner 2026-12-01: NG+ rival copies.
Owner approved: enemy-side copies of your characters take your clear-data build (class, stats, items, skills) when the
Elite Enemies boon is ON and the clear data holds a route clear; level = the higher of map and record, and missing levels
are added as the game's bonus-level stats; items carried (not dropped by the merge); the record = that character's
highest-level record over all 9 route clears (the Part 3 clear included); not in the prologue (Part 0).
Who: an enemy unit whose character, followed through Person アセット流用 (runtime +0x270) to its end, has a roster number
(+0x30 != 0), e.g. PID_SC13_12_カイ -> PID_カイ, and a record (game lookup 0x8FD4E0 per roster, person then its link).
Where: story maps: the deploy loop's call for rows of the other forces, 0x742068 'bl 0x743040' (x26 = runtime row,
+0x30 = 軍; enemy = 1); command battles: 0x1051998 'cmp w8,#1' (w8 = request type, 1 = enemy side, x20 = the unit),
after the mirror stub at 0x1051994. Merge = Unit::Merge 0x6E47A0(unit, record, 1) (level and EXP: the higher; skills
added to the unit's own list at 0x6E4B78, so boss markers stay); then 0x6D8F40(unit, map level - record level).
Class (owner 2026-12-01): rival copies always take the record's class, in every Part (Merge mode 0x201, hook at 0x6E47DC).
In place; drops its own earlier records (bak_rival/written.json).
Exception (owner 2026-12-02): PID_BD12_07_マーズ (Dietrich chapter 5 duel, command battle BD12_07) is never merged."""
import os, sys, struct, json, shutil, re
sys.path.insert(0, '/home/claude/exefs'); here = os.getcwd(); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_rival/'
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
R1 = 0x742068; R2 = 0x1051998
chk(R1, 'bl #0x743040'); chk(0x74204c, 'ldr x26, [sp, #0x78]'); chk(0x742058, 'ldrb w8, [x26, #0x30]'); chk(R1 + 4, 'str x0, [sp, #0x90]')
chk(R2, 'cmp w8, #1'); chk(R2 + 4, 'b.eq #0x1051ab8'); chk(0x1051984, 'mov x0, x20')
chk(0x6d8550, 'bl #0x6d8f40'); chk(0x6d8f40, 'cbz w1, #0x6d92ec'); chk(0x8fd5bc, 'ldr x9, [x0]')
for a in (R1, R2): assert a + 0x100 not in recs
LOOK = [('L', 'look'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl @0x8fd4e0', 'cbnz x0,{lret}',
 'ldr x1,[sp,#0x18]',
 ('L', 'lup'), 'ldr x9,[x1,#0x270]', 'cbz x9,{lroot}', 'mov x1,x9', 'b {lup}',
 ('L', 'lroot'), 'ldr x9,[sp,#0x18]', 'cmp x1,x9', 'b.eq {lnone}', 'ldr x0,[sp,#0x10]', 'bl @0x8fd4e0', 'b {lret}',
 ('L', 'lnone'), 'mov x0,#0',
 ('L', 'lret'), 'ldp x29,x30,[sp],#0x20', 'ret']
BEST = [('L', 'best'),
 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'str x23,[sp,#0x30]',
 'mov x19,x0', 'mov x21,#0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{bdone}', 'ldr x20,[x8,#0xb0]', 'cbz x20,{bdone}', 'mov w23,#1',
 ('L', 'bl1'), 'mov w10,#0xd8', 'umaddl x0,w23,w10,x20', 'add x0,x0,#0x100', 'mov x1,x19', 'bl {look}', 'cbz x0,{bnx}',
 'cbz x21,{btk}', 'ldrb w9,[x0,#0x1f2]', 'ldrb w10,[x21,#0x1f2]', 'cmp w9,w10', 'b.ls {bnx}',
 ('L', 'btk'), 'mov x21,x0',
 ('L', 'bnx'), 'add w23,w23,#1', 'cmp w23,#9', 'b.ls {bl1}',
 ('L', 'bdone'), 'mov x0,x21', 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldr x23,[sp,#0x30]',
 'ldp x29,x30,[sp],#0x40', 'ret']
# RIV: x0 = enemy unit -> takes the best record of the character it copies (if one of yours), level kept, missing
# levels added as bonus-level stats (0x6D8F40, the routine Hard uses)
RIV = [('L', 'riv'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0',
 'cbz x19,{rout}', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{rout}', 'ldr w9,[x8,#0x3c]', 'cbz w9,{rout}',
 'bl {E}', 'cbz w0,{rout}',
 'ldr x20,[x19,#0x188]', 'cbz x20,{rout}',
 # owner 2026-12-02 (softlock): Dietrich chapter 5 duel (BD12_07) keeps the game's own Mars
 'ldr x0,[x20,#8]', 'cbz x0,{rgo}', 'bl @0x7ac700'] + mov64(9, fnv('PID_BD12_07_マーズ')) + ['cmp x0,x9', 'b.eq {rout}',
 ('L', 'rgo'), 'mov x10,x20',
 ('L', 'rup'), 'ldr x11,[x10,#0x270]', 'cbz x11,{rtop}', 'mov x10,x11', 'b {rup}',
 ('L', 'rtop'), 'ldrb w11,[x10,#0x30]', 'cbz w11,{rout}',
 'mov x0,x20', 'bl {best}', 'cbz x0,{rout}', 'mov x21,x0',
 'ldrb w22,[x19,#0x1f2]', 'mov w2,#0x201', 'mov x0,x19', 'mov x1,x21', 'bl @0x6e47a0',
 'ldrb w9,[x21,#0x1f2]', 'subs w1,w22,w9', 'b.ls {rout}', 'mov x0,x19', 'bl @0x6d8f40',
 ('L', 'rout'), 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret']
S1 = [('L', 'S1'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl @0x743040', 'str x0,[sp,#0x10]', 'cbz x0,{S1o}',
 'ldrb w8,[x26,#0x30]', 'cmp w8,#1', 'b.ne {S1o}', 'bl {riv}',
 ('L', 'S1o'), 'ldr x0,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret']
S2 = [('L', 'S2'), 'cmp w8,#1', 'b.ne {S2o}'] + sv + ['mov x0,x20', 'bl {riv}'] + rs_ + [
 ('L', 'S2o'), 'ldr w8,[x23,#0x40]', 'cmp w8,#1', 'b @%#x' % (R2 + 4)]
# Keep-class marker (owner 2026-12-01: "Let underworld rival copies keep their own class, taking only your unit's level,
# stats, items and skills"): every rival candidate in Part 3 (35 copies, SC00_07-15) is an underworld version (all carry
# SID_冥府の加護; no copy outside Part 3 does), so in Part 3 RIV calls Merge with mode 0x101. Merge reads only bit 0 of its
# mode (0x6E47D4 / 0x6E4B90 / 0x6E4BB0 / 0x6E4BC4) until w21 is reused at 0x6E4BFC; its class step 0x6E47DC loads the
# record's class and stores it when its rank is not lower. MSITE 0x6E47DC -> stub: bit 8 set -> skip to 0x6E4804 (x8 =
# the unit's own class, as on the game's own 'same class' path), else the original load and back to 0x6E47E0.
MSITE = 0x6e47dc
chk(MSITE, 'ldr x9, [x22, #0x190]'); chk(MSITE + 4, 'cbz x9, #0x6e4804'); chk(0x6e47bc, 'mov w21, w2'); chk(0x6e47d8, 'ldr x8, [x19, #0x190]')
assert MSITE + 0x100 not in recs
# Owner 2026-12-01 (after copies got their unique-class skills): "make sure rival copies are in that same class", Part 3
# too -> RIV now always calls Merge with mode 0x201; bit 9 = always take the record's class (Merge's own path takes it
# only when its rank is not lower, 0x6E47EC-0x6E47F8): store it as Merge does (0x6E47FC / 0x6E4800) and go on at
# 0x6E4804. Bit 8 (keep own class) is no longer used by RIV.
M = [('L', 'M'), 'tst w21,#0x200', 'b.eq {Mk}', 'ldr x9,[x22,#0x190]', 'cbz x9,{Mf}', 'str x9,[x19,#0x190]', 'mov x8,x9',
     ('L', 'Mf'), 'b @0x6e4804',
     ('L', 'Mk'), 'tst w21,#0x100', 'b.eq {Mc}', 'b @0x6e4804', ('L', 'Mc'), 'ldr x9,[x22,#0x190]', 'b @0x6e47e0']
chk(0x6e47fc, 'str x9, [x19, #0x190]'); chk(0x6e4800, 'mov x8, x9')
# Learned-skill pool (owner 2026-12-01: rival Long in SC12_03 showed 3 of his record's 5 equipped abilities): Merge copies
# only the record's skill lists +0x550 and +0x610 (0x6E4B78 / 0x6E4B88), not the learned pool (list object +0x430,
# vector +0x450, the list the equip refill and 0x8535A0 check), so record abilities the unit's own class does not give
# (here SID_FW_逆掌＋, SID_調魂＋) were refused when the equipped list was refilled. The game's full unit copy (0x6C5480-)
# copies +0x430 with the same 0x8538C0(dst list, src list, 1). PSITE 0x6E4B78 (the +0x550 copy) -> stub: in clear-data
# mode (Merge mode bit 0: rival copies, guest mirror, Carry-Over, the game's clear-data join) first copy the record's
# +0x430 pool into the unit, then the original call; the equip refill at 0x6E4BA0 runs after it.
PSITE = 0x6e4b78
chk(PSITE, 'bl #0x8538c0'); chk(0x6e4b4c, 'add x0, x19, #0x550'); chk(0x6e4b50, 'add x1, x22, #0x550'); chk(0x6e4b54, 'mov w2, #1')
chk(0x6c5750, 'add x0, x19, #0x430'); chk(0x6e47c0, 'mov x22, x1')
assert PSITE + 0x100 not in recs
PL = [('L', 'PL'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'tst w21,#1', 'b.eq {PLn}',
      'add x0,x19,#0x430', 'add x1,x22,#0x430', 'mov w2,#1', 'bl @0x8538c0',
      ('L', 'PLn'), 'ldp x0,x1,[sp,#0x10]', 'mov w2,#1', 'ldp x29,x30,[sp],#0x20', 'b @0x8538c0']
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
labels, code = assemble(farify(E + LOOK + BEST + RIV + S1 + S2 + M + PL))
code = dict(code); code[R1] = b(R1, labels['S1'], True); code[R2] = b(R2, labels['S2'], False); code[MSITE] = b(MSITE, labels['M'], False); code[PSITE] = b(PSITE, labels['PL'], True)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); wr(recs)
show(dict(code), labels['riv'], 60)
print('words', len(code), 'records', len(recs))
os.chdir(here)
