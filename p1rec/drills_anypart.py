"""Code patch 'Drills In Every Part' (v2). The sortie-planning menu (0x9CA980) adds three items; each item's check
routine starts its 'cannot use' flags with 0x400000 unless the current Part ([[0x220AB10]+0x3C]) is 2.
 1. Training Drills (0x959260): 0x95929C `csel w22, wzr, w22, eq` -> `mov w22, wzr`.
 2. Group Drills    (0x9598C0): 0x9598FC `csel w19, wzr, w19, eq` -> `mov w19, wzr`.
 3. Group Service: outside Part 2 the item is not put in the menu. The call that adds it (0x9CAB58 `bl 0x1714cc0`,
    x0 = menu, x1 = item) goes to a small routine instead: Part 2 -> tail call 0x1714CC0 as before; otherwise the
    freshly allocated item is handed back with the game's own release routine for that allocator (0x9CB050).
Other checks (used this chapter, nobody to train, restricted days) are untouched."""
import os, glob, sys, struct
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Drills In Every Part'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
os.makedirs(R + NAME + '/exefs', exist_ok=True)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
chk(0x959288, 'mov w22, #0x400000'); chk(0x959294, 'ldr w9, [x8, #0x3c]'); chk(0x959298, 'cmp w9, #2'); chk(0x95929c, 'csel w22, wzr, w22, eq')
chk(0x9598e8, 'mov w19, #0x400000'); chk(0x9598f4, 'ldr w8, [x8, #0x3c]'); chk(0x9598f8, 'cmp w8, #2'); chk(0x9598fc, 'csel w19, wzr, w19, eq')
# third item: allocated from [0x2169fa8] (x22), written, then added
chk(0x9cab0c, 'ldr x0, [x22]'); chk(0x9cab10, 'mov w1, #0x58'); chk(0x9cab1c, 'bl #0x652310'); chk(0x9cab20, 'mov x20, x0'); chk(0x9cab24, 'bl #0x959c00')
chk(0x9cab38, 'mov x1, x20'); chk(0x9cab50, 'mov x0, x19'); chk(0x9cab58, 'bl #0x1714cc0'); chk(0x9cab5c, 'ldp x20, x19, [sp, #0x40]')
# release routine: x0 = block -> free with the allocator of [0x2169fa8]
chk(0x9cb050, 'adrp x8, #0x2169000'); chk(0x9cb058, 'mov x1, x0'); chk(0x9cb05c, 'ldr x8, [x8, #0xfa8]'); chk(0x9cb060, 'ldr x8, [x8]'); chk(0x9cb078, 'b #0x1a42840')
SITE = 0x9cab58
items = ['adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{add}', 'ldr w8,[x8,#0x3c]', 'cmp w8,#2', 'b.eq {add}',
         'mov x0,x1', 'b @0x9cb050',
         ('L', 'add'), 'b @0x1714cc0']
G = Gaps(0x800000, 0x900000)
n0 = G.i
try: labels, code = G.assemble(items)
except Exception as e: print('assemble', e); raise
START = G.G[n0]
code[SITE] = b(SITE, START, True); code[0x95929c] = 0x2A1F03F6; code[0x9598fc] = 0x2A1F03F3
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records')
for a in sorted(code):
    v = code[a] if isinstance(code[a], int) else struct.unpack('<I', code[a])[0]
    i = next(md.disasm(struct.pack('<I', v), a)); print('%08x  %s %s' % (a, i.mnemonic, i.op_str))
