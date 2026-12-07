"""Owner 2026-12-07 ("fianna with prestige still cannot use white magic again even though it gets triggered").
Traced (main.mem):
- A spell cast from the magic list is action type 4 with action skill (record +0x38 & 0xFFF) = 0: target select 0x7930C0, item
  without 使用スキル (+0xC0) -> type 3 / 4 and skill cleared. Type 4 also feeds 実績_補助回数 (0x749320 / 0x748EE0).
- After an action 0x763D20 calls 0x749320 (closes commands; a skill with 攻撃 (+0x148) keeps some open) and then 0x7484F0
  ("the unit may go on": action type in mask 0x8050368, skill +0x148 set). Type 4 was not in that mask.
- A 周期 08 status runs out in 0x7641A0 (mask 0x100), after the unit is marked done, so the marker is still there.
Patch (base IPS, records in bak_react/written.json; run any time after the other code scripts):
  0x763E54 'bl 0x749320' -> stub: action type 4 and no action skill: look in the unit's list (+0x6F0) for the marker (Skill
      +0x27A == 0xEC, SID_[e]FW_淑光[再], prestige_base3.py); remove it from the unit (0x6CEBE0(unit, 0, &id), status set +0x550);
      if removed, action skill = the marker (攻撃 32 = assist magic, no 継続行動条件). Then 0x749320 as before.
  0x748500 'mov w9,#0x368' -> '#0x378': 0x7484F0 also accepts type 4 (no item's 使用スキル has 攻撃 set, so only the marker passes).
One extra cast per marker: the second cast finds no marker."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_react/'; os.makedirs(BK, exist_ok=True)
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
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
H, K = 0x763e54, 0x748500
chk(H - 4, 'mov x0, x21'); chk(H, 'bl #0x749320'); chk(H + 4, 'ldrb w8, [x21, #0x14]')
chk(K, 'mov w9, #0x368'); chk(K + 4, 'movk w9, #0x805, lsl #16'); chk(0x6cebe0, 'pacibsp'); chk(0x6ceec0, 'add x0, x19, #0x550')
for h in (H, K): assert cover(h) is None, hex(h)
G = fwsw.make_gaps2(gapasm)(0xd00000, 0xdff000)
items = [('L', 'S'), 'ldrb w8,[x0,#0x14]', 'cmp w8,#4', 'b.ne {go}', 'ldr w8,[x0,#0x38]', 'and w8,w8,#0xfff', 'cbnz w8,{go}',
         'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x19,[sp,#0x10]', 'mov x19,x0',
         'ldrb w8,[x0,#8]!', 'cbz w8,{out}', 'bl @0x6ec380', 'cbz x0,{out}',
         'adrp x11,0x216a000', 'ldr x11,[x11,#0x8c0]', 'ldr x11,[x11]', 'ldr x11,[x11,#0x40]',
         'ldr x8,[x0,#0x6f0]', 'ldr x9,[x0,#0x6f8]',
         ('L', 'lp'), 'cmp x8,x9', 'b.hs {out}', 'ldr w12,[x8],#4', 'and x12,x12,#0xfff', 'ldr x13,[x11,x12,lsl #3]',
         'ldrb w13,[x13,#0x27a]', 'cmp w13,#0xec', 'b.ne {lp}',
         'str w12,[sp,#0x18]', 'mov w1,#0', 'add x2,sp,#0x18', 'bl @0x6cebe0', 'cbz w0,{out}',
         'ldr w8,[x19,#0x38]', 'ldr w12,[sp,#0x18]', 'orr w8,w8,w12', 'str w8,[x19,#0x38]',
         ('L', 'out'), 'mov x0,x19', 'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20',
         ('L', 'go'), 'b @0x749320']
L, code = G.assemble(items)
code[H] = b(H, L['S'], True); code[K] = gapasm.asm('mov w9,#0x378')
new = {}
for a, x in code.items(): assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(L['S']), 'words', len(new))
for a in sorted(code):
    i = next(md.disasm(struct.pack('<I', code[a]), a)); print('  %08x %s %s' % (a, i.mnemonic, i.op_str))
