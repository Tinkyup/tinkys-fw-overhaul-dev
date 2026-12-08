"""Owner 2026-12-08: "Mummy and sand battalion summons should match to 80% self rating, while the hunking help and summon of leda's overblaze should match to 100% self rating".
Self rating = the summoner's shown Str..Res total with gear at the moment of the cast (the total army_match_code.py uses: 0x6DEC50(unit, &i, 1), i = 1..7).
The % is in Person.bin field 96 (+0x22E) of the summoned person (enemy_named.py): 80 mummy, small Titanis; 100 large Titanis, Leda's beast. Values below 80 = not a summon.
Hook 0x75F43C (ProcSummon's unit lambda 0x75F280, after SID_召喚寿命 is added; x19 = new unit, [x21] = summoner). As in army_match_code.py the stats without gear HP..Res are
multiplied by one ratio (1/4 .. 8) so that Str..Res with gear reaches the target; the difference goes to the stat block +0x1D4 (+-255). Up or down. HP = new max HP.
Always on (no boon gate); the summoner can be on any side. Base IPS in place, records bak_summonmatch/written.json. Run after beckon_code.py, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_summonmatch/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
H = 0x75f43c; chk(H, 'mov x0, x19'); chk(0x75f440, 'bl #0x81eaf0'); chk(0x75f438, 'bl #0x6cc220'); chk(0x75f414, 'ldr x8, [x21]'); chk(0x6defa4, 'ldrsh w11, [x11, #0x1d4]')
STAT = lambda u, fl: ['mov x0,%s' % u, 'add x1,sp,#0x60', 'mov w2,#%d' % fl, 'bl @0x6dec50']
# x19 unit, x20 summoner, w21 target, w22 loop, w24 N (no gear), w25 G (gear); sp+0x68 = eight u16 without gear
C = [('L', 'SM'), 'stp x29,x30,[sp,#-0x80]!', 'mov x29,sp', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]', 'stp x20,x25,[sp,#0x40]',
     'ldr x20,[x21]', 'cbz x20,{o}', 'ldr x8,[x19,#0x188]', 'cbz x8,{o}', 'ldrh w23,[x8,#0x22e]', 'cmp w23,#80', 'b.lo {o}',
     'mov w21,#0', 'mov w22,#1', ('L', 'a'), 'strb w22,[sp,#0x60]'] + STAT('x20', 1) + ['add w21,w21,w0', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {a}',
     'mul w21,w21,w23', 'mov w8,#100', 'udiv w21,w21,w8',
     'strb wzr,[sp,#0x60]'] + STAT('x19', 0) + ['strh w0,[sp,#0x68]', 'mov w24,#0', 'mov w25,#0', 'mov w22,#1',
     ('L', 'l'), 'strb w22,[sp,#0x60]'] + STAT('x19', 0) + ['add w24,w24,w0', 'add x8,sp,#0x68', 'strh w0,[x8,w22,uxtw #1]',
     'strb w22,[sp,#0x60]'] + STAT('x19', 1) + ['add w25,w25,w0', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {l}', 'cbz w24,{o}',
     'sub w8,w25,w24', 'sub w21,w21,w8', 'lsr w9,w24,#2', 'add w9,w9,#1', 'cmp w21,w9', 'csel w21,w9,w21,lt', 'lsl w9,w24,#3', 'cmp w21,w9', 'csel w21,w9,w21,gt', 'mov w22,#0',
     ('L', 'w'), 'add x8,sp,#0x68', 'ldrh w9,[x8,w22,uxtw #1]', 'mul w10,w9,w21', 'add w10,w10,w24,lsr #1', 'udiv w10,w10,w24', 'sub w10,w10,w9',
     'add x8,x19,w22,uxtw #1', 'ldrsh w9,[x8,#0x1d4]', 'add w10,w10,w9', 'mov w9,#0xff', 'cmp w10,w9', 'csel w10,w9,w10,gt', 'neg w9,w9', 'cmp w10,w9', 'csel w10,w9,w10,lt',
     'strh w10,[x8,#0x1d4]', 'add w22,w22,#1', 'cmp w22,#8', 'b.lo {w}', 'strb wzr,[sp,#0x60]'] + STAT('x19', 1) + ['strh w0,[x19,#0x1ec]',
     ('L', 'o'), 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x20,x25,[sp,#0x40]', 'ldp x29,x30,[sp],#0x80', 'mov x0,x19', 'b @0x75f440']
G = fwsw.make_gaps2(gapasm)(0xa00000, 0xaff000); labels, code = G.assemble(C); code[H] = b(H, labels['SM'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w')); print('SM', hex(labels['SM']), 'words', len(code))
