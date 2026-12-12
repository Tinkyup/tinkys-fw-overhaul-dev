"""Owner 2026-12-12 (Channel, black magic path): "next magic attack will be based on mag *2, but also costs 5 times as many
uses". Data from channel.py; this is the uses part.
Traced (main.mem, read only): in a fight the weapon's uses are not taken from the unit's item. The fight simulation 0x7962C0
(it also makes the forecast) keeps the remaining uses on the battle side (+0x68) and lowers them through 0x7A06A0(side, n):
called at 0x797928 (n = [sp+0x6c]), 0x79807C (n = 1 or 0) and 0x79902C (n = 0x6FE8D0 = the combat art's 耐久消費, row +0x112).
0x7A06A0 returns without spending when the weapon kind is < 8 and the side's skill set (+0x208) has the skill at
[0x2219000+0x7A0+0xBC] and not the one at +0x254 (not identified; the test units' free normal attacks fit this), else
remaining = clamp(remaining - n, 0, max). After the fight 0x7A2B44 writes spent = max - side remaining ([log+0x16]) to the item.
Patch: 'sub w20, w11, w1' at 0x7A0768 -> if the side's skill set (+0x208, the copy 0x7A1560 makes of unit +0x6D0) has
SID_[e]FW_集中[効果], n is multiplied by 5 first. Skill word by name 0x849560 (FNV-1a 64), then the same bit test the function
itself uses. Every spend of the fight is multiplied (each hit of a normal attack, and a combat art's cost), and the forecast
shows it. The item kind is not tested (the classes that get Channel fight with magic).
History (Eden 2026-12-12): the first two versions hooked the three callers of 0x6EA500 (0x852A68, 0x7B8544, 0x8BA9F8). A combat
art under Channel still cost its normal 6, and a logging build that multiplied in all three hooks without any test also left
it at 6: none of the three is the fight's spend. Those hooks are gone.
Base IPS in place, records bak_channeluses/written.json. Run after the other in-place code scripts, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_channeluses/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x7a0768, 'sub w20, w11, w1'), (0x7a0764, 'ldr x0, [x19, #0x40]'), (0x7a076c, 'cbz x0, #0x7a0780'), (0x7a06b8, 'mov x19, x0'),
             (0x7a0714, 'ldr x11, [x19, #0x208]'), (0x7a0710, 'ldr x14, [x19, #0x210]'), (0x7a07cc, 'str w8, [x19, #0x68]'),
             (0x79902c, 'bl #0x7a06a0'), (0x79901c, 'bl #0x6fe8d0'), (0x6fe8dc, 'ldrb w9, [x8, #0x112]'), (0x849560, 'ldr x8, [x1]')):
    chk(a, t)
E_ = 'SID_[e]FW_集中[効果]'
# HK (x19 = battle side, w1 = n, live: x0, x8, x9, x10, w11) -> w1 = 5n if the side's skill set has [効果]; then the replaced sub.
C = [('L', 'HK'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x8,x9,[sp,#0x20]', 'stp x10,x11,[sp,#0x30]'] + mov64(8, fnv(E_)) + [
     'str x8,[sp,#0x40]', 'str wzr,[sp,#0x48]', 'add x0,sp,#0x48', 'add x1,sp,#0x40', 'bl @0x849560', 'ldr w9,[sp,#0x48]', 'and w9,w9,#0x7fff',
     'ldp x0,x1,[sp,#0x10]', 'cbz w9,{out}',
     'ldr x10,[x19,#0x208]', 'ldr x11,[x19,#0x210]', 'sub x11,x11,x10', 'asr x11,x11,#2', 'lsr w12,w9,#5', 'cmp x12,x11', 'b.hs {out}',
     'ldr w12,[x10,w12,uxtw #2]', 'lsr w12,w12,w9', 'and w12,w12,#1', 'cbz w12,{out}', 'add w1,w1,w1,lsl #2',
     ('L', 'out'), 'ldp x8,x9,[sp,#0x20]', 'ldp x10,x11,[sp,#0x30]', 'ldp x29,x30,[sp],#0x60', 'sub w20,w11,w1', 'b @0x7a076c']
G = fwsw.make_gaps2(gapasm)(0x700000, 0x7ff000); labels, code = G.assemble(C)
for a, l in ((0x7a0768, 'HK'),):
    assert cover(a) is None, hex(a); code[a] = b(a, labels[l], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK',)}, 'words', len(code))
