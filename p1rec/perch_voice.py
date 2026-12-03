"""Code patch 'Perch Voices': the perch plays the cue V_PTV_<voice>_Bird for the visiting unit (0x14C67F0; the name is
built at 0x14C6820 and dropped when the sound data has no such cue). Units the game never sent to the perch have no
_Bird cue. The patch replaces the name-building call with a small routine: build the _Bird name; if that cue does
not exist, try the unit's own numbered clips V_PTV_<voice>_16, _17, _08, _07 (the numbers the game's bird greetings
and happy lines use most) and hand back the first that exists. The game's code after the call is unchanged, and
it picks the facial expression from the number of the clip that played (施設_PTV表情), as it does for its own units.
The routine is an ordinary function (own frame, saves what it uses) called with bl, nothing else is redirected."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Perch Voices'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
SITE = 0x14c6820
chk(0x14c6814, 'ldr x1, [x0, #0x20]'); chk(0x14c6818, 'adrp x0, #0x1adb000'); chk(0x14c681c, 'add x0, x0, #0x8c3'); chk(SITE, 'bl #0x7abde0')
chk(0x14c6824, 'adrp x8, #0x216b000'); chk(0x14c6828, 'mov x20, x0'); chk(0x14c682c, 'ldr x8, [x8, #0x4a8]'); chk(0x14c6830, 'ldr x0, [x8]')
chk(0x14c6838, 'mov x1, x20'); chk(0x14c683c, 'bl #0xa488e0'); chk(0x14c6840, 'tbz w0, #0, #0x14c6870')
assert bytes(mem[0x1adb8c3:0x1adb8c3 + 14]) == b'V_PTV_%s_Bird\0' and bytes(mem[0x1af1c69:0x1af1c69 + 14]) == b'V_PTV_%s_%02d\0'
chk(0x1621c68, 'adrp x0, #0x1b1c000'); chk(0x1621c70, 'mov w2, w20'); chk(0x1621c74, 'bl #0x7abde0')   # same formatter with (fmt, string, number)
EXISTS = ['adrp x8,0x216b000', 'ldr x8,[x8,#0x4a8]', 'ldr x0,[x8]', 'cbz x0,{out}', 'mov x1,x20', 'bl @0xa488e0', 'and w0,w0,#1', 'cbnz w0,{out}']
items = ['stp x29,x30,[sp,#-0x20]!', 'stp x19,x20,[sp,#0x10]', 'mov x29,sp', 'mov x19,x1',
         'bl @0x7abde0', 'mov x20,x0'] + EXISTS
for n in (16, 17, 8, 7):
    items += ['adrp x0,0x1af1000', 'add x0,x0,#0xc69', 'mov x1,x19', 'mov w2,#%d' % n, 'bl @0x7abde0', 'mov x20,x0'] + EXISTS
items += ['adrp x0,0x1adb000', 'add x0,x0,#0x8c3', 'mov x1,x19', 'bl @0x7abde0', 'mov x20,x0',
          ('L', 'out'), 'mov x0,x20', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret']
G = Gaps(0x800000, 0x900000)
n0 = G.i; labels, code = G.assemble(items); START = G.G[n0]
code[SITE] = b(SITE, START, True)
i = next(md.disasm(struct.pack('<I', code[SITE]), SITE)); assert i.mnemonic == 'bl' and int(i.op_str[1:], 16) == START
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
