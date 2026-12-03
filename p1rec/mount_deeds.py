"""Code patch 'Mount Deeds' (v5; see the v5 note at the lookup): an item whose kind is 14 and whose four bonus fields at +0x6C..+0x73 hold a non-zero
64-bit value is a mount deed. v1 hooked the item classifier 0x8B6AD0, which a shop purchase of a material never
reaches (owner's test: deeds stayed in the material bag). v2 hooks the routine every item passes when it is put into
the convoy / material stock, 0x8A25C0(store, item, count, result): for a deed the patch gives the party `count` new
mounts (key lookup through the body of 0x937700, then the game's own 0x89A8E8) and lets the routine return its
"nothing stored" result, so the deed never lands in the bag. Hook at 0x8A25E8."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Mount Deeds'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x8a25e8
chk(0x8a25e4, 'ldrh w10, [x1]'); chk(SITE, 'str x8, [sp, #8]'); chk(0x8a25ec, 'cbz x10, #0x8a263c'); chk(0x8a25f0, 'ldrb w9, [x1, #3]')
chk(0x8a25d8, 'stp x22, x21, [sp, #0xb0]'); chk(0x8a25dc, 'stp x20, x19, [sp, #0xc0]'); chk(0x8a2648, 'ldr x9, [sp, #8]')
chk(0x8a2614, 'ldr x9, [x9, x10, lsl #3]'); chk(0x8a261c, 'ldrb w13, [x9, #0x48]')
chk(0x937734, 'cbz x8, #0x937810'); chk(0x937738, 'adrp x9, #0x2209000'); chk(0x937814, 'ldp x29, x30, [sp, #0x10]'); chk(0x93781c, 'retab ')
chk(0x937704, 'sub sp, sp, #0x20'); chk(0x937708, 'stp x29, x30, [sp, #0x10]'); chk(0x93770c, 'add x29, sp, #0x10')
chk(0x8a2db4, 'adrp x8, #0x1b90000'); chk(0x8a2db8, 'add x8, x8, #0xf41'); chk(0x8a263c, 'adrp x8, #0x216b000'); chk(0x8a264c, 'ldrb w8, [x8]'); chk(0x8a2664, 'strb w8, [x9]'); chk(0x8a25c4, 'sub sp, sp, #0xd0'); chk(0x8a25c8, 'stp x29, x30, [sp, #0x70]'); chk(0x8a2dbc, 'b #0x8a2648'); chk(0x8a2654, 'str w23, [x9, #4]'); chk(0x8a25d4, 'stp x24, x23, [sp, #0xa0]')
chk(0x89a8e8, 'pacibsp '); chk(0x89a91c, 'mov x19, x1'); chk(0x89a920, 'mov x20, x0')
G = Gaps()
items = [
 'str x8,[sp,#8]', 'cbz x10,{norm}',
 'adrp x9,0x216a000', 'ldr x9,[x9,#0x8b8]', 'ldr x9,[x9]', 'ldr x9,[x9,#0x40]', 'ldr x9,[x9,x10,lsl #3]',
 'cbz x9,{norm}', 'ldrb w11,[x9,#0x48]', 'cmp w11,#14', 'b.ne {norm}',
 'ldur x11,[x9,#0x6c]', 'cbz x11,{norm}',
 # deed: everything it needs is kept on its own stack; no saved register of the routine is touched
 'sub sp,sp,#0x30', 'str x8,[sp,#0x20]', 'str x11,[sp,#0x10]',
 'mov w9,#20', 'cmp w2,w9', 'csel w9,w9,w2,gt', 'str w9,[sp,#0x18]',
 ('L', 'loop'),
 'ldr w9,[sp,#0x18]', 'cmp w9,#1', 'b.lt {done}', 'sub w9,w9,#1', 'str w9,[sp,#0x18]',
 'ldr x8,[sp,#0x10]',
 # v5: the mount lookup (hash map at [0x22099E8], same steps as the body of 0x937700) is done here, inline.
 # No jump into the game's lookup routine and no hand-written return address (that is what crashed the recompiled build).
 'adrp x9,0x2209000', 'ldr x11,[x9,#0x9e8]',
 'ldr x10,[x11,#0x60]', 'ldr x9,[x11,#0x70]', 'cbz x10,{miss}', 'cbz x9,{miss}',
 'udiv x9,x8,x10', 'msub x9,x9,x10,x8',
 'ldr x11,[x11,#0x58]', 'ldr x11,[x11,x9,lsl #3]', 'cbz x11,{miss}',
 ('L', 'next'), 'ldr x11,[x11]', 'cbz x11,{miss}',
 'ldr x12,[x11,#8]', 'cmp x12,x8', 'b.ne {other}',
 'ldr x12,[x11,#0x10]', 'cmp x12,x8', 'b.ne {next}',
 'ldr x0,[x11,#0x18]', 'b {found}',
 ('L', 'other'), 'udiv x13,x12,x10', 'msub x12,x13,x10,x12', 'cmp x12,x9', 'b.eq {next}',
 ('L', 'miss'), 'mov x0,#0',
 ('L', 'found'),
 'cbz x0,{done}',
 'str x0,[sp]', 'mov x0,sp', 'add x1,sp,#8', 'bl @0x89a8e8',
 'b {loop}',
 ('L', 'done'),
 'ldr x8,[sp,#0x20]', 'add sp,sp,#0x30',
 # report "stored in slot 0" to the caller here, and point the routine's own result write at its scratch space,
 # then resume right after the hook exactly like the build that ran (item index 0 -> the routine's plain early exit)
 'adrp x9,0x1b90000', 'ldrb w9,[x9,#0xf41]', 'strb w9,[x8]', 'str wzr,[x8,#4]',
 'add x9,sp,#0x10', 'str x9,[sp,#8]',
 'mov x10,#0', 'b @0x8a25ec',
 ('L', 'norm'), 'b @0x8a25ec']
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
# the lookup this mirrors
for a_, t_ in ((0x937738, 'adrp x9, #0x2209000'), (0x93773c, 'add x9, x9, #0x9e8'), (0x937740, 'ldr x11, [x9]'), (0x937744, 'ldr x10, [x11, #0x60]'), (0x937748, 'ldr x9, [x11, #0x70]'),
               (0x937780, 'ldr x11, [x11, #0x58]'), (0x937784, 'ldr x11, [x11, x9, lsl #3]'), (0x93778c, 'ldr x11, [x11]'), (0x9377b4, 'ldr x12, [x11, #8]'), (0x9377a0, 'ldr x12, [x11, #0x10]'), (0x937820, 'ldr x0, [x11, #0x18]')): chk(a_, t_)
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
