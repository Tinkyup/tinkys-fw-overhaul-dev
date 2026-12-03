"""Code patch 'Screen Space Reflections Max Quality': two instructions in the SSR path of the post-process setup
(0xBAC1A0), used together with 'Screen Space Reflections'.
 - RenderResolution: 0xBAC480 `ldr w9, [x8, x9]` -> `mov w9, #3`. The code accepts 0..3 = 25% / 50% / 75% / 100% of
   the screen; the constructor default is 1 (50%). 3 is the highest value the code handles.
 - RaySamplingCount: 0xBACAA4 `ldr w25, [x8, x11]` -> `mov w25, #64`. Constructor default 32. The code has no upper
   limit for it (the number goes straight to the shader), so this is double the default, not a known maximum.
Both replace a load into the same register the game's instruction wrote; nothing else changes."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Screen Space Reflections Max Quality'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
chk(0xbac474, 'csel x9, x15, x9, ne'); chk(0xbac480, 'ldr w9, [x8, x9]'); chk(0xbac484, 'cmp w9, #1'); chk(0xbac57c, 'cmp w9, #2'); chk(0xbac584, 'cmp w9, #3')
chk(0xbac41c, 'csel x11, x11, x9, ne'); chk(0xbacaa4, 'ldr w25, [x8, x11]'); chk(0xbacaa8, 'mov w11, #0xf4')
code = {0xbac480: 0x52800069, 0xbacaa4: 0x52800819}
for a, t in ((0xbac480, ('mov', 'w9, #3')), (0xbacaa4, ('mov', 'w25, #0x40'))):
    i = next(md.disasm(struct.pack('<I', code[a]), a)); assert (i.mnemonic, i.op_str) == t, (i.mnemonic, i.op_str)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records')
