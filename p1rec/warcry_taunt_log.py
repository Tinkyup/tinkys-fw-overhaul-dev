"""MEASURING build only, never shipped: warcry_taunt_code.py with value logging through svcOutputDebugString (svc 0x27; an
emulator prints it in its log when Debug.Emulated is at Debug level). No behaviour change intended: every log call keeps all
registers except x9-x13, which are free at each call site.
It is a copy of warcry_taunt_code.py's code (2026-12-12, with the area loop) plus log calls and one extra hook (E), run the same
way (same records file). Use: run this, run skill_limit_code.py, copy the IPS out, then put the shipped build back with
`git checkout` on the IPS, bak_warcrytaunt/written.json and bak_skilllimit/written.json (or run warcry_taunt_code.py and
skill_limit_code.py again).
Lines: "FW<tag> v1 v2 v3 v4" (8 hex digits each, low 32 bits).
  g  every status grant that reaches 0x6CC234 with a skill row: 配置確率, raw [x1] halfword (skill index), unit, return address
  E  combat-log entry type 0x0E at 0x79A8A4: side index, skill word, unit, [side+0x7c] | [unit+0x1f0] << 8
  0  War Cry debuff grant (0xF8): action record pointer, receiving unit, its +0x1EC word, its army byte
  1  actor found: actor unit, its person pointer, its +0x1EC word, 0
  2  actor passed the person / other-army tests: actor army, receiver army, 0, 0
  3  taunt marker handle (0 = name not found), actor unit
  4  used marker handle
  n  comparator, attacker WITHOUT the debuff: attacker, its +0x1EC, debuff handle, raw answer of 0x8534F0
  h  comparator: debuff handle is 0
  B  comparator, attacker HAS the debuff: attacker, best target, candidate target, candidate +0x1EC
  C  the two marker answers: best has marker, candidate has marker, marker handle, best +0x1EC
"""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_warcrytaunt/'; os.makedirs(BK, exist_ok=True)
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
for a, t in ((0x6cc234, 'ldrh w8, [x1]'), (0x6cc238, 'tst w8, #0xfff'), (0x6cc24c, 'mov x19, x0'),
             (0x12222d0, 'ldr x8, [x1]'), (0x12222d4, 'cbz x8, #0x122232c'), (0x122232c, 'mov w0, #1'), (0x1222330, 'ret'),
             (0x1222b18, 'bl #0x12222d0'), (0x121fd8c, 'ldr x8, [x11, #0x18]!'), (0x121fe44, 'ldr x23, [x8, x10]'),
             (0x121fe64, 'ldr x23, [x8, #0x1b0]'), (0x121fdb0, 'mov w10, #0x7be0'),
             (0x121fdb4, 'movk w10, #8, lsl #16'), (0x7634b4, 'adrp x19, #0x220d000'), (0x7634b8, 'add x19, x19, #0x168'),
             (0x7634c0, 'ldrb w8, [x0, #8]!'), (0x7634c8, 'bl #0x6ec380'), (0x8534f0, 'ldr w8, [x1]'),
             # Repair: equipped-weapon copy rebuilt by 0x6C6CC0, uses spent / broken flag as SetEnduranceItem 0x119BB00
             (0x6c7600, 'ldr x8, [x19, #0x8a0]'), (0x6c7614, 'add x8, x19, #0x33c'), (0x6c7644, 'ldurb w13, [x11, #-0x10]'),
             (0x6c7648, 'tbz w13, #0, #0x6c7660'), (0x6c7654, 'ldrb w12, [x12, #0x48]'), (0x6c7658, 'cmp w12, #8'),
             (0x6c7634, 'cmp x9, #0x20'), (0x6c76e0, 'str x8, [x19, #0x7a0]'), (0x119bb78, 'ldrb w11, [x9, #0x57]'),
             (0x119bb80, 'and w9, w9, #0xf'), (0x119bb9c, 'strb w11, [x8, #2]'), (0x119bbe0, 'and w10, w10, #0xfffffff7')):
    chk(a, t)
assert struct.unpack_from('<Q', mem, 0x216b010)[0] == 0x220d168
assert struct.unpack_from('<Q', mem, 0x216a8b8)[0] == 0x22099f8   # GOT of the item table the game code reads (Item.bin rows at [[0x22099f8]+0x40])
TM, UM, EF = 'SID_[e]FW_鬨の声[挑発]', 'SID_[e]FW_鬨の声[済]', 'SID_[e]FW_鬨の声[効果]'
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from sk import SK
_S = SK(R + 'Mods/romfs/GameData/Skill.bin'); _f = [f[0] for f in _S.F]
RANGE = _S.get('SID_FW_鬨の声', _f.index('範囲遠')); assert RANGE == 2 and _S.get('SID_FW_鬨の声', _f.index('効果範囲')) == 'RID_範囲２', RANGE
chk(0x756b40, 'cbz x0, #0x756db8'); chk(0x119c080, 'ldrsb w0, [x8, #0x248]'); chk(0x119c240, 'ldrsb w0, [x8, #0x249]')
def handle(name, dst):   # w<dst> = skill word of name (0 if missing); uses x0, x1, [sp,#0x40..0x4f] of the caller's frame
    return mov64(8, fnv(name)) + ['str x8,[sp,#0x40]', 'str wzr,[sp,#0x48]', 'add x0,sp,#0x48', 'add x1,sp,#0x40', 'bl @0x849560',
                                  'ldr w%d,[sp,#0x48]' % dst, 'and w%d,w%d,#0x7fff' % (dst, dst)]
C = [
 # ---- A: War Cry debuff granted -> markers
 ('L', 'HKA'), 'ldrh w16,[x1]', 'and w16,w16,#0xfff', 'cbz w16,{Aorig}',
 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f0]', 'ldr x17,[x17,#0x40]', 'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{Aorig}',
 'ldrb w16,[x17,#0x27a]', 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x16', 'ldrh w11,[x1]', 'mov x12,x0', 'mov x13,x30', 'mov w9,#0x67', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10', 'cmp w16,#0xf9', 'b.eq {HKR}', 'cmp w16,#0xf8', 'b.ne {Aorig}',
 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]', 'str x23,[sp,#0x60]',
 'adrp x10,0x220d000', 'ldr x10,[x10,#0x168]', 'mov x11,x0', 'ldr w12,[x0,#0x1ec]', 'ldr x13,[x0,#0x1b8]', 'cbz x13,{L0}', 'ldrb w13,[x13,#0x10]', ('L', 'L0'), 'mov w9,#0x30', 'bl {LOG}', 'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{Adone}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{Adone}',
 'bl @0x6ec380', 'cbz x0,{Adone}', 'mov x10,x0', 'ldr x11,[x0,#0x188]', 'ldr w12,[x0,#0x1ec]', 'mov x13,#0', 'mov w9,#0x31', 'bl {LOG}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Adone}', 'mov x19,x0',
 'ldr x10,[sp,#0x30]', 'cmp x10,x19', 'b.eq {Adone}',
 'ldr x9,[x19,#0x1b8]', 'cbz x9,{Adone}', 'ldrb w20,[x9,#0x10]',
 'ldr x9,[x10,#0x1b8]', 'cbz x9,{Adone}', 'ldrb w9,[x9,#0x10]', 'cmp w9,w20', 'mov x11,x9', 'mov x10,x20', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x32', 'bl {LOG}', 'cmp w11,w20', 'b.eq {Adone}'] + \
 handle(TM, 21) + [ 'mov x10,x21', 'mov x11,x19', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x33', 'bl {LOG}', 'cbz w21,{Au}', 'str w21,[sp,#0x50]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x50', 'bl @0x8534f0', 'and w0,w0,#1', 'cbnz w0,{Adone}',
 'str w21,[sp,#0x50]', 'mov x0,x19', 'add x1,sp,#0x50', 'bl @0x6cc220', ('L', 'Au')] + \
 handle(UM, 21) + [ 'mov x10,x21', 'mov x11,x19', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x34', 'bl {LOG}', 'cbz w21,{Aarea}', 'str w21,[sp,#0x54]',
 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Aarea}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Aarea}',
 'mov w9,#0x18', 'umaddl x8,w20,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x22,[x8,x9]',
 ('L', 'Alp'), 'cbz x22,{Aarea}', 'ldr x9,[x22,#0x188]', 'cbz x9,{Anx}', 'mov x0,x22', 'add x1,sp,#0x54', 'bl @0x6cc220',
 ('L', 'Anx'), 'ldr x22,[x22,#0x1b0]', 'b {Alp}',
 # ---- area: the game's battle record holds only the selected foe (measured 2026-12-12), so the other foes in range get the debuff here
 ('L', 'Aarea'), 'ldr x9,[sp,#0x38]', 'ldr w9,[x9]', 'str w9,[sp,#0x58]', 'mov w23,#0',
 ('L', 'Aa'), 'cmp w23,w20', 'b.eq {Aan}', 'cbnz w20,{Aa1}', 'cmp w23,#3', 'b.eq {Aan}', 'b {Aag}',
 ('L', 'Aa1'), 'cmp w20,#3', 'b.ne {Aag}', 'cbz w23,{Aan}',
 ('L', 'Aag'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Adone}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Adone}',
 'mov w9,#0x18', 'umaddl x8,w23,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x22,[x8,x9]',
 ('L', 'Aau'), 'cbz x22,{Aan}', 'ldr x9,[x22,#0x188]', 'cbz x9,{Aax}', 'ldr x9,[sp,#0x30]', 'cmp x22,x9', 'b.eq {Aax}',
 'ldrsb w9,[x22,#0x248]', 'cmp w9,#0', 'b.lt {Aax}', 'ldrsb w10,[x22,#0x249]', 'cmp w10,#0', 'b.lt {Aax}',
 'ldrsb w11,[x19,#0x248]', 'ldrsb w12,[x19,#0x249]', 'subs w9,w9,w11', 'cneg w9,w9,mi', 'subs w10,w10,w12', 'cneg w10,w10,mi',
 'add w9,w9,w10', 'cmp w9,#%d' % RANGE, 'b.hi {Aax}', 'mov x0,x22', 'bl @0x756b40', 'and w0,w0,#1', 'cbz w0,{Aax}',
 'ldr w9,[sp,#0x58]', 'str w9,[sp,#0x5c]', 'mov x0,x22', 'add x1,sp,#0x5c', 'bl @0x6cc220',
 ('L', 'Aax'), 'ldr x22,[x22,#0x1b0]', 'b {Aau}',
 ('L', 'Aan'), 'add w23,w23,#1', 'cmp w23,#4', 'b.lo {Aa}',
 ('L', 'Adone'), 'ldr x23,[sp,#0x60]', 'ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70',
 ('L', 'Aorig'), 'ldrh w8,[x1]', 'b @0x6cc238',
 # ---- R: Repair marker granted (配置確率 0xF9) -> the receiving unit's equipped weapon gets 10 uses back
 ('L', 'HKR'), 'cbz x0,{Aorig}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Aorig}', 'ldr x9,[x0,#0x8a0]', 'cbnz x9,{Aorig}',
 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'bl @0x8534f0', 'mov w9,w0',
 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'and w9,w9,#1', 'cbnz w9,{Aorig}',
 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f8]', 'ldr x17,[x17,#0x40]', 'add x9,x0,#0x33c', 'mov w10,#0',
 ('L', 'Rlp'), 'ldrh w11,[x9]', 'cbz w11,{Rnx}', 'ldrb w12,[x9,#3]', 'and w12,w12,#1', 'cbz w12,{Rnx}',
 'ldr x12,[x17,x11,lsl #3]', 'ldrb w13,[x12,#0x48]', 'cmp w13,#8', 'b.lo {Rgot}',
 ('L', 'Rnx'), 'add x9,x9,#8', 'add w10,w10,#1', 'cmp w10,#30', 'b.lo {Rlp}', 'b {Aorig}',
 ('L', 'Rgot'), 'sub w13,w13,#5', 'cmp w13,#1', 'b.ls {Aorig}',
 'ldrb w14,[x12,#0x57]', 'ldr w15,[x9,#4]', 'and w15,w15,#0xf', 'mul w14,w14,w15', 'cbz w14,{Aorig}',
 'ldrb w15,[x9,#2]', 'subs w15,w15,#10', 'csel w15,wzr,w15,lt', 'strb w15,[x9,#2]',
 'ldrb w16,[x9,#3]', 'and w16,w16,#0xfffffff7', 'cmp w15,w14', 'b.lo {Rfl}', 'orr w16,w16,#8',
 ('L', 'Rfl'), 'strb w16,[x9,#3]',
 'ldrh w10,[x0,#0x7a0]', 'cmp w10,w11', 'b.ne {Aorig}', 'ldr x10,[x9]', 'str x10,[x0,#0x7a0]', 'b {Aorig}',
 # ---- B: AI target comparison
 ('L', 'HKB'), 'ldr x8,[x1]', 'cbz x8,{Bone}',
 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]',
 'stp x2,x3,[sp,#0x50]', 'mov x19,x0', 'mov x20,x8', 'ldr x21,[x2,#8]', 'cbz x21,{Borig}', 'cbz x19,{Borig}'] + \
 handle(EF, 22) + ['cbnz w22,{Bh}', 'mov x10,x19', 'mov x11,#0', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x68', 'bl {LOG}', 'b {Borig}', ('L', 'Bh'), 'str w22,[sp,#0x60]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0',
 'mov x13,x0', 'and w0,w0,#1', 'cbnz w0,{Bd}', 'mov x10,x19', 'ldr w11,[x19,#0x1ec]', 'mov x12,x22', 'mov w9,#0x6e', 'bl {LOG}', 'b {Borig}', ('L', 'Bd'), 'mov x10,x19', 'mov x11,x20', 'mov x12,x21', 'ldr w13,[x21,#0x1ec]', 'mov w9,#0x42', 'bl {LOG}', 'ldr w9,[x20,#0x1ec]', 'str w9,[sp,#0x64]'] + handle(TM, 22) + ['cbz w22,{Borig}', 'str w22,[sp,#0x60]',
 'add x0,x20,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0', 'and w20,w0,#1',
 'str w22,[sp,#0x60]', 'add x0,x21,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0', 'and w21,w0,#1',
  'mov x10,x20', 'mov x11,x21', 'mov x12,x22', 'ldr w13,[sp,#0x64]', 'mov w9,#0x43', 'bl {LOG}', 'cmp w20,w21', 'b.eq {Borig}', 'mov w0,w21',
 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70', 'ret',
 ('L', 'Borig'), 'ldp x0,x1,[sp,#0x30]', 'ldp x2,x3,[sp,#0x50]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]',
 'ldp x29,x30,[sp],#0x70', 'ldr x8,[x1]', 'b @0x12222d4',
 ('L', 'Bone'), 'mov w0,#1', 'ret',
 # ---- LOG: w9 = tag, x10..x13 = values; keeps every other register
 ('L', 'LOG'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x4,x5,[sp,#0x30]',
 'stp x6,x7,[sp,#0x40]', 'stp x8,x14,[sp,#0x50]', 'stp x15,x16,[sp,#0x60]', 'str x17,[sp,#0x70]', 'mrs x14,nzcv', 'str x14,[sp,#0x78]',
 'add x1,sp,#0x80', 'mov w16,#0x46', 'strb w16,[x1],#1', 'mov w16,#0x57', 'strb w16,[x1],#1', 'strb w9,[x1],#1',
 'bl {HEX}', 'mov x10,x11', 'bl {HEX}', 'mov x10,x12', 'bl {HEX}', 'mov x10,x13', 'bl {HEX}',
 'add x0,sp,#0x80', 'mov x1,#39', 'svc #0x27',
 'ldr x14,[sp,#0x78]', 'msr nzcv,x14', 'ldr x17,[sp,#0x70]', 'ldp x15,x16,[sp,#0x60]', 'ldp x8,x14,[sp,#0x50]', 'ldp x6,x7,[sp,#0x40]',
 'ldp x4,x5,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0xb0', 'ret',
 # ---- E: combat-log entry type 0x0E (status grant to a side) at 0x79A8A4
 ('L', 'HKE'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x8', 'ldr w11,[x19]', 'mov x12,x0', 'mov w13,#0x2f8', 'umaddl x13,w8,w13,x23',
 'ldrb w13,[x13,#0x7c]', 'ldrb w9,[x0,#0x1f0]', 'orr w13,w13,w9,lsl #8', 'mov w9,#0x45', 'bl {LOG}', 'ldp x29,x30,[sp],#0x10',
 'umaddl x8,w8,w24,x23', 'b @0x79a8a8',
 ('L', 'HEX'), 'mov w16,#0x20', 'strb w16,[x1],#1', 'mov w14,#28',
 ('L', 'HXl'), 'lsr w15,w10,w14', 'and w15,w15,#0xf', 'add w16,w15,#0x30', 'add w17,w15,#0x57', 'cmp w15,#10', 'csel w16,w16,w17,lo',
 'strb w16,[x1],#1', 'subs w14,w14,#4', 'b.ge {HXl}', 'ret']
G = fwsw.make_gaps2(gapasm)(0x600000, 0x6f0000); labels, code = G.assemble(C)
assert cover(0x6cc234) is None and cover(0x12222d0) is None
chk(0x79a8a4, 'umaddl x8, w8, w24, x23'); chk(0x79a8a8, 'ldr x9, [x8, #8]'); assert cover(0x79a8a4) is None
code[0x79a8a4] = b(0x79a8a4, labels['HKE'], False); code[0x6cc234] = b(0x6cc234, labels['HKA'], False); code[0x12222d0] = b(0x12222d0, labels['HKB'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HKA', 'HKB', 'HKR')}, 'words', len(code))

