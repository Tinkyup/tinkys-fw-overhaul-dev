"""Code patch 'Screen Space Reflections': one instruction. The post-process setup (0xBAC1A0) fetches the scene's
gfxa::SSRSetting ([[x27]+8]+0x30), reads its 'Enabled' parameter (override value +0x59 when +0x5A is set, else the
loaded value +0x78) and, when the bit is clear, takes the path without the SSR pass (0xBAC4A0). The constructor
(0xADF860) leaves Enabled false. 0xBAC3E0 `tbz w9, #0, #0xbac4a0` -> `nop` always takes the game's own SSR path
(TaskSSR, 'Lighting'/'SSR' shader, already loaded by 0xBAAE70). The null check on the setting (0xBAC3C4) stays.
Other SSR parameters (RenderResolution, RaySamplingCount, ...) keep the values the game loads."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Screen Space Reflections'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
chk(0xbac3c0, 'ldr x8, [x8, #0x30]'); chk(0xbac3c4, 'cbz x8, #0xbac4a0'); chk(0xbac3c8, 'ldrb w9, [x8, #0x5a]')
chk(0xbac3dc, 'ldrb w9, [x8, x9]'); chk(0xbac3e0, 'tbz w9, #0, #0xbac4a0'); chk(0xbac3e4, 'ldrb w9, [x8, #0x148]')
code = {0xbac3e0: 0xD503201F}
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'record')
