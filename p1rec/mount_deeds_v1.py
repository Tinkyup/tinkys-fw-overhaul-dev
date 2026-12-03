"""Code patch 'Mount Deeds': an item whose kind is 14 and whose four bonus fields at +0x6C..+0x73 hold a non-zero
64-bit value is a mount deed. When the game sorts such an item into the convoy (0x8B6AD0), the patch looks the value up
as a mount key (fnv1_64 of the RID name, RideData map at [0x22099E8], lookup body of 0x937700), gives the party a new
mount of that kind through the game's own routine 0x89A8E8, and empties the item slot."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Mount Deeds'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x8b6ae4
chk(0x8b6ae0, 'ldrh w8, [x0]'); chk(SITE, 'cbz x8, #0x8b6afc'); chk(0x8b6ae8, 'tbz w2, #0, #0x8b6b04'); chk(0x8b6afc, 'mov w19, wzr')
chk(0x8b6b3c, 'ldr x10, [x10, #0x8b8]'); chk(0x8b6b44, 'ldr x10, [x10, #0x40]'); chk(0x8b6b4c, 'ldrb w11, [x8, #0x49]')
chk(0x937734, 'cbz x8, #0x937810'); chk(0x937738, 'adrp x9, #0x2209000'); chk(0x937814, 'ldp x29, x30, [sp, #0x10]'); chk(0x93781c, 'retab ')
chk(0x937704, 'sub sp, sp, #0x20'); chk(0x937708, 'stp x29, x30, [sp, #0x10]'); chk(0x93770c, 'add x29, sp, #0x10')
chk(0x89a8e8, 'pacibsp '); chk(0x89a91c, 'mov x19, x1'); chk(0x89a920, 'mov x20, x0')
G = Gaps()
items = [
 'cbnz x8,{have}', 'b @0x8b6afc',
 ('L', 'have'),
 'adrp x9,0x216a000', 'ldr x9,[x9,#0x8b8]', 'ldr x9,[x9]', 'ldr x9,[x9,#0x40]', 'ldr x9,[x9,x8,lsl #3]',
 'cbz x9,{norm}', 'ldrb w10,[x9,#0x48]', 'cmp w10,#14', 'b.ne {norm}',
 'ldur x10,[x9,#0x6c]', 'cbz x10,{norm}',
 'str xzr,[x0]',                       # the deed itself is used up
 'mov x8,x10',
 ('L', 'adrsite'), 'nop', 'pacibsp', 'sub sp,sp,#0x20', 'stp x29,x30,[sp,#0x10]', 'add x29,sp,#0x10', 'b @0x937734',
 ('L', 'back'),
 'cbz x0,{done}',
 'sub sp,sp,#0x10', 'str x0,[sp]', 'mov x0,sp', 'add x1,sp,#8', 'bl @0x89a8e8', 'add sp,sp,#0x10',
 ('L', 'done'), 'b @0x8b6afc',
 ('L', 'norm'), 'b @0x8b6ae8']
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
d = labels['back'] - labels['adrsite']; assert -(1 << 20) <= d < (1 << 20), hex(d)
code[labels['adrsite']] = 0x10000000 | ((d & 3) << 29) | (((d >> 2) & 0x7FFFF) << 5) | 30
chk2 = next(md.disasm(struct.pack('<I', code[labels['adrsite']]), labels['adrsite'])); assert chk2.mnemonic == 'adr' and int(chk2.op_str.split('#')[1], 16) == labels['back'], chk2.op_str
code[SITE] = b(SITE, START, False)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
