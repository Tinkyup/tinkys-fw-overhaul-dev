"""Code patch 'Battalion Contracts': an item whose kind is 14 and whose 命中 field (+0x74, s16) is above 0 is a battalion
contract; the value is the Legion.bin row number. When the game sorts such an item into the convoy (0x8B6AD0), the patch
gives the party that battalion through the game's own routine 0x89AA88 (which reads only the row byte at +0x10 of each
entry, so a stand-in entry on the stack is passed) and empties the item slot. Hooks 0x8B6AE0, one instruction before
the Mount Deeds hook (0x8B6AE4), so both patches can be installed together."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Battalion Contracts'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x8b6ae0
chk(SITE, 'ldrh w8, [x0]'); chk(0x8b6ae4, 'cbz x8, #0x8b6afc'); chk(0x8b6afc, 'mov w19, wzr'); chk(0x8b6b00, 'b #0x8b6c6c')
chk(0x8b6b3c, 'ldr x10, [x10, #0x8b8]'); chk(0x8b6b44, 'ldr x10, [x10, #0x40]')
chk(0x89aa88, 'pacibsp '); chk(0x89aaa4, 'mov x19, x1'); chk(0x89aaa8, 'mov x20, x0'); chk(0x89aae4, 'ldr x8, [x20]')
chk(0x89aaf0, 'ldrb w8, [x8, #0x10]'); chk(0x89aad4, 'bl #0x942d60'); chk(0x942d78, 'ldrb w11, [x1]')
G = Gaps()
items = [
 'ldrh w8,[x0]', 'cbz x8,{norm}',
 'adrp x9,0x216a000', 'ldr x9,[x9,#0x8b8]', 'ldr x9,[x9]', 'ldr x9,[x9,#0x40]', 'ldr x9,[x9,x8,lsl #3]',
 'cbz x9,{norm}', 'ldrb w10,[x9,#0x48]', 'cmp w10,#14', 'b.ne {norm}',
 'ldrsh w10,[x9,#0x74]', 'cmp w10,#0', 'b.le {norm}', 'cmp w10,#255', 'b.gt {norm}',
 'str xzr,[x0]',                       # the contract itself is used up
 'sub sp,sp,#0x30', 'stp xzr,xzr,[sp]', 'stp xzr,xzr,[sp,#0x10]', 'strb w10,[sp,#0x10]',
 'mov x9,sp', 'str x9,[sp,#0x20]', 'add x0,sp,#0x20', 'add x1,sp,#0x28', 'bl @0x89aa88', 'add sp,sp,#0x30',
 'b @0x8b6afc',
 ('L', 'norm'), 'b @0x8b6ae4']
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
