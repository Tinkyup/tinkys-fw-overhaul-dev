"""Always-on code patch (Mods/exefs), owner 2026-12-01: NG+ "Elite Enemies".
Owner approved: class by level (rank >= 2 / 3 / 4 from Lv 20 / 35 / 45, the game's own thresholds), paths from the game's
generic level lists (weapon-aware), weapon ladder bronze 5 / iron 15 / Da Mina 30 / silver 40 / +1 50 / +2 55 / +3 60;
bosses included; named bosses with their own level list keep their class (their list already promotes them) but get
the weapon ladder; tied to NG+: Boon of Salvation 'Elite Enemies' (Reward kind 63, 因果報酬_レベル_3章以降 /
因果報酬_状態_3章以降, 1000 karma shards, elite_boon.py) bought and ON, AND the clear data holds at least one route clear
(a non-empty roster in slots 1-9 of [[0x220AB10]+0xB0] + n*0xD8 + 0x100).
Where: the unit-from-map-row builder 0x6D7A80 (x20 = row context, [x20] = runtime Dispos row, +0x30 = 軍; enemy = 1):
- 0x6D7C68 'bl 0x6D3200' (unit init; x1 = parameter block: [x1] person, +0x58 level, class = last entry of the list
  at +0x10/+0x18) -> CSTUB: enemy, person without its own level list (+0x130 == 0) and without a roster number
  (+0x30 == 0): weapon type = first weapon among the row's items (+0x70/+0x88/+0xA0/+0xB8/+0xD0; Item 用途 +0x49 == 1,
  first non-zero of 剣..特殊 +0x63..+0x6A); while the class rank (Job +0x31) is below the level's target, step to the
  table's next class (CLASSMAP on the FNV hash of the Job ID at +8; Job looked up in the game's Job table [0x2209A00]).
- the five 'bl 0x6D3F40' (add row item x1, w3 = drop flag) at 0x6D7CF4 / D10 / D2C / D48 / D64 -> WSTUB: enemy, not a
  drop item: follow WEAPMAP from the item while the step's level <= unit level (+0x1F2), then the game's Item table
  [0x22099F8]. Unique and special weapons are not in the table, so they stay.
Tables: elite_tables.py (from Growth.bin / Job.bin / Item.bin). Hash = the game's 0x7AC700 (FNV-1 64; 0 -> -1).
Boss spoils (owner 2026-12-01): in the weapon stub, when the unit's character is a boss (its PID hash is in the table of
the 90 Person rows with SID_撃破対象, p1rec/boss_pids.json, stored 3 per padding gap) and the item is the first weapon
of its map row, the (upgraded) item is added with the drop flag (w3 = 1), unless it is a unique (価値 5).
In place; drops its own earlier records (bak_elite/written.json)."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); sys.path.insert(0, '/home/claude/p1rec')
here = os.getcwd(); os.chdir('/home/claude/p1rec')
sys.argv = ['elite_tables.py']
import elite_tables as T
os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_elite/'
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
CSITE = 0x6d7c68; WSITES = [0x6d7cf4, 0x6d7d10, 0x6d7d2c, 0x6d7d48, 0x6d7d64]
chk(CSITE, 'bl #0x6d3200'); chk(CSITE - 4, 'mov x0, x19'); chk(CSITE - 8, 'mov x1, sp'); chk(0x6d7c40, 'str w9, [sp, #0x58]')
chk(0x6d323c, 'ldur x21, [x8, #-8]'); chk(0x6d3224, 'ldr x8, [x1, #0x18]'); chk(0x6d33c0, 'str x21, [x19, #0x190]')
for a in WSITES: chk(a, 'bl #0x6d3f40')
chk(0x6d7ce0, 'ldr x21, [x20]'); chk(0x6d7ce8, 'ldr x1, [x21, #0x70]'); chk(0x6d7ad8, 'ldrb w11, [x8, #0x30]')
for a in [CSITE] + WSITES: assert a + 0x100 not in recs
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
       'b.hs': 'b.lo', 'b.hi': 'b.ls', 'b.ls': 'b.hi'}
q = [0]
def farify(items):
    far = []
    for it in items:
        if isinstance(it, str) and it.split()[0] in INV and '{' in it:
            op, rest = it.split(' ', 1); tgt = rest[rest.index('{'):]; head = rest[:rest.index('{')]
            far += [('PAIR', '%s %s{s%d}' % (INV[op], head, q[0]), 'b ' + tgt), ('L', 's%d' % q[0])]; q[0] += 1
        else: far.append(it)
    return far
WT = T.WT
LV, ST = fnv('因果報酬_レベル_3章以降'), fnv('因果報酬_状態_3章以降')
E = [('L', 'E'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Eno}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Eno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Eno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Ecd}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Eno}',
     ('L', 'Ecd'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{Eno}', 'mov w15,#1',
     ('L', 'Ecl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {Eyes}',
     'add w15,w15,#1', 'cmp w15,#9', 'b.ls {Ecl}',
     ('L', 'Eno'), 'mov w0,#0', 'b {Eout}', ('L', 'Eyes'), 'mov w0,#1', ('L', 'Eout'), 'ldp x29,x30,[sp],#0x20', 'ret']
LOOK = [('L', 'LOOK'), 'ldr x10,[x0]', 'cbz x10,{Lnone}', 'ldr x9,[x10,#0x60]', 'cbz x9,{Lnone}', 'ldr x12,[x10,#0x58]',
        'sub x11,x9,#1', 'tst x9,x11', 'b.ne {Lm1}', 'and x8,x1,x11', 'b {Lh1}', ('L', 'Lm1'), 'udiv x8,x1,x9', 'msub x8,x8,x9,x1',
        ('L', 'Lh1'), 'ldr x13,[x12,x8,lsl #3]', 'cbz x13,{Lnone}', 'ldr x13,[x13]',
        ('L', 'Llp'), 'cbz x13,{Lnone}', 'ldr x14,[x13,#0x10]', 'cmp x14,x1', 'b.eq {Lfound}', 'ldr x14,[x13,#8]',
        'tst x9,x11', 'b.ne {Lm2}', 'and x14,x14,x11', 'b {Lh2}', ('L', 'Lm2'), 'udiv x15,x14,x9', 'msub x14,x15,x9,x14',
        ('L', 'Lh2'), 'cmp x14,x8', 'b.ne {Lnone}', 'ldr x13,[x13]', 'b {Llp}',
        ('L', 'Lfound'), 'ldr x0,[x13,#0x18]', 'ret', ('L', 'Lnone'), 'mov x0,#0', 'ret']
# class overrides: the 7 approved paths that differ from Job.bin 上級職 (everything else follows the runtime 上級職 link
# at Job +0x50 with the same checks as elite_tables.ok_step: rank up, rank < 5, no mount change, weapon usable)
OVR = {kk: vv for kk, vv in T.PATH.items() if T.JOB.get(kk[0], {}).get('上級職') != vv}
CM = [('L', 'CM')]
for i, ((sa, w), sb) in enumerate(sorted(OVR.items())):
    CM += mov64(9, fnv(sa)) + ['cmp x0,x9', 'b.ne {CMn%d}' % i, 'cmp w1,#%d' % WT.index(w), 'b.ne {CMn%d}' % i] + mov64(0, fnv(sb)) + ['ret', ('L', 'CMn%d' % i)]
CM += ['mov x0,#0', 'ret']
# weapon steps as data: one entry per padding gap: src hash (2 words), dst hash (2), level, offset to the next entry, 0
WM = [('L', 'WM'), ('ADR', 'x10', 'WMDATA'),
      ('L', 'WMl'), 'ldr w11,[x10]', 'ldr w12,[x10,#4]', 'orr x11,x11,x12,lsl #32', 'cmp x11,x0', 'b.eq {WMh}',
      'ldrsw x12,[x10,#20]', 'cbz x12,{WMz}', 'add x10,x10,x12', 'b {WMl}',
      ('L', 'WMh'), 'ldr w11,[x10,#8]', 'ldr w12,[x10,#12]', 'orr x0,x11,x12,lsl #32', 'ldr w1,[x10,#16]', 'ret',
      ('L', 'WMz'), 'mov x0,#0', 'ret']
CS = [('L', 'CS'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x19,x21,[sp,#0x20]', 'stp x22,x23,[sp,#0x30]',
      'bl {E}', 'cbz w0,{Cgo}',
      'ldr x8,[x20]', 'cbz x8,{Cgo}', 'ldrb w9,[x8,#0x30]', 'cmp w9,#1', 'b.ne {Cgo}',
      'ldr x1,[sp,#0x18]', 'ldr x9,[x1]', 'cbz x9,{Cgo}', 'ldr x10,[x9,#0x130]', 'cbnz x10,{Cgo}', 'ldrb w10,[x9,#0x30]', 'cbnz w10,{Cgo}',
      'ldr w10,[x1,#0x58]', 'mov w21,#0', 'cmp w10,#20', 'b.lt {Ct}', 'mov w21,#2', 'cmp w10,#35', 'b.lt {Ct}', 'mov w21,#3',
      'cmp w10,#45', 'b.lt {Ct}', 'mov w21,#4', ('L', 'Ct'), 'cbz w21,{Cgo}',
      'mov x13,#0x70',
      ('L', 'Cik'), 'ldr x11,[x8,x13]', 'cbz x11,{Cin}', 'ldrb w12,[x11,#0x49]', 'cmp w12,#1', 'b.ne {Cin}',
      'mov w14,#0', 'add x15,x11,#0x63',
      ('L', 'Ciw'), 'ldrb w12,[x15,x14]', 'cbnz w12,{Cwf}', 'add w14,w14,#1', 'cmp w14,#8', 'b.lo {Ciw}',
      ('L', 'Cin'), 'add x13,x13,#0x18', 'cmp x13,#0xe8', 'b.lo {Cik}', 'b {Cgo}',
      ('L', 'Cwf'), 'mov w22,w14',
      'ldr x1,[sp,#0x18]', 'ldr x9,[x1,#0x18]', 'ldr x10,[x1,#0x10]', 'cmp x9,x10', 'b.eq {Cgo}', 'ldur x19,[x9,#-8]', 'cbz x19,{Cgo}',
      'mov w23,#0',
      ('L', 'Cpl'), 'ldrb w9,[x19,#0x31]', 'cmp w9,w21', 'b.hs {Cpd}', 'ldr x0,[x19,#8]', 'cbz x0,{Cpd}', 'bl @0x7ac700',
      'mov w1,w22', 'bl {CM}', 'cbz x0,{Cup}', 'mov x1,x0', 'adrp x0,0x2209000', 'add x0,x0,#0xa00', 'bl {LOOK}', 'cbnz x0,{Chk}',
      ('L', 'Cup'), 'ldr x0,[x19,#0x50]', 'cbz x0,{Cpd}',
      ('L', 'Chk'), 'ldrb w9,[x19,#0x31]', 'ldrb w10,[x0,#0x31]', 'cmp w10,w9', 'b.ls {Cpd}', 'cmp w10,#5', 'b.hs {Cpd}',
      'ldrb w9,[x19,#0x30]', 'ldrb w10,[x0,#0x30]', 'cmp w9,w10', 'b.eq {Cmv}', 'sub w9,w9,#1', 'cmp w9,#3', 'b.hi {Cpd}',
      'sub w10,w10,#1', 'cmp w10,#3', 'b.hi {Cpd}',
      ('L', 'Cmv'), 'add x9,x0,#0x18e', 'ldrsb w10,[x9,x22]', 'cmp w10,#0', 'b.lt {Cpd}',
      'mov x19,x0', 'add w23,w23,#1', 'cmp w23,#5', 'b.lo {Cpl}',
      ('L', 'Cpd'), 'ldr x1,[sp,#0x18]', 'ldr x9,[x1,#0x18]', 'stur x19,[x9,#-8]',
      ('L', 'Cgo'), 'ldp x0,x1,[sp,#0x10]', 'ldp x19,x21,[sp,#0x20]', 'ldp x22,x23,[sp,#0x30]', 'ldp x29,x30,[sp],#0x60', 'b @0x6d3200']
WS = [('L', 'WS'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x19,x21,[sp,#0x30]',
      'str x1,[sp,#0x40]',
      'cbz x1,{Wgo}', 'cbnz w3,{Wgo}', 'bl {E}', 'cbz w0,{Wgo}',
      'ldr x8,[x20]', 'cbz x8,{Wgo}', 'ldrb w9,[x8,#0x30]', 'cmp w9,#1', 'b.ne {Wgo}',
      'ldr x9,[sp,#0x10]', 'ldrb w21,[x9,#0x1f2]',
      'ldr x9,[sp,#0x18]', 'ldr x0,[x9,#8]', 'cbz x0,{Wgo}', 'bl @0x7ac700', 'mov x19,x0',
      ('L', 'Wl'), 'mov x0,x19', 'bl {WM}', 'cbz x0,{Wd}', 'cmp w1,w21', 'b.hi {Wd}', 'mov x19,x0', 'b {Wl}',
      ('L', 'Wd'), 'ldr x9,[sp,#0x18]', 'ldr x0,[x9,#8]', 'bl @0x7ac700', 'cmp x0,x19', 'b.eq {Wsp}',
      'mov x1,x19', 'adrp x0,0x2209000', 'add x0,x0,#0x9f8', 'bl {LOOK}', 'cbz x0,{Wsp}', 'str x0,[sp,#0x18]',
      # boss spoils (owner 2026-12-01): a boss's first weapon in its map row drops (not a unique, 価値 5)
      ('L', 'Wsp'), 'ldr x8,[x20]', 'mov x13,#0x70',
      ('L', 'Wfk'), 'ldr x11,[x8,x13]', 'cbz x11,{Wfn}', 'ldrb w12,[x11,#0x49]', 'cmp w12,#1', 'b.eq {Wff}',
      ('L', 'Wfn'), 'add x13,x13,#0x18', 'cmp x13,#0xe8', 'b.lo {Wfk}', 'b {Wgo}',
      ('L', 'Wff'), 'ldr x9,[sp,#0x40]', 'cmp x9,x11', 'b.ne {Wgo}',
      'ldr x9,[sp,#0x18]', 'ldrb w10,[x9,#0x54]', 'cmp w10,#5', 'b.eq {Wgo}',
      'ldr x9,[sp,#0x10]', 'ldr x9,[x9,#0x188]', 'cbz x9,{Wgo}', 'ldr x0,[x9,#8]', 'cbz x0,{Wgo}', 'bl @0x7ac700',
      ('ADR', 'x10', 'BOSSDATA'),
      ('L', 'Wbl'), 'mov x12,#0',
      ('L', 'Wbi'), 'ldr w14,[x10,x12]', 'add x15,x12,#4', 'ldr w15,[x10,x15]', 'orr x14,x14,x15,lsl #32', 'cmp x14,x0', 'b.eq {Wboss}',
      'add x12,x12,#8', 'cmp x12,#24', 'b.lo {Wbi}',
      'ldrsw x12,[x10,#24]', 'cbz x12,{Wgo}', 'add x10,x10,x12', 'b {Wbl}',
      ('L', 'Wboss'), 'mov w9,#1', 'str w9,[sp,#0x28]',
      ('L', 'Wgo'), 'ldp x0,x1,[sp,#0x10]', 'ldp x2,x3,[sp,#0x20]', 'ldp x19,x21,[sp,#0x30]', 'ldp x29,x30,[sp],#0x50', 'b @0x6d3f40']
G = Gaps(0x600000, 0x1a00000)
print('gaps available', len(G.G))
def assemble(items, data):
    """like Gaps.assemble; a farified pair (inverse branch + b) always shares one gap; ('ADR', reg, label) = adrp+add;
    data: list of 7-word entries, each placed in its own gap, chained by a relative offset in word 5."""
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
        if isinstance(it, tuple) and it[0] == 'PAIR':
            if k > 3 and k < 6: newgap()
            for t in it[1:]:
                a = slot()
                for p in pend: labels[p] = a
                pend = []; seq.append((a, t))
            continue
        if isinstance(it, tuple) and it[0] == 'ADR':
            if k > 4 and k < 6: newgap()
            for t in ('ADRP', 'ADDLO'):
                a = slot()
                for p in pend: labels[p] = a
                pend = []; seq.append((a, (t, it[1], it[2])))
            continue
        a = slot()
        for p in pend: labels[p] = a
        pend = []; seq.append((a, it))
    if k < 6 and g is not None: pass
    assert not pend
    out = {}
    for lab, entries, li in data:
        dgaps = [G.G[G.i + j] for j in range(len(entries))]; G.i += len(entries)
        labels[lab] = dgaps[0]
        for j, (a, ws) in enumerate(zip(dgaps, entries)):
            ws = list(ws); ws[li] = (dgaps[j + 1] - a) & 0xffffffff if j + 1 < len(dgaps) else 0
            for n, w in enumerate(ws): out[a + 4 * n] = w
    for a, t in seq:
        if isinstance(t, tuple):
            tgt = labels[t[2]]; r = int(t[1][1:])
            out[a] = adrp(a, tgt & ~0xfff, r) if t[0] == 'ADRP' else asm('add x%d,x%d,#%#x' % (r, r, tgt & 0xfff)); continue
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
        out[a] = asm(t)
    for a in out: assert struct.unpack_from('<I', mem, a)[0] == 0, hex(a)
    return labels, out
DATA = []
for a_, (lv, b_) in sorted(T.NEXT.items()):
    hs, hd = fnv(a_), fnv(b_)
    DATA.append([hs & 0xffffffff, hs >> 32, hd & 0xffffffff, hd >> 32, lv, 0, 0])
BOSS = [fnv(p_) for p_ in json.load(open('/home/claude/p1rec/boss_pids.json'))]
BD = []
for k_ in range(0, len(BOSS), 3):
    trio = BOSS[k_:k_ + 3] + [0] * (3 - len(BOSS[k_:k_ + 3]))
    BD.append([v for h in trio for v in (h & 0xffffffff, h >> 32)] + [0])
labels, code = assemble(farify(E + LOOK + CM + WM + CS + WS), [('WMDATA', DATA, 5), ('BOSSDATA', BD, 6)])
code = dict(code)
code[CSITE] = b(CSITE, labels['CS'], True)
for a in WSITES: code[a] = b(a, labels['WS'], True)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
assert not any(a + 0x100 in recs for a in code)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); wr(recs)
show(dict(code), labels['CS'], 40)
print('class overrides', len(OVR), 'weapon steps', len(T.NEXT), 'words', len(code), 'records', len(recs))
os.chdir(here)
