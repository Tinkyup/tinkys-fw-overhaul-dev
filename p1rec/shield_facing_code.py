"""Owner 2026-12-11 (Shield Ally): "why is bakania's shield facing mazu ???? it should face the direct of the enemies".
Reproduced on the owner's PC 2026-12-11 (Tobias, 2 runs): the shielder ends the command facing the ally.
Traced (main.mem, read only): 0x820160(unit, s0 = yaw, s1 = time, negative = 0.3) turns a map unit (it plays TurnL / TurnR).
The battle sequence step 0x7B3160 turns the four sides toward each other: side 0 ([seq+0xD8]) toward the position of side 1
(0x7A0A40(seq+0x3B8) -> a 4-float vector, x at +0, z at +8; only x and z are used for the angle) and so on (calls at 0x7B32A0 /
0x7B34B8 / 0x7B36D0 / 0x7B38E8, turns at 0x7B3440 / 0x7B3658 / 0x7B3870 / 0x7B3A88). For a command side 0 is the user and
side 1 the target. Not traced: that this step is the one that runs for the path commands (no direct caller found; assumed).
World position of a tile, as 0x7B32A4.. computes it: x = tile x * 5 + 2.5 (+ (size - 1) * 2.5 for [unit+0x250] > 1), z likewise.
Hostile armies as the enemy AI walks them (0x121FDDC..): every army 0..3 other than the unit's own, except that armies 0 and 3
do not fight each other; list head [[0x220A350]+0x38] + army * 0x18 + 0x87BE0, next unit +0x1B0; the AI's unit filter 0x756B40.
Patch (main IPS, in place, records bak_shieldfacing/written.json): 0x7B32A0 'bl 0x7A0A40' -> bl HF. HF runs the original call;
then, when the current action ([0x220D168]: +8 the acting unit's handle, +0x38 the skill, see warcry_taunt_code.py) is a skill
whose 配置確率 (+0x27A) is 0xF6 (SID_FW_盾の守り only) and the turning unit x20 is the acting unit, it replaces x and z of the
returned position by the position of the nearest hostile unit (tile distance squared, units with a person, on the map and
passing 0x756B40). No hostile unit -> unchanged (faces the ally as before). Every other action is unchanged.
Run after the other in-place code scripts, then skill_limit_code.py. Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_shieldfacing/'; os.makedirs(BK, exist_ok=True)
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
chk(0x7b3180, 'ldr x20, [x0, #0xd8]'); chk(0x7b3298, 'add x8, sp, #0x30'); chk(0x7b329c, 'add x0, x19, #0x3b8')
chk(0x7b32a0, 'bl #0x7a0a40'); chk(0x7b32a4, 'ldrsb w8, [x20, #0x248]'); chk(0x7b32ac, 'ldr w10, [x20, #0x250]')
chk(0x7b3440, 'bl #0x820160'); chk(0x756b40, 'cbz x0, #0x756db8')
chk(0x121fe18, 'ldrb w9, [x9, #0x10]'); chk(0x121fe2c, 'cmp w9, #3'); chk(0x121fe64, 'ldr x23, [x8, #0x1b0]')
C = [('L', 'HF'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
     'stp x23,x24,[sp,#0x30]', 'str x8,[sp,#0x40]', 'bl @0x7a0a40',
     'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{HFd}', 'ldrh w9,[x8,#0x38]', 'and w9,w9,#0xfff', 'cbz w9,{HFd}',
     'adrp x10,0x2209000', 'ldr x10,[x10,#0x9f0]', 'ldr x10,[x10,#0x40]', 'ldr x10,[x10,x9,lsl #3]', 'cbz x10,{HFd}',
     'ldrb w9,[x10,#0x27a]', 'cmp w9,#0xf6', 'b.ne {HFd}',
     'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{HFd}', 'bl @0x6ec380', 'cmp x0,x20', 'b.ne {HFd}',
     'ldr x9,[x20,#0x1b8]', 'cbz x9,{HFd}', 'ldrb w21,[x9,#0x10]',
     'mov w22,#0', 'mov x23,#0', 'mov w24,#0x7fffffff',
     ('L', 'HFa'), 'cmp w22,w21', 'b.eq {HFn}', 'cbnz w21,{HF1}', 'cmp w22,#3', 'b.eq {HFn}', 'b {HFg}',
     ('L', 'HF1'), 'cmp w21,#3', 'b.ne {HFg}', 'cbz w22,{HFn}',
     ('L', 'HFg'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{HFd}', 'ldr x8,[x8,#0x38]', 'cbz x8,{HFd}',
     'mov w9,#0x18', 'umaddl x8,w22,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x19,[x8,x9]',
     ('L', 'HFu'), 'cbz x19,{HFn}', 'ldr x9,[x19,#0x188]', 'cbz x9,{HFx}',
     'ldrsb w9,[x19,#0x248]', 'cmp w9,#0', 'b.lt {HFx}', 'ldrsb w10,[x19,#0x249]', 'cmp w10,#0', 'b.lt {HFx}',
     'mov x0,x19', 'bl @0x756b40', 'and w0,w0,#1', 'cbz w0,{HFx}',
     'ldrsb w9,[x19,#0x248]', 'ldrsb w10,[x19,#0x249]', 'ldrsb w11,[x20,#0x248]', 'ldrsb w12,[x20,#0x249]',
     'sub w9,w9,w11', 'sub w10,w10,w12', 'mul w9,w9,w9', 'madd w9,w10,w10,w9', 'cmp w9,w24', 'b.ge {HFx}',
     'mov w24,w9', 'mov x23,x19',
     ('L', 'HFx'), 'ldr x19,[x19,#0x1b0]', 'b {HFu}',
     ('L', 'HFn'), 'add w22,w22,#1', 'cmp w22,#4', 'b.lo {HFa}',
     'cbz x23,{HFd}', 'ldr x8,[sp,#0x40]',
     'ldrsb w9,[x23,#0x248]', 'ldrsb w10,[x23,#0x249]', 'ldr w11,[x23,#0x250]',
     'scvtf s0,w9', 'scvtf s1,w10', 'fmov s2,#5.0', 'fmov s3,#2.5', 'fmadd s0,s0,s2,s3', 'fmadd s1,s1,s2,s3',
     'subs w11,w11,#1', 'b.le {HFs}', 'scvtf s4,w11', 'fmadd s0,s4,s3,s0', 'fmadd s1,s4,s3,s1',
     ('L', 'HFs'), 'str s0,[x8]', 'str s1,[x8,#8]',
     ('L', 'HFd'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret']
G = fwsw.make_gaps2(gapasm)(0x700000, 0x8ff000); labels, code = G.assemble(C)
s = 0x7b32a0; assert cover(s) is None, hex(s); code[s] = b(s, labels['HF'], True)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('HF',)}, 'words', len(code))
