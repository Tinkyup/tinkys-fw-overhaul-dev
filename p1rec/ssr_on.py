"""Code patch 'Screen Space Reflections': one instruction. The post-process setup (0xBAC1A0) fetches the scene's
gfxa::SSRSetting ([[x27]+8]+0x30), reads its 'Enabled' parameter (override value +0x59 when +0x5A is set, else the
loaded value +0x78) and, when the bit is clear, takes the path without the SSR pass (0xBAC4A0). The constructor
(0xADF860) leaves Enabled false. 0xBAC3E0 `tbz w9, #0, #0xbac4a0` -> `nop` always takes the game's own SSR path
(TaskSSR, 'Lighting'/'SSR' shader, already loaded by 0xBAAE70). The null check on the setting (0xBAC3C4) stays.
Other SSR parameters (RenderResolution, RaySamplingCount, ...) keep the values the game loads.
Also adds the water reflection draw call the TaskSSR draw leaves out (see the 2026-12-06 note below)."""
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
# 2026-12-04 (owner: "no visible change"): the scene settings (romfs Graphics/Settings/**/*.set, MessagePack, group 'SSR')
# already enable SSR in 52 scenes (32 Btl, 5 Dng, 13 Hub incl. Hub_000, 2 Ptd), each with its own RayMaxDistanceWorld
# (50-150, 120 most common); 2 Btl set it false, every other scene leaves it unset. So the NOP only changes scenes
# without their own SSR values, and there the engine defaults apply: RayMaxDistanceWorld 10.0 (constructor 0xADF860,
# 'mov w8, #0x41200000' at 0xADFA04 -> +0x168; mapped by type against the files' values: +0xC8 RenderResolution 1,
# +0x118 GlosinessClip 0.0, +0x168 RayMaxDistanceWorld 10.0, +0x1B8 RaySamplingCount 32, +0x208 DepthCompareBias 0.03).
# Default raised to 100.0 (the game's scenes use 50-150); no SSR-enabled scene relies on the default (all 52 set it).
chk(0xadfa04, 'mov w8, #0x41200000'); chk(0xadfa20, 'str w8, [x19, #0x168]')
code[0xadfa04] = 0x52A85908   # movz w8, #0x42c8, lsl #16 = 100.0f
i = next(md.disasm(struct.pack('<I', code[0xadfa04]), 0xadfa04)); assert (i.mnemonic, i.op_str) == ('mov', 'w8, #0x42c80000'), (i.mnemonic, i.op_str)
# 2026-12-06 (owner: water SSR does not work; compared with a working PC-runtime mod): the TaskSSR draw (0xB92AA0) runs the
# collector 0xA86500 on the selected-model list ([x26+0x58], pass 'SSR' looked up at 0xB92FA0) and destroys the filter
# (0xB92FD4-0xB93008), but never calls the dispatcher 0xA86A90 that draws the collected surfaces, so MapWater_ssr never
# runs. Every other caller of the collector does collect -> filter cleanup -> dispatcher(list, context), e.g.
# 0xB6FBCC/0xB6FC04, 0xB7E83C/0xB7E874. Added here after the cleanup (all three cleanup paths meet at 0xB9300C):
# 0xB9300C `ldr x0,[x21,#8]` -> b stub: x0 = [x26+0x58], x1 = x21 (the render context, [x21] = command list as used at
# 0xB92F74), bl 0xA86A90, the replaced load, back. x21/x26 are callee-saved; no caller-saved register is live there
# (the cleanup call just before already clobbers them, and 0xB9300C reloads x0).
chk(0xb92fa4, 'ldr x26, [sp, #0x10]'); chk(0xb92fc8, 'ldr x8, [x26, #0x58]'); chk(0xb92fcc, 'mov x0, x8'); chk(0xb92fd0, 'bl #0xa86500')
chk(0xb92fe8, 'cbz x0, #0xb9300c'); chk(0xb93008, 'blr x8'); chk(0xb9300c, 'ldr x0, [x21, #8]'); chk(0xb93010, 'bl #0x5f1f0')
chk(0xb92f74, 'ldr x0, [x21]'); chk(0xa86a90, 'pacibsp ')
sys.path.insert(0, '/home/claude/p1rec'); import gapasm, fwsw
G = fwsw.make_gaps2(gapasm)(0x1900000, 0x1a00000)   # 0x1790000-0x1870000 has no 7-word gap left
n0 = G.i
_, st = G.assemble(['ldr x0,[x26,#0x58]', 'mov x1,x21', 'bl @0xa86a90', 'ldr x0,[x21,#8]', 'b @0xb93010'])
code.update(st); code[0xb9300c] = b(0xb9300c, G.G[n0], False)
print('water dispatch stub at', hex(G.G[n0]))
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records')
