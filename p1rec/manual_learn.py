"""Code patch 'Authority Manuals': one instruction. The use-16 items (dark-magic archives / tomes) add their 付与スキル
to the unit as a private skill (0x6CC220, the unit's third saved skill list) - but only when 0x84A3A0 says the unit can
take it, and that routine ends by requiring the skill to have a linked spell item (skill data +0x240 != 0). Authority
arts have none, so Tialla's manuals were greyed out. 0x84A4AC `cset w0, ne` -> `mov w0, #1` drops that last
requirement; the checks before it (unit barred from the skill, already has it) stay. 0x84A3A0 has two callers, the
use-16 "can use" test (0x6EAFB4) and the use-16 effect (0x8BA4FC); every use-16 item in the game has a linked item."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Authority Manuals'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
chk(0x84a4a4, 'ldr x8, [x8, #0x240]'); chk(0x84a4a8, 'cmp x8, #0'); chk(0x84a4ac, 'cset w0, ne'); chk(0x84a4b0, 'ret ')
chk(0x6eafb4, 'bl #0x84a3a0'); chk(0x8ba4fc, 'bl #0x84a3a0'); chk(0x8bacc8, 'b #0x6cc220')
import callers as C
assert sorted(C.callers(0x84a3a0)) == [0x6eafb4, 0x8ba4fc]
code = {0x84a4ac: 0x52800020}
i = next(md.disasm(struct.pack('<I', code[0x84a4ac]), 0x84a4ac)); assert (i.mnemonic, i.op_str) == ('mov', 'w0, #1')
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'record')
