"""Code patch 'Drill Level Formula': Training Drills target level (0x9595C0) becomes
floor(sum of the 3 highest unit levels / 5) + 0, clamped 1..99 (game: floor(sum of top 12 / 12) - 2).
 - 0x9597D0 `ldrsw x8, [x0, #0x20]` (拠点_軍針_鍛錬_上位人数) -> `mov x8, #3`
 - 0x95983C `ldr w19, [x0, #0x20]`  (拠点_軍針_鍛錬_レベル差)  -> `mov w19, wzr`
 - 0x959884 `udiv w8, w21, w20` (sum / number summed) -> `bl` to a leaf routine: mov w8,#5; udiv w8,w21,w8; ret
   (x30 is reloaded from the frame right after, at 0x959890)."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = "Drill Level Formula"; TOP, DIV, DIFF = 3, 3, 0
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
chk(0x9597d0, 'ldrsw x8, [x0, #0x20]'); chk(0x9597d4, 'cmp x20, x8'); chk(0x95983c, 'ldr w19, [x0, #0x20]')
chk(0x959884, 'udiv w8, w21, w20'); chk(0x959888, 'ldp x22, x21, [sp, #0x80]'); chk(0x959890, 'ldp x29, x30, [sp, #0x60]'); chk(0x959898, 'add w8, w8, w19')
G = Gaps(0x800000, 0x900000); n0 = G.i
code = {}
if DIV != TOP: labels, code = G.assemble(['mov w8,#%d' % DIV, 'udiv w8,w21,w8', 'ret']); START = G.G[n0]
def one(t):
    r = asm(t); return r if isinstance(r, int) else (r[0] if isinstance(r[0], int) else struct.unpack('<I', bytes(r[:4]))[0])
code[0x9597d0] = one('mov x8,#%d' % TOP); code[0x95983c] = one('mov w19,wzr' if DIFF == 0 else 'mov w19,#%d' % DIFF)
if DIV != TOP: code[0x959884] = b(0x959884, START, True)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records')
for a in sorted(code):
    v = code[a] if isinstance(code[a], int) else struct.unpack('<I', code[a])[0]
    i = next(md.disasm(struct.pack('<I', v), a)); print('%08x  %s %s' % (a, i.mnemonic, i.op_str))
