"""Owner 2026-12-09: "Cai protect carriage battle - carriage is too weak in NG+"; choice "option 1" (NG+ only, code) and "make it scale
to 70% player rating in terms of HP and Def/Res".
Reading taken: "player rating" = the army rating army_match_code.py matches enemies to (your deployed units: army list 0, persons with
the roster flag), per stat: carriage max HP = 70% of their average max HP, Def / Res = 70% of their average Def / Res (shown stats with
gear, 0x6DEC50(unit, &i, 1), i = 0 / 6 / 7; Job.bin order HP, Str, Mag, Dex, Spd, Lck, Def, Res). Never below the table's own values
(HP 50, Def 10, Res 10), at most 255 (u8 fields). Gate = Elite Enemies bought and ON and a route clear (power_code.py's gate, as the
other NG+ code).
Where (traced): 0x7D5B60 places a terrain object; for a 種類 10 row with 比率 (+0x3F) 0 it takes HP = TerrainData +0x3E at 0x7D610C and
stores it as max / current HP of the instance (+0xB / +0xC, u8) at 0x7D6124. The instance keeps the TerrainData pointer (+0x30); where
Def / Res (+0x40 / +0x41) are read in combat was not found, so the stub writes them into the TerrainData row itself (heap data, the
same row every carriage uses). The stub replaces 'ldrb w8,[x8,#0x3e]' at 0x7D610C (then 'b 0x7D6120' as before):
- row 名前 (+0x20) == "MTID_SharedCarriage" (TID_乗合馬車, only SC11_03 places it), else plain;
- gate ON and at least one deployed unit: w8 = max(50, 70% avg HP), row Def / Res = max(10, 70% avg); otherwise w8 = row HP and the row
  gets Def 10 / Res 10 back (so a later normal game in the same session sees the vanilla values).
Not known: whether the carriage is placed before or after the battle-prep unit swap (the average is taken when it is placed).
In place; records bak_carriage/written.json."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_carriage/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec', '/home/claude/deploy']; here = os.getcwd(); os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
from fwsw import fnv, mov64
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
SITE = 0x7d610c
chk(SITE, 'ldrb w8, [x8, #0x3e]'); chk(SITE + 4, 'b #0x7d6120'); chk(0x7d60c0, 'ldrb w9, [x8, #0x3f]'); chk(0x7d6124, 'strb w8, [x22, #0xc]')
chk(0x7d6128, 'strb w8, [x22, #0xb]'); chk(0x7d5eb0, 'str x8, [x9, #0x30]')
# the table values the stub falls back to
import lib
TB = lib.TB; K_ = 'TID_乗合馬車'
assert (TB.get(K_, 0), TB.get(K_, 3), TB.get(K_, 8), TB.get(K_, 9), TB.get(K_, 10), TB.get(K_, 11)) == ('MTID_SharedCarriage', 10, 50, 0, 10, 10)
assert [f[3] for f in TB.F[8:12]] == [0x3e, 0x3f, 0x40, 0x41] and TB.F[0][3] == 0x20
assert sum(1 for k in TB.rows if k.startswith('TID_') and TB.get(k, 0) == 'MTID_SharedCarriage') == 1
VHP, VDEF, VRES, PCT = 50, 10, 10, 70
nm = b'MTID_SharedCarriage\0'; W0, W1 = struct.unpack('<QQ', nm[:16]); W2 = struct.unpack('<I', nm[16:20])[0]
LV, ST = fnv('因果報酬_レベル_3章以降'), fnv('因果報酬_状態_3章以降')
E = [('L', 'E'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',   # power_code.py's gate (Elite Enemies bought + ON + route clear)
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Eno}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Eno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Eno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Ecd}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Eno}',
     ('L', 'Ecd'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{Eno}', 'mov w15,#1',
     ('L', 'Ecl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {Eyes}',
     'add w15,w15,#1', 'cmp w15,#9', 'b.ls {Ecl}',
     ('L', 'Eno'), 'mov w0,#0', 'b {Eout}', ('L', 'Eyes'), 'mov w0,#1', ('L', 'Eout'), 'ldp x29,x30,[sp],#0x20', 'ret']
STAT = lambda i: ['mov w8,#%d' % i, 'strb w8,[sp,#0x60]', 'mov x0,x19', 'add x1,sp,#0x60', 'mov w2,#1', 'bl @0x6dec50']
# PV() -> w0 count, w1 HP sum, w2 Def sum, w3 Res sum over army list 0 roster persons (as army_match_code.py's AV)
PV = [('L', 'PV'), 'stp x29,x30,[sp,#-0x80]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
      'mov w20,#0', 'mov w21,#0', 'mov w22,#0', 'mov w23,#0',
      'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{PVd}', 'ldr x8,[x8,#0x38]', 'cbz x8,{PVd}', 'add x8,x8,#0x80,lsl #12', 'ldr x19,[x8,#0x7be0]',
      ('L', 'PVl'), 'cbz x19,{PVd}', 'ldr x8,[x19,#0x188]', 'cbz x8,{PVn}', 'ldrb w8,[x8,#0x31]', 'and w8,w8,#1', 'cbz w8,{PVn}'] + \
     STAT(0) + ['add w21,w21,w0'] + STAT(6) + ['add w22,w22,w0'] + STAT(7) + ['add w23,w23,w0', 'add w20,w20,#1',
      ('L', 'PVn'), 'ldr x19,[x19,#0x1b0]', 'b {PVl}',
      ('L', 'PVd'), 'mov w0,w20', 'mov w1,w21', 'mov w2,w22', 'mov w3,w23',
      'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x29,x30,[sp],#0x80', 'ret']
SV = ['sub sp,sp,#0xb0'] + ['stp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['str x30,[sp,#0x90]']
RS = ['ldp x%d,x%d,[sp,#%#x]' % (r, r + 1, 8 * r) for r in range(0, 18, 2)] + ['ldr x30,[sp,#0x90]', 'add sp,sp,#0xb0']
# scale w<r> (a sum) by 70% / count (w9), floor at v, cap 255 -> w<r>
SC = lambda r, v, n: ['mov w10,#%d' % PCT, 'mul w%d,w%d,w10' % (r, r), 'mov w10,#100', 'mul w10,w10,w9', 'udiv w%d,w%d,w10' % (r, r),
                      'cmp w%d,#%d' % (r, v), 'b.hs {%s}' % n, 'mov w%d,#%d' % (r, v), ('L', n), 'cmp w%d,#0xff' % r, 'b.ls {%s2}' % n,
                      'mov w%d,#0xff' % r, ('L', n + '2')]
S = [('L', 'S')] + SV + [
     'ldr x11,[x8,#0x20]', 'ldrb w12,[x8,#0x3e]', 'str w12,[sp,#0xa0]', 'cbz x11,{So}'] + mov64(13, W0) + ['ldr x14,[x11]', 'cmp x14,x13', 'b.ne {So}'] + \
    mov64(13, W1) + ['ldr x14,[x11,#8]', 'cmp x14,x13', 'b.ne {So}', 'ldr w14,[x11,#16]', 'movz w13,#%#x' % (W2 & 0xffff), 'movk w13,#%#x,lsl #16' % (W2 >> 16),
     'cmp w14,w13', 'b.ne {So}',
     'mov w9,#%d' % VDEF, 'strb w9,[x8,#0x40]', 'mov w9,#%d' % VRES, 'strb w9,[x8,#0x41]',   # vanilla back first
     'bl {E}', 'cbz w0,{So}', 'bl {PV}', 'cbz w0,{So}', 'mov w9,w0'] + SC(1, VHP, 'Sh') + SC(2, VDEF, 'Sd') + SC(3, VRES, 'Sr') + [
     'ldr x8,[sp,#0x40]', 'strb w2,[x8,#0x40]', 'strb w3,[x8,#0x41]', 'str w1,[sp,#0xa0]',
     ('L', 'So'), 'ldr w12,[sp,#0xa0]', 'str x12,[sp,#0x98]'] + RS[:-1] + ['ldr x8,[sp,#0x98]', 'add sp,sp,#0xb0', 'b @0x7d6120']
G = fwsw.make_gaps2(gapasm)(0x800000, 0x8ff000)
labels, code = G.assemble(S + E + PV)
code[SITE] = b(SITE, labels['S'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(labels, open(BK + 'labels.json', 'w'))
print('words', len(code), {k: hex(labels[k]) for k in ('S', 'E', 'PV')})
