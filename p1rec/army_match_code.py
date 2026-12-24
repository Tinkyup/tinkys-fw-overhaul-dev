"""Owner 2026-12-07: "Redesign power rating - enemy's rating (stats total) should be dynamically matched with deployed army's
average total rating, instead of adding 5 levels for unique weapons etc". Choices: scale stats (levels stay), human enemies
match and level offsets + the Enemy Level Bonus boon add on top, monsters not matched, your stats with gear, gate as before
(Elite Enemies bought and ON + a route clear).
1. power_code.py's bonus is switched off: the 'cbnz w0' after its gate call becomes nop, so every unit goes into the top-10
   average with its plain level.
2. A = average over your deployed units of the shown Str..Res total (0x6DEC50(unit, &i, 1), i = 1..7). Deployed = army list 0
   (the game's own "IsSortie" at 0x1337B34 is army byte == 0), persons with the roster flag (Person +0x31 bit 0), so summons
   and guest copies do not count. Command battles: the type-0 requests (vector 0x2256968, stride 0x58) that name an existing
   unit (+0x4C bit 0), found with the game's 0x6EC820.
3. MA(enemy, A): skipped when the person has the roster flag (it may be your real unit), class rank (+0x31) is 0 (monsters),
   or the unit is morphed / has swapped stats (+0x198 / +0x324). Target = A + (growth total Str..Res) x (own level offset
   相対成長 + boon levels when difficulty byte +0x270 != 0) / 100; a fixed-level person has no own offset. The stats without gear
   (flag 0) HP..Res are all multiplied by the same ratio (kept within 1/4 .. 4) so that Str..Res with gear reaches the target;
   the difference goes into the unit's stat block +0x1D4 (the one Hard's bonus 0x6D8F40 writes, same +-255 clamp). Current HP
   keeps its share of max HP. Nothing is stored: a second run with the same A gives the same stats up to rounding.
4. Where: 0x72923C (phase start, before the jump at 0x729240) on Player Phase of turn 1: every unit of armies 1 and 2 (the two
   Hard's bonus covers); 0x74206C (map row spawned, after elite / rival code) when the turn is >= 1: reinforcements;
   0x1052884 (command battle unit finished, before the game refills its HP), request type 1.
5. Guests (owner 2026-12-08: "guest units are now too underpowered"; choice "Match to your army"): player-side persons without the roster
   flag are raised to A (no level offset, no boon), never lowered: army 0 at 1., rows spawned at 0x74235C while a turn runs, and the
   not-enemy requests of a command battle. Monster classes (summons) and roster persons are skipped as above. Army 3 (AI allies) is not.
6. Monsters (owner 2026-12-08: "Make skirmishes and dungeons match stats too for enemies . You can restore all growths in that case"): enemies whose
   class rank is 0 are matched too, on every map, but only ever raised ([sp+0x54] = 1: Balor's dragon is above A), and not when their own Spd is 0
   (Underworld Pillar: everything would go into Def / Res). Guests of rank 0 (your summons) are still skipped. Previous .before_monsters.py.
   Owner 2026-12-08 ("Match to -30%", taken as monsters only): their target is 70% of A, offsets on top. Previous .before_mon70.py.
7. Owner 2026-12-08 ("make them 80% and make enemies with class 90% (named captains generals and bosses still 100%)"): target = A x 80% for rank 0, 90% for
   the other enemies, 100% for persons with +0x22E = 1 (enemy_named.py) and for guests. Previous .before_pct.py.
8. Owner 2026-12-23 ("Up the percentage to 90%"): rank 0 is 90% as well.
In place; records bak_armymatch/written.json, replaced word replaced.json. Run after power_code.py / eshmel_level_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_armymatch/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR, RP = BK + 'written.json', BK + 'replaced.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
if os.path.exists(RP):
    for a, h in json.load(open(RP)).items(): RECS[int(a)] = bytearray(bytes.fromhex(h))
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
from fwsw import fnv, mov64, el_sub
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0x72923c, 'mov w1, wzr'); chk(0x729240, 'bl #0x84cf60'); chk(0x74206c, 'str x0, [sp, #0x90]'); chk(0x742070, 'mov x20, x28'); chk(0x74235c, 'str x0, [sp, #0x90]'); chk(0x742360, 'mov x20, x28')
chk(0x1052884, 'add x1, sp, #0x10'); chk(0x1052880, 'bl #0x6c99f0'); chk(0x1052888, 'mov w2, #1'); chk(0x10528e4, 'ldrb w8, [x23, #0x4c]')
chk(0x1337b34, 'ldrb w8, [x8, #0x10]'); chk(0x1337b38, 'cmp w8, #0'); chk(0x6defa4, 'ldrsh w11, [x11, #0x1d4]'); chk(0x6d8f58, 'ldp x2, x3, [x0, #0x188]')
chk(0x1051858, 'adrp x1, #0x216d000'); chk(0x1051864, 'ldr x1, [x1, #0x7a0]'); chk(0x1051868, 'bl #0x6ec820'); chk(0xdba6e0, 'add x8, x8, #0x968')
chk(0xdba6ec, 'add x19, x19, #0x58'); chk(0x6d8f64, 'mov w4, #1')
# ---- 1. power bonus off
def word(a):
    k = cover(a); return struct.unpack_from('<I', RECS[k], a + 0x100 - k)[0]
PW = 0xea448c; i = next(md.disasm(struct.pack('<I', word(PW)), PW)); assert (i.mnemonic, i.op_str) == ('cbnz', 'w0, #0xea4494'), (i.mnemonic, i.op_str)
i = next(md.disasm(struct.pack('<I', word(PW - 4)), PW - 4)); assert i.op_str == 'w23, [x20, #0x1f2]'
assert cover(PW) == PW + 0x100 and len(RECS[PW + 0x100]) == 4
json.dump({str(PW + 0x100): bytes(RECS[PW + 0x100]).hex()}, open(RP, 'w')); RECS[PW + 0x100] = bytearray(struct.pack('<I', 0xd503201f))
# ---- subroutines
STAT = lambda u, fl: ['mov x0,%s' % u, 'add x1,sp,#0x60', 'mov w2,#%d' % fl, 'bl @0x6dec50']
LV, ST = fnv('因果報酬_レベル_3章以降'), fnv('因果報酬_状態_3章以降')
E = [('L', 'E'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',   # power_code.py's gate
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{Eno}'] + mov64(9, LV) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Eno}', 'ldr w8,[x0,#0x20]', 'cbz w8,{Eno}',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, ST) + ['str x9,[sp,#0x10]',
     'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{Ecd}', 'ldr w8,[x0,#0x20]', 'cmp w8,#1', 'b.eq {Eno}',
     ('L', 'Ecd'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'cbz x0,{Eno}', 'mov w15,#1',
     ('L', 'Ecl'), 'mov w10,#0xd8', 'umaddl x9,w15,w10,x0', 'ldp x10,x11,[x9,#0x100]', 'cmp x10,x11', 'b.ne {Eyes}',
     'add w15,w15,#1', 'cmp w15,#9', 'b.ls {Ecl}',
     ('L', 'Eno'), 'mov w0,#0', 'b {Eout}', ('L', 'Eyes'), 'mov w0,#1', ('L', 'Eout'), 'ldp x29,x30,[sp],#0x20', 'ret']
PRO = lambda n: [('L', n), 'stp x29,x30,[sp,#-0x80]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
                 'stp x23,x24,[sp,#0x30]', 'stp x25,x26,[sp,#0x40]']
EPI = ['ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x25,x26,[sp,#0x40]', 'ldp x29,x30,[sp],#0x80', 'ret']
# RT(x0 unit) -> w0 = Str..Res with gear
RT = PRO('RT') + ['mov x19,x0', 'mov w20,#0', 'mov w21,#1', ('L', 'RTl'), 'strb w21,[sp,#0x60]'] + STAT('x19', 1) + [
     'add w20,w20,w0', 'add w21,w21,#1', 'cmp w21,#8', 'b.lo {RTl}', 'mov w0,w20'] + EPI
# AV() -> w0 = A from army list 0, 0 = none
AV = PRO('AV') + ['mov w20,#0', 'mov w21,#0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{AVz}', 'ldr x8,[x8,#0x38]', 'cbz x8,{AVz}',
     'add x8,x8,#0x80,lsl #12', 'ldr x19,[x8,#0x7be0]',
     ('L', 'AVl'), 'cbz x19,{AVd}', 'ldr x8,[x19,#0x188]', 'cbz x8,{AVd}', 'ldrb w8,[x8,#0x31]', 'and w8,w8,#1', 'cbz w8,{AVn}',
     'mov x0,x19', 'bl {RT}', 'add w20,w20,w0', 'add w21,w21,#1', ('L', 'AVn'), 'ldr x19,[x19,#0x1b0]', 'b {AVl}',
     ('L', 'AVd'), 'cbz w21,{AVz}', 'udiv w0,w20,w21', 'b {AVo}', ('L', 'AVz'), 'mov w0,#0', ('L', 'AVo')] + EPI
# CV() -> w0 = A from the command battle's party requests, 0 = none
CV = PRO('CV') + ['mov w20,#0', 'mov w21,#0', 'adrp x8,0x2256000', 'ldrb w9,[x8,#0x9f8]', 'and w9,w9,#1', 'cbz w9,{CVz}', 'add x8,x8,#0x968', 'ldp x19,x22,[x8]',
     ('L', 'CVl'), 'cmp x19,x22', 'b.hs {CVd}', 'ldr w8,[x19,#0x40]', 'cbnz w8,{CVn}', 'ldrb w8,[x19,#0x4c]', 'and w8,w8,#1', 'cbz w8,{CVn}',
     'ldr x8,[x19]', 'cbz x8,{CVn}', 'ldrb w9,[x8,#0x31]', 'and w9,w9,#1', 'cbz w9,{CVn}', 'str x8,[sp,#0x68]', 'add x0,sp,#0x68',
     'adrp x1,0x216d000', 'ldr x1,[x1,#0x7a0]', 'bl @0x6ec820', 'cbz x0,{CVn}', 'bl {RT}', 'add w20,w20,w0', 'add w21,w21,#1',
     ('L', 'CVn'), 'add x19,x19,#0x58', 'b {CVl}',
     ('L', 'CVd'), 'cbz w21,{CVz}', 'udiv w0,w20,w21', 'b {CVo}', ('L', 'CVz'), 'mov w0,#0', ('L', 'CVo')] + EPI
# MA(x0 unit, w1 = A, w2 = 1 for a guest: target A without offsets, only ever raised). x19 unit, w20 target, x21 person, w22 loop, w23 offset, w24 N (no gear), w25 G (gear) / growth, w26 old max HP
MA = PRO('MA') + ['str w2,[sp,#0x50]', 'cbz x0,{MAo}', 'cbz w1,{MAo}', 'mov x19,x0', 'mov w20,w1', 'ldr x21,[x19,#0x188]', 'cbz x21,{MAo}',
     'ldrb w8,[x21,#0x31]', 'and w8,w8,#1', 'cbnz w8,{MAo}', 'ldr x8,[x19,#0x190]', 'cbz x8,{MAo}', 'ldrb w8,[x8,#0x31]', 'cbnz w8,{MAj}', 'cbnz w2,{MAo}',
     ('L', 'MAj'), 'cmp w8,#0', 'cset w8,eq', 'str w8,[sp,#0x54]', 'cbnz w2,{MAr}', 'ldrh w9,[x21,#0x22e]', 'cbnz w9,{MAr}', 'mov w9,#90', 'mov w10,#90', 'cmp w8,#0', 'csel w9,w9,w10,ne', 'mul w20,w20,w9', 'mov w9,#100', 'udiv w20,w20,w9', ('L', 'MAr'),
     'ldr x8,[x19,#0x198]', 'cbnz x8,{MAo}', 'ldrb w8,[x19,#0x324]', 'cbnz w8,{MAo}',
     # level offset
     'ldr w8,[sp,#0x50]', 'cbnz w8,{MAs}', 'mov w23,#0', 'ldrb w8,[x21,#0x1ba]', 'cbnz w8,{MAb}', 'ldrsb w23,[x21,#0x1bb]',
     ('L', 'MAb'), 'ldrb w8,[x19,#0x270]', 'cbz w8,{MAg}', 'bl {ELV}', 'add w23,w23,w16',
     ('L', 'MAg'), 'cbz w23,{MAs}', 'mov w25,#0', 'mov w22,#1',
     ('L', 'MAgl'), 'strb w22,[sp,#0x60]', 'mov x0,x19', 'add x1,sp,#0x60', 'ldp x2,x3,[x19,#0x188]', 'mov w4,#1', 'bl @0x6d77c0',
     'add w25,w25,w0', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {MAgl}',
     'mul w8,w25,w23', 'mov w9,#100', 'sdiv w8,w8,w9', 'add w20,w20,w8',
     # stats now
     ('L', 'MAs'), 'strb wzr,[sp,#0x60]'] + STAT('x19', 1) + ['mov w26,w0', 'strb wzr,[sp,#0x60]'] + STAT('x19', 0) + ['strh w0,[sp,#0x68]',
     'mov w24,#0', 'mov w25,#0', 'mov w22,#1',
     ('L', 'MAl'), 'strb w22,[sp,#0x60]'] + STAT('x19', 0) + ['add w24,w24,w0', 'add x8,sp,#0x68', 'strh w0,[x8,w22,uxtw #1]',
     'strb w22,[sp,#0x60]'] + STAT('x19', 1) + ['add w25,w25,w0', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {MAl}',
     'cbz w24,{MAo}', 'ldr w8,[sp,#0x54]', 'cbz w8,{MAp}', 'ldrh w8,[sp,#0x70]', 'cbz w8,{MAo}', ('L', 'MAp'),
     # own total wanted = target - gear part, within N/4 .. 4N
     'sub w8,w25,w24', 'sub w20,w20,w8', 'ldp w9,w8,[sp,#0x50]', 'orr w9,w9,w8', 'cbz w9,{MAk}', 'cmp w20,w24', 'b.le {MAo}', ('L', 'MAk'), 'lsr w9,w24,#2', 'add w9,w9,#1', 'cmp w20,w9', 'csel w20,w9,w20,lt',
     'lsl w9,w24,#2', 'cmp w20,w9', 'csel w20,w9,w20,gt', 'mov w22,#0',
     ('L', 'MAw'), 'add x8,sp,#0x68', 'ldrh w9,[x8,w22,uxtw #1]', 'mul w10,w9,w20', 'add w10,w10,w24,lsr #1', 'udiv w10,w10,w24', 'sub w10,w10,w9',
     'add x8,x19,w22,uxtw #1', 'ldrsh w9,[x8,#0x1d4]', 'add w10,w10,w9', 'mov w9,#0xff', 'cmp w10,w9', 'csel w10,w9,w10,gt',
     'neg w9,w9', 'cmp w10,w9', 'csel w10,w9,w10,lt', 'strh w10,[x8,#0x1d4]', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {MAw}',
     # current HP keeps its share
     'strb wzr,[sp,#0x60]'] + STAT('x19', 1) + ['ldrsh w8,[x19,#0x1ec]', 'cmp w8,#0', 'b.le {MAo}', 'cmp w26,#0', 'b.le {MAo}',
     'mul w8,w8,w0', 'udiv w8,w8,w26', 'cmp w8,#1', 'csinc w8,w8,wzr,hi', 'strh w8,[x19,#0x1ec]',
     ('L', 'MAo')] + EPI
# S1: phase start (x0 = proc). Player Phase of turn 1
S1 = PRO('S1') + ['str x0,[sp,#0x70]', 'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{S1o}', 'ldrb w9,[x8,#0x18]', 'cbnz w9,{S1o}',
     'ldrh w9,[x8,#0x1a]', 'cmp w9,#1', 'b.ne {S1o}', 'bl {E}', 'cbz w0,{S1o}', 'bl {AV}', 'cbz w0,{S1o}', 'mov w20,w0',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'ldr x8,[x8,#0x38]', 'add x21,x8,#0x80,lsl #12', 'ldr x19,[x21,#0x7bf8]', 'mov w22,#1',
     ('L', 'S1l'), 'cbz x19,{S1n}', 'mov x0,x19', 'mov w1,w20', 'mov w2,#0', 'bl {MA}', 'ldr x19,[x19,#0x1b0]', 'b {S1l}',
     ('L', 'S1n'), 'cbz w22,{S1g}', 'mov w22,#0', 'ldr x19,[x21,#0x7c10]', 'b {S1l}',
     ('L', 'S1g'), 'ldr x19,[x21,#0x7be0]',   # army 0: guests (MA skips the roster persons)
     ('L', 'S1h'), 'cbz x19,{S1o}', 'mov x0,x19', 'mov w1,w20', 'mov w2,#1', 'bl {MA}', 'ldr x19,[x19,#0x1b0]', 'b {S1h}',
     ('L', 'S1o'), 'ldr x0,[sp,#0x70]'] + EPI[:-1] + ['mov w1,wzr', 'b @0x729240']
# S2: map row spawned (x0 = unit or 0, must survive). Only while a map turn runs, armies 1 / 2
S2 = PRO('S2') + ['str x0,[sp,#0x70]', 'cbz x0,{S2o}', 'mov x19,x0', 'ldr x8,[x19,#0x1b8]', 'cbz x8,{S2o}', 'ldrb w8,[x8,#0x10]', 'sub w8,w8,#1',
     'cmp w8,#1', 'b.hi {S2o}', 'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{S2o}', 'ldrh w9,[x8,#0x1a]', 'cbz w9,{S2o}',
     'bl {E}', 'cbz w0,{S2o}', 'bl {AV}', 'mov w1,w0', 'mov x0,x19', 'mov w2,#0', 'bl {MA}',
     ('L', 'S2o'), 'ldr x0,[sp,#0x70]'] + EPI[:-1] + ['str x0,[sp,#0x90]', 'b @0x742070']
# S4: player-side map row spawned (a guest; the mirror of your own unit is already applied). Only while a map turn runs
S4 = PRO('S4') + ['str x0,[sp,#0x70]', 'cbz x0,{S4o}', 'mov x19,x0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{S4o}', 'ldrh w9,[x8,#0x1a]',
     'cbz w9,{S4o}', 'bl {E}', 'cbz w0,{S4o}', 'bl {AV}', 'mov w1,w0', 'mov x0,x19', 'mov w2,#1', 'bl {MA}',
     ('L', 'S4o'), 'ldr x0,[sp,#0x70]'] + EPI[:-1] + ['str x0,[sp,#0x90]', 'b @0x742360']
# S3: command battle unit done (x20 = unit, x23 = request)
S3 = ['bl {E}', 'cbz w0,{S3o}', 'bl {CV}', 'mov w1,w0', 'mov x0,x20', 'ldr w8,[x23,#0x40]', 'cmp w8,#1', 'cset w2,ne', 'bl {MA}',
      ('L', 'S3o'), 'add x1,sp,#0x10', 'b @0x1052888']
S3 = [('L', 'S3')] + S3
G = fwsw.make_gaps2(gapasm)(0xf00000, 0xfff000)
labels, code = G.assemble(S1 + S2 + S4 + S3 + MA + AV + CV + RT + E + el_sub('ELV'))
code[0x72923c] = b(0x72923c, labels['S1'], False); code[0x74206c] = b(0x74206c, labels['S2'], False); code[0x1052884] = b(0x1052884, labels['S3'], False); code[0x74235c] = b(0x74235c, labels['S4'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); json.dump({k: v for k, v in labels.items()}, open(BK + 'labels.json', 'w'))
print('words', len(code), {k: hex(labels[k]) for k in ('S1', 'S2', 'S3', 'MA', 'AV', 'CV', 'RT', 'E', 'ELV')})
