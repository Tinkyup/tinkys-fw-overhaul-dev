"""Code patch 'Battalion Contracts' (v2): an item whose kind is 14 and whose 命中 field (+0x74, s16) is 1..255 is a
battalion contract; the value is the Legion.bin row number. Hook at 0x8A25E4 in 0x8A25C0(store, item, count, result),
the routine every item passes when it is put into the convoy / material stock (one instruction before the Mount Deeds
hook, so both patches can be installed). For a contract the patch gives the party `count` battalions through the
game's own 0x89AA88 (reads only the row byte at +0x10 of each entry, so a stand-in entry on the stack is passed) and
lets the routine return its "nothing stored" result."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Battalion Contracts'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x8a25e4
chk(SITE, 'ldrh w10, [x1]'); chk(0x8a25e8, 'str x8, [sp, #8]'); chk(0x8a25ec, 'cbz x10, #0x8a263c')
chk(0x8a25d8, 'stp x22, x21, [sp, #0xb0]'); chk(0x8a25dc, 'stp x20, x19, [sp, #0xc0]')
chk(0x8a2db4, 'adrp x8, #0x1b90000'); chk(0x8a2dbc, 'b #0x8a2648'); chk(0x8a2654, 'str w23, [x9, #4]'); chk(0x8a25d4, 'stp x24, x23, [sp, #0xa0]')
chk(0x89aa88, 'pacibsp '); chk(0x89aaa4, 'mov x19, x1'); chk(0x89aaa8, 'mov x20, x0'); chk(0x89aae4, 'ldr x8, [x20]')
chk(0x89aaf0, 'ldrb w8, [x8, #0x10]'); chk(0x89aad4, 'bl #0x942d60'); chk(0x942d78, 'ldrb w11, [x1]')
G = Gaps(0x800000, 0x900000)
items = [
 'ldrh w10,[x1]', 'cbz x10,{norm}',
 'adrp x9,0x216a000', 'ldr x9,[x9,#0x8b8]', 'ldr x9,[x9]', 'ldr x9,[x9,#0x40]', 'ldr x9,[x9,x10,lsl #3]',
 'cbz x9,{norm}', 'ldrb w11,[x9,#0x48]', 'cmp w11,#14', 'b.ne {norm}',
 'ldrsh w11,[x9,#0x74]', 'cmp w11,#0', 'b.le {norm}', 'cmp w11,#255', 'b.gt {norm}',
 'str x8,[sp,#8]', 'mov w20,w11', 'mov w19,w2', 'cmp w19,#1', 'b.lt {done}', 'mov w9,#20', 'cmp w19,w9', 'csel w19,w9,w19,gt',
 ('L', 'loop'),
 'sub sp,sp,#0x30', 'stp xzr,xzr,[sp]', 'stp xzr,xzr,[sp,#0x10]', 'strb w20,[sp,#0x10]',
 'mov x9,sp', 'str x9,[sp,#0x20]', 'add x0,sp,#0x20', 'add x1,sp,#0x28', 'bl @0x89aa88', 'add sp,sp,#0x30',
 'subs w19,w19,#1', 'b.gt {loop}',
 ('L', 'done'), 'mov w23,#0', 'b @0x8a2db4',   # report 'stored in slot 0' so the shop charges gold and stock
 ('L', 'norm'), 'b @0x8a25e8']
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
