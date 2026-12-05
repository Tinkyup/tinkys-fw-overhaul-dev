"""Credna's temple audience (owner 2026-12-05: "make him be on the throne and create audience function on his god day").
The audience code knows four gods (index 0 Jurah, 1 Mars, 2 Smyrnos, 3 Kalla):
- 0xFD93F0 temple name -> (1<<32)|index, inline compares (15-byte names; 21-byte スミルノス神殿); anything else -> 0.
- 0xFD99A0 audience day: weekday 0 (Sunday) any god, else Jurah 4 / Mars 2 / Smyrnos 3 / Kalla 5; others -> no.
- three 4-entry pointer tables (relocated at load, so they cannot be copied): 0x203A848 拠点_謁見段階_<god> (progress
  variable), 0x203A868 Jun/Mar/Smi/Car (MID_LGV_Audience_Talk1/Talk2/Topic1 code), 0x203A888 謁見日<god> (hub row label);
  11 loads, each `cmp wI,#3 ; b.hi DEFAULT ; adrp/add/ldr xD,[table] ; b NEXT`.
Patch (always on, Mods/exefs IPS, in place; drops its own earlier records, bak_crednaaud/written.json):
- 0xFD940C `cmp x8,#0xf` -> b T: T redoes it (15 -> back to 0xFD9414); an 18-byte name equal to クレール神殿 returns
  (1<<32)|4; anything else -> the original "no match" exit 0xFD9514.
- 0xFD9B34 `cmp w0,#3` (only 3 or 4 reach it) -> b T: 3 -> back to the Kalla check 0xFD9B3C; 4 -> yes on weekday 6
  (Saturday). Sunday is handled before (weekday 0 returns yes for every index).
- the 11 table loads: the out-of-range path (DEFAULT, `adrp xD,0x1AD8000 ; add xD,#0x517` = "") is only reached for
  index > 3, which is now always 4; it loads the Credna string instead (PC-relative, strings in free gaps). Checked per
  site: only that b.hi branches to DEFAULT, nothing to DEFAULT+4, and DEFAULT follows an unconditional branch.
  Strings: 謁見段階_クレール (the progress variable; 26 bytes, gaps are 28), Cla, 謁見日クレール.
- Variable.bin: 謁見段階_クレール, a copy of 拠点_謁見段階_カーラ (最大値 6), inserted after 拠点_謁見利用ハッシュ値 with the free
  number 936 (935 -> 937). Backup p1rec/bak_crednaaud/Variable.bin.
- 拠点_謁見利用ハッシュ値 is a bit set (1 << index): bit 4 fits. 0x101A448 (another caller of 0xFD93F0) only tests index 2.
Order: in-place code script; re-run after any script that rebuilds the base IPS from an older backup."""
import os, sys, struct, json, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def dis1(a): i = next(md.disasm(bytes(mem[a:a + 4]), a)); return i.mnemonic, i.op_str
def chk(a, t): assert ' '.join(dis1(a)) == t, (hex(a), dis1(a), t)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_crednaaud/'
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
G = Gaps(0x600000, 0x1a00000)
code = {}
def put_str(t):
    b_ = t.encode() + b'\0'; assert len(b_) <= 28, (t, len(b_))
    g = G.G[G.i]; G.i += 1
    b_ += b'\0' * (-len(b_) % 4)
    for k in range(0, len(b_), 4):
        assert struct.unpack_from('<I', mem, g + k)[0] == 0; code[g + k] = struct.unpack_from('<I', b_, k)[0]
    return g
STR = {0x848: put_str('謁見段階_クレール'), 0x868: put_str('Cla'), 0x888: put_str('謁見日クレール')}
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
def tramp(items):
    labels, c = G.assemble([('L', 'entry')] + items); code.update(c); return labels['entry']
# 1. temple name -> index 4: 0xFD940C `cmp x8,#0xf` -> b T (T redoes it)
chk(0xFD9404, 'cmp x8, #0x15'); chk(0xFD940C, 'cmp x8, #0xf'); chk(0xFD9410, 'b.ne #0xfd9514'); chk(0xFD9514, 'mov x0, xzr')
nm = 'クレール神殿'.encode(); assert len(nm) == 18
c0, c1, c2 = struct.unpack('<QQH', nm)
t_map = tramp(['cmp x8,#0xf', 'b.ne {n18}', 'b @0xfd9414', ('L', 'n18'),
               'cmp x8,#0x12', 'b.ne {no}',
               'ldr x10,[x0,#0x10]', 'tst w9,#1', 'csinc x9,x10,x0,ne',
               'ldr x10,[x9]'] + mov64(11, c0) + ['cmp x10,x11', 'b.ne {no}',
               'ldr x10,[x9,#8]'] + mov64(11, c1) + ['cmp x10,x11', 'b.ne {no}',
               'ldrh w10,[x9,#16]', 'movz x11,#%#x' % c2, 'cmp x10,x11', 'b.ne {no}',
               'movz x0,#0x4', 'movk x0,#0x1,lsl #32', 'ret', ('L', 'no'), 'b @0xfd9514'])
code[0xFD940C] = b(0xFD940C, t_map)
# 2. audience day: 0xFD9B34 `cmp w0,#3` (w0 is 3 or 4 here) -> b T: 3 -> back to the Kalla check; 4 -> Saturday (6)
chk(0xFD9B2C, 'cmp w0, #2'); chk(0xFD9B34, 'cmp w0, #3'); chk(0xFD9B38, 'b.ne #0xfd9b60'); chk(0xFD9B3C, 'cmp w8, #5'); chk(0xFD9B44, 'mov w0, #1'); chk(0xFD9B60, 'mov w0, wzr')
t_day = tramp(['cmp w0,#3', 'b.eq {k}', 'cmp w8,#6', 'b.ne {no}', 'b @0xfd9b44', ('L', 'no'), 'b @0xfd9b60', ('L', 'k'), 'b @0xfd9b3c'])
code[0xFD9B34] = b(0xFD9B34, t_day)
# 3. the 11 table loads: the out-of-range path (index > 3, now only 4) loads the Credna string instead of ""
SITES = [0xFD95EC, 0xFD9BB8, 0xFD9D3C, 0xFD9FC8, 0xFDA16C, 0xFDA448, 0xFDA690, 0xFDAC80, 0xFDAF38, 0xFDB21C, 0xFDB520]
ALL = list(md.disasm(bytes(mem[0xFD9000:0xFDB800]), 0xFD9000))
targets = {}
for ins in ALL:
    if ins.mnemonic in ('b', 'bl') or ins.mnemonic.startswith('b.') or ins.mnemonic in ('cbz', 'cbnz', 'tbz', 'tbnz'):
        t_ = int(ins.op_str.split('#')[-1], 16); targets.setdefault(t_, []).append(ins.address)
done = []
for a in SITES:
    m0, o0 = dis1(a); m1, o1 = dis1(a + 4); m2, o2 = dis1(a + 8); m3, o3 = dis1(a + 12); m4, o4 = dis1(a + 16); m5, o5 = dis1(a + 20)
    assert m0 == 'cmp' and o0.endswith(', #3'), (hex(a), m0, o0)
    assert m1 == 'b.hi'; dflt = int(o1[1:], 16)
    assert m2 == 'adrp' and o2.endswith('#0x203a000'); assert m3 == 'add'; tab = int(o3.split('#')[-1], 16); assert tab in STR
    assert m4 == 'ldr'; xd = o4.split(',')[0]; assert m5 == 'b'; nxt = int(o5[1:], 16)
    chk(dflt, 'adrp %s, #0x1ad8000' % xd); chk(dflt + 4, 'add %s, %s, #0x517' % (xd, xd))
    assert targets.get(dflt) == [a + 4], (hex(dflt), [hex(x) for x in targets.get(dflt, [])])   # only the b.hi jumps here
    assert dflt + 4 not in targets
    assert dis1(dflt - 4)[0] in ('b', 'ret', 'retab'), (hex(dflt), dis1(dflt - 4))             # no fall-through into it
    s_ = STR[tab]
    code[dflt] = adrp(dflt, s_ & ~0xfff, int(xd[1:])); code[dflt + 4] = asm('add %s,%s,#%#x' % (xd, xd, s_ & 0xfff))
    done.append((hex(a), o0.split(',')[0], xd, hex(tab), hex(dflt), hex(nxt)))
for d in done: print('site', d)
for a in code: assert a + 0x100 not in recs, hex(a)
for a, w in code.items(): recs[a + 0x100] = struct.pack('<I', w)
wr(recs); json.dump(sorted(a + 0x100 for a in code), open(WR, 'w'))
print('records', len(code), 'strings at', {hex(k): hex(v) for k, v in STR.items()})
print('-- temple check'); show(code, 0xFD940C, 45)
print('-- day check'); show(code, 0xFD9B34, 12)
print('-- site 1 default'); show(code, 0xFD9604, 3)
# 4. Variable.bin
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell
from transplant import Merger
VP = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Variable.bin'; VB = BK + 'Variable.bin'
if not os.path.exists(VB): shutil.copy(VP, VB)
K = IsFile(open(VB, 'rb').read()); Sc = Schema(K); i = Sc.inst[0]; t = Sc.types[i['type']]; rs = t['rs']; F = t['fields']
names = [cell(K, i['rows'] + rs * r, F[0]) for r in range(i['count'])]
assert '謁見段階_クレール' not in names
an = names.index('拠点_謁見利用ハッシュ値'); tm = names.index('拠点_謁見段階_カーラ'); assert tm < an
num = lambda K_, i_, r: struct.unpack_from('<H', K_.data, i_['rows'] + rs * r + 0x16)[0]
a_num, n_num = num(K, i, an), num(K, i, an + 1); assert (a_num, n_num) == (935, 937), (a_num, n_num)
Merger(K, K).insert_rows(i['name'], None, [i['rows'] + rs * tm], rs, at_index=an + 1)
Sc = Schema(K); i = Sc.inst[0]; o = i['rows'] + rs * (an + 1)
assert cell(K, o, F[0]) == '拠点_謁見段階_カーラ'
K.set_ptr(o + F[0][3], ('s', '謁見段階_クレール')); struct.pack_into('<H', K.data, o + 0x16, 936)
open(VP, 'wb').write(K.encode())
K2 = IsFile(open(VP, 'rb').read()); S2 = Schema(K2); i2 = S2.inst[0]
r2 = [[cell(K2, i2['rows'] + rs * r, f) for f in F] for r in range(i2['count'])]
K0 = IsFile(open(VB, 'rb').read()); S0 = Schema(K0); i0 = S0.inst[0]
r0 = [[cell(K0, i0['rows'] + rs * r, f) for f in F] for r in range(i0['count'])]
assert r2[:an + 1] == r0[:an + 1] and r2[an + 2:] == r0[an + 1:] and r2[an + 1] == ['謁見段階_クレール'] + r0[tm][1:]
nums = [(struct.unpack_from('<H', K2.data, i2['rows'] + rs * r + 0x10)[0], num(K2, i2, r)) for r in range(i2['count'])]
assert [x[0] for x in nums] == list(range(i2['count'])) and [x[1] for x in nums] == sorted(x[1] for x in nums) and len({x[1] for x in nums}) == len(nums)
print('Variable.bin:', r2[an + 1], 'number', num(K2, i2, an + 1), 'rows', i0['count'], '->', i2['count'])
