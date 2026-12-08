"""Owner 2026-12-08: Twin Tomes "make it enable black/white magic uses even on classes that disallow one" (approved: only while the ability
is active, i.e. in Caladrius and The Cavalier; in practice Nydine's black magic in The Cavalier, 黒魔 -1). Data: class_pairs.py.
Traced (main.mem): a class allows a weapon kind (0 sword .. 5 black, 6 white) when Job +0x18E + kind is >= 0.
Subroutine H(person x16, job x17) -> w16: the person's own skills ([[person+0x18]+0x20..0x28]) hold a row with +0x27A == 0xEE
(SID_[e]FW_ucls_ヌディーヌ) and the job's skill bits have that row's first 必要スキル (the Caladrius / Cavalier marker, the same test
as class_abil_patch.py). It needs no rebuilt skill list, so it also holds in class previews. Keeps every register but x16 / x17.
Each read below -> thunk: the class value; if it is negative and the kind is 5 or 6 and H says yes -> 0 (usable, no class bonus, the
value The Cavalier has for white magic).
  6EA74C / 6EAAC4  can equip / can use an item          143B0C4 / 143BCE4  weapon shown in hand (else the class's own weapon)
  15A77AC / 7830 / 78C0  item lists                     15B398C / 3A00, 15E02D0 / 2E4 / 418 / 548 / 5CC, 15E2320, 15E3688 / 804, 178B530
  8061C4 / 1023FDC  weapon EXP bonus                     weapon rank panels        95024C  weapon types for hub training
  6C6D8C  unit +0x730 (weapon skills the class can use; combat arts / abilities test it): the bits of SID_黒魔法 and SID_白魔法 are added
          (ids at [0x216B368] +0x14 / +0x18, the array the class loader 0x6789AC uses).
Left alone: 94FF3C (training helper, no person there), 12E6D40 (generic weapon pick), 849CE0 / 15E0BFC (only values above 0 count),
14531C0 (class shown in the training scene).
Records bak_twintomes/written.json. In place; run after the other code scripts, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_twintomes/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/exefs'); sys.path.insert(0, '/home/claude/p1rec'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def ins(a): i = next(md.disasm(bytes(mem[a:a + 4]), a)); return (i.mnemonic + ' ' + i.op_str).strip()
U = lambda r: ['ldr x16,[x%d,#0x188]' % r]            # unit register -> person
IT = ['ldrb w16,[x8,#0x48]']                           # item row in x8 -> kind
K = lambda r: ['and w16,w%d,#0xff' % r]
# site: (D = result register, base register, kind -> w16, person -> x16, job -> x17, done before the load)
T = {0x6ea74c: (8, 8, K(22), U(19), ['mov x17,x0'], []), 0x6eaac4: (9, 9, IT, U(20), ['mov x17,x0'], []),
     0x143bce4: (9, 9, ['ldr x16,[x20,#0x20]', 'ldrb w16,[x16,#0x48]'], ['ldr x16,[x20,#8]'], ['mov x17,x8'], []),
     0x143b0c4: (9, 9, IT, ['ldr x16,[x20,#8]'], ['mov x17,x10'], []),
     0x15a77ac: (9, 9, IT, U(20), ['mov x17,x10'], []), 0x15a7830: (9, 9, IT, U(20), ['mov x17,x10'], []), 0x15a78c0: (9, 9, IT, U(20), ['mov x17,x0'], []),
     0x15b398c: (8, 8, K(20), U(19), ['mov x17,x21'], []), 0x15b3a00: (8, 8, K(20), U(19), ['mov x17,x0'], []),
     0x15e0418: (8, 8, K(20), 'L', ['mov x17,x23'], []), 0x15e02d0: (8, 8, K(20), 'L', ['mov x17,x0'], []), 0x15e02e4: (8, 8, K(20), 'L', ['mov x17,x0'], []),
     0x15e0548: (8, 8, K(20), 'L', [], ['sub x17,x8,x20']), 0x15e05cc: (8, 8, K(20), 'L', ['mov x17,x22'], []),
     0x15e2320: (22, 8, K(19), ['ldr x16,[x20,#0x18]', 'ldr x16,[x16]', 'ldr x16,[x16,#0x188]'], [], ['sub x17,x8,x19']),
     0x15e3688: (8, 8, K(19), U(22), ['mov x17,x0'], []), 0x15e3804: (8, 8, K(19), U(21), ['mov x17,x0'], []), 0x178b530: (8, 8, K(21), U(26), ['mov x17,x0'], []),
     0x8061c4: (8, 8, ['ldrb w16,[x19]'], U(20), ['mov x17,x0'], []), 0x1023fdc: (8, 8, ['ldrb w16,[x19]'], U(21), ['mov x17,x20'], []),
     0x95024c: (8, 8, K(23), ['ldr x16,[x0,#8]', 'ldr x16,[x16,#0x188]'], ['ldr x17,[x0,#0x10]'], [])}
HK = 0x6c6d8c
for s, t in T.items():
    assert ins(s) == ('ldrsb w8, [x8]' if s == 0x15e02e4 else 'ldrsb w%d, [x%d, #0x18e]' % t[:2]), (hex(s), ins(s)); assert cover(s) is None, hex(s)
assert ins(HK) == 'ldr x8, [x19, #0x1b8]' and cover(HK) is None
items = [('L', 'H'), 'stp x8,x9,[sp,#-0x30]!', 'stp x10,x11,[sp,#0x10]', 'stp x12,x13,[sp,#0x20]',
         'cbz x16,{n}', 'cbz x17,{n}', 'ldr x16,[x16,#0x18]', 'cbz x16,{n}', 'ldr x17,[x17,#0x18]', 'cbz x17,{n}',
         'ldp x8,x9,[x16,#0x20]', 'adrp x11,0x216a000', 'ldr x11,[x11,#0x8c0]', 'ldr x11,[x11]', 'ldr x11,[x11,#0x40]',
         ('L', 'lp'), 'cmp x8,x9', 'b.hs {n}', 'ldr w12,[x8],#4', 'and x12,x12,#0x7fff', 'ldr x13,[x11,x12,lsl #3]', 'cbz x13,{lp}',
         'ldrb w12,[x13,#0x27a]', 'cmp w12,#0xee', 'b.ne {lp}',
         'ldr x13,[x13,#0x18]', 'cbz x13,{n}', 'ldr x10,[x13,#0x320]', 'ldr x12,[x13,#0x328]', 'cmp x10,x12', 'b.eq {n}',
         'ldr x10,[x10,#0x20]', 'cbz x10,{n}', 'ldr w10,[x10]', 'and w10,w10,#0x7fff',
         'ldp x8,x9,[x17]', 'lsr w12,w10,#5', 'sub x9,x9,x8', 'cmp x12,x9,asr #2', 'b.hs {n}', 'ldr w8,[x8,x12,lsl #2]', 'lsr w8,w8,w10', 'and w16,w8,#1', 'b {o}',
         ('L', 'n'), 'mov w16,#0', ('L', 'o'), 'ldp x12,x13,[sp,#0x20]', 'ldp x10,x11,[sp,#0x10]', 'ldp x8,x9,[sp],#0x30', 'ret',
         # usable-weapon set of the unit (x19 unit, x22 person, x23 job)
         ('L', 'W'), 'str x30,[sp,#-0x10]!', 'mov x16,x22', 'mov x17,x23', 'bl {H}', 'ldr x30,[sp],#0x10', 'cbz w16,{wd}',
         'adrp x8,0x216b000', 'ldr x8,[x8,#0x368]', 'ldr w9,[x8,#0x14]', 'ldr w10,[x8,#0x18]', 'str x30,[sp,#-0x10]!', 'bl {SB}', 'mov w9,w10', 'bl {SB}', 'ldr x30,[sp],#0x10',
         ('L', 'wd'), 'ldr x8,[x19,#0x1b8]', 'ret',
         ('L', 'SB'), 'and w9,w9,#0x7fff', 'lsr w11,w9,#5', 'ldr x16,[x19,#0x730]', 'ldr x17,[x19,#0x738]', 'sub x17,x17,x16', 'cmp x11,x17,asr #2', 'b.hs {sx}',
         'ldr w17,[x16,x11,lsl #2]', 'mov w12,#1', 'lsl w12,w12,w9', 'orr w17,w17,w12', 'str w17,[x16,x11,lsl #2]', ('L', 'sx'), 'ret']
for s, (d, b_, kind, per, job, pre) in T.items():
    n = 'T%x' % s; r = '{r%s}' % n
    if per == 'L': per = ['ldr x16,[x19,#8]', 'cbz x16,' + r, 'ldr x16,[x16,#0x188]']
    items += [('L', n)] + pre + ['ldrsb w8,[x8]' if s == 0x15e02e4 else 'ldrsb w%d,[x%d,#0x18e]' % (d, b_), 'lsr w16,w%d,#31' % d, 'cbz w16,' + r] + kind + \
             ['sub w16,w16,#5', 'cmp w16,#1', 'b.hi ' + r] + per + job + ['str x30,[sp,#-0x10]!', 'bl {H}', 'ldr x30,[sp],#0x10', 'cbz w16,' + r, 'mov w%d,#0' % d, ('L', 'r' + n), 'ret']
for lo in range(0x900000, 0x1900000, 0x100000):   # one 1 MB window (conditional branches)
    G = fwsw.make_gaps2(gapasm)(lo, lo + 0xff000)
    if sum(G.cap[g] - 1 for g in G.G) > sum(isinstance(i, str) for i in items) + 10: break
else: sys.exit('no window with enough gaps')
L, code = G.assemble(items)
for s in T: code[s] = b(s, L['T%x' % s], True)
code[HK] = b(HK, L['W'], True)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
json.dump(L, open(BK + 'labels.json', 'w'))
print('window', hex(lo), 'words', len(new), 'H', hex(L['H']), 'W', hex(L['W']))
if '-v' in sys.argv:
    for a in sorted(code): i = next(md.disasm(struct.pack('<I', code[a]), a)); print('  %08x %s %s' % (a, i.mnemonic, i.op_str))
