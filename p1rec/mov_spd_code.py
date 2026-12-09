"""Owner 2026-12-09: "bake into game code calculation: give mov+1 for every 50 spd".
Traced: the stat getter 0x6DEC50(unit, &id, withBonus) -> 0x6DEF30; Mov is id 10, Spd id 4 (Job.bin order HP, Str, Mag, Dex, Spd, Lck,
Def, Res, Cha, Vision, Mov; the id -> field maps at 0x1FCE4B8 keep 4 and 10 in every mode). 0x6DEF30 builds the value with skills /
multipliers at 0x6DF0A0 ('add w20,w8,w9', only when withBonus is set), then clamps (min table 0x1B71744: 0 for Mov; max 255).
The stub replaces 0x6DF0A0: does the add, and for id 10 adds Spd / 50 (rounded down), Spd = 0x6DEC50(unit, &4, 1) (shown Spd with
gear and skills). x0 / x1 restored from x21 / x22 (the function keeps them there); x30 is dead (restored from the frame at return).
Only when withBonus is set (the shown / used Mov); the raw value (withBonus 0) is unchanged. Applies to every unit (players and enemies).
In place; records bak_movspd/written.json."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_movspd/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec', '/home/claude/deploy']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
SITE = 0x6df0a0
chk(SITE, 'add w20, w8, w9'); chk(SITE + 4, 'ldrb w8, [x1]'); chk(0x6defec, 'mov x21, x0'); chk(0x6deff0, 'mov x22, x1')
chk(0x6df0ac, 'cmp w8, #0xa'); assert cover(SITE) is None
m = open('/home/claude/exefs/main.mem', 'rb').read()
for k in range(4):
    t = struct.unpack_from('<Q', m, 0x1fce4b8 + 8 * k)[0]; assert m[t + 4] == 4 and m[t + 10] == 10
S = [('L', 'S'), 'add w20,w8,w9', 'ldrb w8,[x22]', 'cmp w8,#10', 'b.ne {So}',
     'sub sp,sp,#0x10', 'mov w8,#4', 'strb w8,[sp]', 'mov x0,x21', 'mov x1,sp', 'mov w2,#1', 'bl @0x6dec50', 'add sp,sp,#0x10',
     'mov w9,#50', 'udiv w9,w0,w9', 'add w20,w20,w9', 'mov x0,x21', 'mov x1,x22',
     ('L', 'So'), 'b @%#x' % (SITE + 4)]
G = fwsw.make_gaps2(gapasm)(0x900000, 0x9ff000)
labels, code = G.assemble(S)
code[SITE] = b(SITE, labels['S'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump(labels, open(BK + 'labels.json', 'w'))
print('words', len(code), hex(labels['S']))
