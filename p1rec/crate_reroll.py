"""Code patch 'Crates Roll When Opened': a crate's content is fixed by a number 1..1000 rolled when the crate is
obtained and stored in the crate (0x8B75A0 / the shop buy routines); opening it only looks the number up
(item effect 0x8BA260: 0x8BA3B4 ubfx -> 0x8BA3C0 `bl 0x9a48a0(table, number - 1, 1000)`), so reloading never changes
what a crate gives. The patch replaces that one call with a small ordinary function that ignores the stored number,
draws a fresh one from the game's own random generator (the same xorshift step, under the same lock, as 0x8B761C..
0x8B7658) and calls 0x9A48A0 with it. The effect keeps the drawn item itself (ctx+0x110), so what is shown and what
is received are the same draw. Other readers of the stored number are untouched."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Crates Roll When Opened'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x8ba3c0
chk(0x8ba3a0, 'ldr x0, [x8, #0x178]'); chk(0x8ba3b4, 'ubfx w8, w8, #4, #0xa'); chk(0x8ba3b8, 'mov w2, #0x3e8'); chk(0x8ba3bc, 'sub w1, w8, #1'); chk(SITE, 'bl #0x9a48a0')
chk(0x8ba3c4, 'cbz x0, #0x8ba554'); chk(0x8ba3c8, 'ldr x8, [x0, #0x28]'); chk(0x8ba560, 'str x8, [x19, #0x110]')
# the game's own draw of the stored number
chk(0x8b7610, 'adrp x20, #0x21a6000'); chk(0x8b7614, 'add x20, x20, #0x898'); chk(0x8b7620, 'bl #0x1a41ed0'); chk(0x8b7624, 'adrp x8, #0x216a000'); chk(0x8b762c, 'ldr x8, [x8, #0xf10]')
chk(0x8b7630, 'ldp w9, w10, [x8]'); chk(0x8b7634, 'ldp w11, w12, [x8, #8]'); chk(0x8b7638, 'eor w9, w9, w9, lsl #11'); chk(0x8b763c, 'stp w10, w11, [x8]')
chk(0x8b7640, 'lsr w10, w9, #8'); chk(0x8b7644, 'eor w9, w9, w12'); chk(0x8b7648, 'eor w10, w10, w12, lsr #19'); chk(0x8b764c, 'eor w24, w10, w9'); chk(0x8b7650, 'stp w12, w24, [x8, #8]'); chk(0x8b7658, 'bl #0x1a41ee0')
chk(0x9a48c4, 'cmp w2, w1'); chk(0x9a48c8, 'b.le #0x9a4c78')
items = ['stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'str x0,[sp,#0x10]',
         'adrp x0,0x21a6000', 'add x0,x0,#0x898', 'bl @0x1a41ed0',
         'adrp x8,0x216a000', 'ldr x8,[x8,#0xf10]',
         'ldp w9,w10,[x8]', 'ldp w11,w12,[x8,#8]', 'eor w9,w9,w9,lsl #11', 'stp w10,w11,[x8]',
         'lsr w10,w9,#8', 'eor w9,w9,w12', 'eor w10,w10,w12,lsr #19', 'eor w13,w10,w9', 'stp w12,w13,[x8,#8]',
         'and w13,w13,#0x7fffffff', 'str w13,[sp,#0x18]',
         'adrp x0,0x21a6000', 'add x0,x0,#0x898', 'bl @0x1a41ee0',
         'ldr w13,[sp,#0x18]', 'mov w9,#1000', 'udiv w10,w13,w9', 'msub w1,w10,w9,w13',
         'ldr x0,[sp,#0x10]', 'mov w2,#1000', 'bl @0x9a48a0',
         'ldp x29,x30,[sp],#0x30', 'ret']
G = Gaps(0x800000, 0x900000)
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, True)
i = next(md.disasm(struct.pack('<I', code[SITE]), SITE)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
for a in sorted(k for k in code if k != SITE):
    i = next(md.disasm(struct.pack('<I', code[a] if isinstance(code[a], int) else struct.unpack('<I', code[a])[0]), a)); print('%08x  %s %s' % (a, i.mnemonic, i.op_str))
