"""Owner 2026-12-07 (approved): Buccar's Prestige Duty = damage redirect. Allies within 2 take half damage (effect 25, value 50, the
aura row he already had); Buccar loses the other half after the combat, never below 1 HP; at 1 HP the aura is off.
Traced (main.mem): 0x79AAA0(battle) commits a finished combat once (+0x2C09 bit 1): HP per log entry (0x7A2950), then 0x79A6C0.
Log: entries 0x40 bytes from battle +0xBF8, count +0x2BF8; +2 side, +3 its opponent, +4 type, +8 skill, per side (12 bytes) +0x10 HP,
+0x12 damage, +0x14 damage capped at the HP it had (0x7AB6C0). Types 3 / 4 = a strike, 0x0D = a skill took effect (+2 = its owner).
Sides at battle +0x10 + 0x2F8 * n, unit at +0x28. Aura pass 0x72EB60 (skills with timing 14, unit list +0x6F0); 0x72F500 and
0xEF7240 read the same lists for other callers (not traced further).
Markers 配置確率 (+0x27A): 0xF2 the aura row, 0xF3 the effect row (prestige_data.py).
Patch: 0x79AB1C (after the HP loop) -> D: per side, sum the capped damage of the strikes it received right after its 0xF3 row took
effect; the unit of the same army (army 3 counted as 0, as 0x79A7DC) with the 0xF2 row and HP > 1 loses that much, down to 1 HP (+0x1EE cleared as
0x7A2950 does). 0x72EF68 / 0x72F72C / 0xEF73AC -> an 0xF2 row of a unit with HP <= 1 is not treated as an aura.
Owner 2026-12-07: with Bulwark Stance (bulwark_stance.py, status marker 0xF4) he loses half of that, rounded up.
Base IPS in place, records bak_redirect/written.json. Run any time after the other code scripts."""
import os, sys, json, struct, shutil, subprocess
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_redirect/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from sk import SK
S = SK(R + 'Mods/romfs/GameData/Skill.bin'); assert S.F[130][0] == '配置確率' and S.F[130][3] == 0x27a
N = 'SID_[e]FW_P_守護騎士の務め'
assert {k: S.get(k, 130) for k in S.rows if k and (S.get(k, 130) or 0) & 0xff in (0xF2, 0xF3)} == {N + '[周囲]': S.get(N + '[周囲]', 130), N + '[効果]': S.get(N + '[効果]', 130)}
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
def mc(t):   # llvm-mc encodes every plain instruction
    o = subprocess.run(['llvm-mc', '-triple=aarch64', '-show-encoding'], input=t, capture_output=True, text=True).stdout
    h = re.search(r'encoding: \[([^\]]+)\]', o); assert h, (t, o)
    return int.from_bytes(bytes(int(x, 16) for x in h.group(1).split(',')), 'little')
gapasm.asm = mc
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
HD = 0x79ab1c; AU = {0x72ef68: 27, 0x72f72c: 25, 0xef73ac: 26}
chk(HD, 'mov x0, x19'); chk(HD + 4, 'bl #0x79a6c0'); chk(0x79aad4, 'add x20, x19, #0xbf8'); chk(0x7ab740, 'strh w8, [x22, #0x14]')
chk(0x72ef00, 'ldr x9, [x27, #0x6f8]'); chk(0x72f6d4, 'ldr x9, [x25, #0x6f8]'); chk(0xef7360, 'ldr x8, [x26, #0x6f0]')
for h in AU: chk(h, 'ldrb w11, [x11, #0x73]'); chk(h + 4, 'cmp w11, #0xe')
for h in [HD] + list(AU): assert cover(h) is None, hex(h)
SK_ = ['adrp x17,0x2209000', 'ldr x17,[x17,#0x9f0]', 'ldr x17,[x17,#0x40]']
D = [('L', 'D'), 'mov w9,#0x2c0e', 'ldrb w8,[x19,x9]', 'ubfx w8,w8,#0,#1', 'cbnz w8,{out}', 'ldr w20,[x19,#0x2bf8]', 'cbz w20,{out}',
     'add x21,x19,#0xbf8'] + SK_ + ['mov w7,#0',
     ('L', 'side'), 'mov w6,#0', 'mov w5,#0', 'mov x3,x21', 'mov w4,w20',
     ('L', 'ent'), 'ldrb w8,[x3,#4]', 'ldrb w9,[x3,#2]', 'ldrb w10,[x3,#3]', 'cmp w8,#0xd', 'b.ne {hit}',
     'cmp w9,w7', 'b.ne {nx}', 'ldr w11,[x3,#8]', 'and x11,x11,#0xfff', 'ldr x11,[x17,x11,lsl #3]', 'cbz x11,{nx}', 'ldrb w11,[x11,#0x27a]',
     'cmp w11,#0xf3', 'b.ne {nx}', 'mov w5,#1', 'b {nx}',
     ('L', 'hit'), 'sub w8,w8,#3', 'cmp w8,#2', 'b.hs {nx}', 'cmp w10,w7', 'b.ne {nx}', 'cbz w5,{nx}', 'mov w5,#0', 'mov w11,#0xc',
     'umaddl x12,w7,w11,x3', 'ldrsh w12,[x12,#0x14]', 'cmp w12,#0', 'csel w12,w12,wzr,gt', 'add w6,w6,w12',
     ('L', 'nx'), 'add x3,x3,#0x40', 'sub w4,w4,#1', 'cbnz w4,{ent}', 'cbz w6,{ns}',
     'mov w11,#0x2f8', 'umaddl x12,w7,w11,x19', 'ldr x12,[x12,#0x28]', 'cbz x12,{ns}', 'ldr x13,[x12,#0x1b8]', 'cbz x13,{ns}',
     'ldrb w13,[x13,#0x10]', 'cmp w13,#3', 'csel w13,wzr,w13,eq', 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{ns}', 'ldr x8,[x8,#0x38]', 'cbz x8,{ns}', 'mov w9,#0xfa',
     ('L', 'u'), 'cmp x8,x12', 'b.eq {nu}', 'ldr x10,[x8,#0x188]', 'cbz x10,{nu}', 'ldr x10,[x8,#0x1b8]', 'cbz x10,{nu}', 'ldrb w10,[x10,#0x10]',
     'cmp w10,#3', 'csel w10,wzr,w10,eq', 'cmp w10,w13', 'b.ne {nu}', 'ldrsh w10,[x8,#0x1ec]', 'cmp w10,#2', 'b.lt {nu}',
     'ldr x14,[x8,#0x6f0]', 'ldr x15,[x8,#0x6f8]',
     ('L', 'sl'), 'cmp x14,x15', 'b.hs {nu}', 'ldr w16,[x14],#4', 'and x16,x16,#0xfff', 'ldr x16,[x17,x16,lsl #3]', 'cbz x16,{sl}',
     'ldrb w16,[x16,#0x27a]', 'cmp w16,#0xf2', 'b.ne {sl}',
     # Bulwark Stance (0xF4 status in his list): half of it, rounded up
     'ldr x14,[x8,#0x6f0]', ('L', 'bl'), 'cmp x14,x15', 'b.hs {pay}', 'ldr w16,[x14],#4', 'and x16,x16,#0xfff', 'ldr x16,[x17,x16,lsl #3]',
     'cbz x16,{bl}', 'ldrb w16,[x16,#0x27a]', 'cmp w16,#0xf4', 'b.ne {bl}', 'add w6,w6,#1', 'lsr w6,w6,#1',
     ('L', 'pay'), 'sub w10,w10,w6', 'cmp w10,#1', 'csinc w10,w10,wzr,gt', 'ldrh w11,[x8,#0x1ee]', 'cmp w11,w10', 'b.eq {st}', 'strh wzr,[x8,#0x1ee]',
     ('L', 'st'), 'strh w10,[x8,#0x1ec]', 'b {ns}',
     ('L', 'nu'), 'add x8,x8,#0x8b0', 'sub w9,w9,#1', 'cbnz w9,{u}',
     ('L', 'ns'), 'add w7,w7,#1', 'cmp w7,#4', 'b.ne {side}', ('L', 'out'), 'mov x0,x19', 'b @%#x' % (HD + 4)]
def aura(h, r):
    n = 'A%d' % r
    return [('L', n), 'ldrb w12,[x11,#0x27a]', 'ldrb w11,[x11,#0x73]', 'cmp w12,#0xf2', 'b.ne {%sb}' % n, 'ldrsh w12,[x%d,#0x1ec]' % r,
            'cmp w12,#2', 'b.ge {%sb}' % n, 'mov w11,#0', ('L', n + 'b'), 'b @%#x' % (h + 4)]
items = D + [x for h, r in AU.items() for x in aura(h, r)]
G = fwsw.make_gaps2(gapasm)(0xe00000, 0xeff000)
L, code = G.assemble(items)
code[HD] = b(HD, L['D'], False)
for h, r in AU.items(): code[h] = b(h, L['A%d' % r], False)
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(L[k]) for k in ('D', 'A27', 'A25', 'A26')}, 'words', len(new))
