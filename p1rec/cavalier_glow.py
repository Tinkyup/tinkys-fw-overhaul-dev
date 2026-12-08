"""Option folder 'Cavalier Horse Glow Follows Colors' (one code patch) + a marker in AssetTable.
The Cavalier's horse armour (CD_298 / CD_298m, material Mat_Dress, shader variant Dress_ColorMaskEM) has a fixed green
EmissionColor (0.305, 1.0, 0.156) and a DissolveEdgeColor in its .matb; the game only ever writes ChangeColorR0/G0/B0
from the unit's three colours (0x10A7320 -> 0xBEE6A0 / 0xBEE840 / 0xBEE9E0, which call material vtable+0x40 with the
parameter name and an rgba vector).
Patch: the third Mat_Dress call (0x10A73DC, bl 0xBEE9E0) goes to a routine that makes the original call, then, only
when the appearance data carries the marker (scar colour or tattoo colour 0x464C5743, set on the two mounted
Cavalier rows; a character's own scar or tattoo row replaces one of the two, only Bertrand has both), finds the Mat_Dress material and writes EmissionColor with the unit's first colour and
DissolveEdgeColor with the same colour (owner 2026-12-08; was its second colour), each gamma-converted like the game does and scaled so its brightest channel is 1.
The routine is an ordinary function with its own frame, called with bl."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
for p in ('/home/claude/work72', '/home/claude', '/home/claude/gd'): sys.path.insert(0, p)
NAME = 'Cavalier Horse Glow Follows Colors'; MAGIC = 0x464C5743
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x10a73dc
chk(0x10a73cc, 'add x3, x21, #0x40'); chk(0x10a73d4, 'mov x0, x19'); chk(0x10a73d8, 'mov x1, x20'); chk(SITE, 'bl #0xbee9e0')
chk(0x10a75f4, 'add x3, x21, #0x90'); chk(0x10a762c, 'add x3, x21, #0xa0')                       # scar colour / scar mask in the appearance data
chk(0xbee6c0, 'ldr x8, [x0, #0xf0]'); chk(0xbee6d4, 'ldr x8, [x8, #0x18]'); chk(0xbee6d8, 'ldp x21, x22, [x8, #0x138]')
chk(0xbee710, 'ldrb w9, [x8, #0x178]'); chk(0xbee714, 'ldr x10, [x8, #0x180]'); chk(0xbee730, 'ldr x8, [x8, #0x188]'); chk(0xbee744, 'bl #0x1a42050')
chk(0xbee770, 'ldr x8, [x8, #0xa70]'); chk(0xbee798, 'bl #0x1a428b0'); chk(0xbee7e0, 'ldr x3, [x8, #0x40]'); chk(0xbee7d0, 'mov w2, #0xd')
assert bytes(mem[0x1b14dd1:0x1b14dd1 + 14]) == b'EmissionColor\0'
def u64(s): return struct.unpack('<Q', s)[0]
def const(reg, v):
    out = ['movz %s,#%#x' % (reg, v & 0xffff)]
    for k in (1, 2, 3):
        if (v >> (16 * k)) & 0xffff: out.append('movk %s,#%#x,lsl #%d' % (reg, (v >> (16 * k)) & 0xffff, 16 * k))
    return out
VEC = ['fmov s0,s8', 'mov v0.s[1],v9.s[0]', 'mov v0.s[2],v10.s[0]', 'fmov s1,#1.0', 'mov v0.s[3],v1.s[0]']
items = ['stp x29,x30,[sp,#-0x70]!', 'stp x22,x23,[sp,#0x10]', 'str x24,[sp,#0x20]', 'stp d8,d9,[sp,#0x28]', 'stp d10,d11,[sp,#0x38]', 'mov x29,sp',
         'bl @0xbee9e0',
         'ldr w8,[x21,#0x90]'] + const('w9', MAGIC) + ['cmp w8,w9', 'b.eq {go}', 'ldr w8,[x21,#0xa0]', 'cmp w8,w9', 'b.ne {out}', ('L', 'go'),
         'ldr x8,[x19,#0xf0]', 'ldr x8,[x8,#0x18]', 'ldp x22,x23,[x8,#0x138]',
         ('L', 'loop'), 'cmp x22,x23', 'b.eq {out}', 'ldr x24,[x22]',
         'ldrb w9,[x24,#0x178]', 'ldr x10,[x24,#0x180]', 'lsr x11,x9,#1', 'add x0,x24,#0x179', 'ldr x8,[x24,#0x188]',
         'tst w9,#1', 'csel x10,x11,x10,eq', 'csel x0,x0,x8,eq', 'cmp x10,#9', 'b.lo {next}',
         'mov x1,x20', 'mov w2,#9', 'bl @0x1a42050', 'cbz w0,{found}',
         ('L', 'next'), 'add x22,x22,#0x10', 'b {loop}',
         ('L', 'found'), 'adrp x8,0x216c000', 'ldr x8,[x8,#0xa70]', 'ldr s11,[x8]']
def colour(base, tag):
    it = []
    for k, reg in enumerate(('s8', 's9', 's10')):
        it += ['ldrb w8,[x21,#%#x]' % (base + k), 'ucvtf s0,w8', 'movz w9,#0x437f,lsl #16', 'fmov s1,w9', 'fdiv s0,s0,s1', 'fmov s1,s11', 'bl @0x1a428b0', 'fmov %s,s0' % reg]
    return it + ['fmaxnm s0,s8,s9', 'fmaxnm s0,s0,s10', 'fcmp s0,#0.0', 'b.le {raw%s}' % tag, 'fdiv s8,s8,s0', 'fdiv s9,s9,s0', 'fdiv s10,s10,s0', ('L', 'raw' + tag)] + VEC
# glow and dissolve edge = the unit's first colour (appearance +0x38)
items += colour(0x38, 'a') + ['ldr x8,[x24]', 'ldr x8,[x8,#0x40]', 'mov x0,x24', 'adrp x1,0x1b14000', 'add x1,x1,#0xdd1', 'mov w2,#0xd', 'blr x8']
items += colour(0x38, 'b')
items += const('x9', u64(b'Dissolve')) + ['str x9,[sp,#0x50]'] + const('x9', u64(b'EdgeColo')) + ['str x9,[sp,#0x58]', 'movz w9,#0x72', 'str w9,[sp,#0x60]']
items += ['ldr x8,[x24]', 'ldr x8,[x8,#0x40]', 'mov x0,x24', 'add x1,sp,#0x50', 'mov w2,#0x11', 'blr x8']
items += [('L', 'out'), 'ldp d10,d11,[sp,#0x38]', 'ldp d8,d9,[sp,#0x28]', 'ldr x24,[sp,#0x20]', 'ldp x22,x23,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70', 'ret']
G = Gaps(0x900000, 0xa00000)
n0 = G.i
labels, code = G.assemble([(it.replace('b {', 'b @{').replace('@{', '{') if False else it) for it in items])
START = G.G[n0]
code[SITE] = b(SITE, START, True)
i = next(md.disasm(struct.pack('<I', code[SITE]), SITE)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
show(dict(code), START, 140)
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
