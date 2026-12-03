"""Owner 2026-12-02/03 (screenshot: Fabio's map unit-detail panel shows 1 personal row and 3 class-ability rows): the
ability panel of the unit-detail screens (Common_Skillinfo inside Common_UnitInfoDetail_L: Battle_UnitInfoDetail and
Common_UnitInfoScout) should show 3 personal rows and 4 class rows. Layout side: mkskillinfo.py (panes L_Person01 /
L_Person02 / L_Job03, tighter spacing).
Fill function 0x15B1D80 (callers 0x17289C4, 0x18623F4) builds a 4-entry table on the stack (stride 0x18):
  [sp+0x50] kind 10 'Person' count [sp+0x60] = w12 (1); [sp+0x68] kind 11 'Job' count [sp+0x78] = w10 (3);
  [sp+0x80] kind 12 'Ride' count [sp+0x90] = w12 (1); [sp+0x98] kind w12 (1) 'Equip' count [sp+0xa8] = 5.
For each entry it clears rows 'L_%s%02d' 0..count-1, then fills them through the skills-of-kind walk 0x6D9940 whose
callback 0x15DFA50 stops at the count; a row pane that does not exist is skipped (0x15B2220 checks the lookup), and at
the end it marks the alignment pane A_Skill dirty (0x56B600) so the rows are re-laid out.
Patch (base IPS, records in bak_skillinfo/written.json):
  0x15B1DB8 'mov w10,#3' -> 'mov w10,#4' (w10 is only stored to [sp+0x78] at 0x15B1DDC, then overwritten at 0x15B1DE8).
  0x15B1DD8 'str w12,[sp,#0x60]' -> b stub 'mov w16,#3; str w16,[sp,#0x60]; b 0x15B1DDC' (w12 stays 1 for the Ride count
      and the Equip kind; x16 is not used in 0x15B1D80).
Order of rows (real personal before display rows) is ability_views_code.py's walk change.
Owner 2026-12-03: empty L_Person01 / L_Person02 are hidden after the fill so the rows below move up (see COL below)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_skillinfo/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
def wr(rs):
    o = bytearray(b'IPS32')
    for a in sorted(rs): o += struct.pack('>IH', a, len(rs[a])) + bytes(rs[a])
    open(BP, 'wb').write(bytes(o + b'EEOF'))
wr(RECS)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm
from gapasm import *
# llvm-mc (gapasm.asm) is not installed on every PC: these words are hand-encoded and each is checked against capstone
ENC = {'mov w16,#3': (0x52800070, 'mov w16, #3'), 'str w16,[sp,#0x60]': (0xb90063f0, 'str w16, [sp, #0x60]'),
       'mov w10,#4': (0x5280008a, 'mov w10, #4')}
for t, (w, txt) in ENC.items():
    i = next(md.disasm(struct.pack('<I', w), 0)); assert (i.mnemonic + ' ' + i.op_str) == txt, (t, i.mnemonic, i.op_str)
_asm = gapasm.asm
gapasm.asm = lambda t: ENC[t][0] if t in ENC else _asm(t)
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
JOB, PER = 0x15b1db8, 0x15b1dd8
chk(0x15b1dac, 'mov w8, #0xa'); chk(0x15b1db0, 'mov w9, #0xb'); chk(0x15b1db4, 'mov w12, #1'); chk(JOB, 'mov w10, #3')
chk(0x15b1dc0, 'strb w8, [sp, #0x50]'); chk(0x15b1dcc, 'strb w9, [sp, #0x68]')
chk(PER, 'str w12, [sp, #0x60]'); chk(0x15b1ddc, 'str w10, [sp, #0x78]'); chk(0x15b1de0, 'str w12, [sp, #0x90]')
chk(0x15b1de8, 'sub x10, x29, #0x30'); chk(0x15b1df4, 'strb w12, [sp, #0x98]'); chk(0x15b1e04, 'mov w9, #5')
chk(0x15b1e80, 'ldr w8, [x20, #0x10]'); chk(0x15dfa5c, 'ldr w8, [x9, #0x10]')          # the clear loop / callback read the counts
FN = list(md.disasm(bytes(mem[0x15b1d80:0x15b2214]), 0x15b1d80))
assert not any(re.search(r'\b[xw]16\b', i.op_str) for i in FN), 'x16 used in 0x15B1D80'
assert not any(re.search(r'\b[xw]10\b', i.op_str) for i in FN if 0x15b1ddc < i.address < 0x15b1de8), 'w10 read before 0x15B1DE8'
for h in (JOB, PER): assert cover(h) is None, hex(h)
G = Gaps(0x1500000, 0x1600000)
labels, code = G.assemble([('L', 'ST'), 'mov w16,#3', 'str w16,[sp,#0x60]', 'b @0x15b1ddc'])
code[JOB] = gapasm.asm('mov w10,#4')
code[PER] = b(PER, labels['ST'], False)
# ---- owner 2026-12-03: empty extra personal rows collapse. After the Person entry (table offset [sp+8] == 0) the walk's
# row counter [x29-0x18] holds how many personal rows were filled (0x15B2110 zeroes it, callback 0x15DFA50 counts).
# L_Person01 / L_Person02 get pane visibility = (row index < count) through 0x1593C40(panel [sp], pane name, on): it
# finds the pane under the panel's root (0x15924E0) and sets pane flag bit 0 (+0x58). The alignment's child test
# 0x56C520 leaves out panes without bit 0 (0x56C724 / 0x56C844 / 0x56CAD0 / 0x56CADC), so the rows below move up.
# L_Person00 is left as the game draws it (empty when the unit has no personal, as before).
COL = 0x15b1e64
chk(COL, 'ldr x11, [sp, #8]'); chk(0x15b1e68, 'add x11, x11, #0x18'); chk(0x15b2110, 'stur wzr, [x29, #-0x18]')
chk(0x15b216c, 'sub x8, x29, #0x18'); chk(0x15b1e2c, 'str x0, [sp]'); chk(0x1593d0c, 'ldrb w8, [x0, #0x58]')
chk(0x1593d10, 'bfxil w8, w19, #0, #1'); chk(0x56c5d0, 'ldrb w22, [x20, #0x58]')
assert cover(COL) is None
def data(bs):
    g = G.G[G.i]; G.i += 1; bs = bs.ljust(28, b'\0'); assert len(bs) <= 28
    for k in range(7):
        assert struct.unpack_from('<I', mem, g + 4 * k)[0] == 0; code[g + 4 * k] = struct.unpack_from('<I', bs, 4 * k)[0]
    return g
N1 = data(b'L_Person01\0'); N2 = data(b'L_Person02\0')
it = [('L', 'CH'), 'ldr x11,[sp,#8]', 'cbnz x11,{CHx}', 'ldur w9,[x29,#-0x18]', 'ldr x0,[sp]',
      'sub sp,sp,#0x20', 'str x0,[sp]', 'str w9,[sp,#8]']
for k, nm in ((1, N1), (2, N2)):
    it += (['ldr x0,[sp]', 'ldr w9,[sp,#8]'] if k == 2 else []) + \
          ['adrp x1,%#x' % (nm & ~0xfff), 'add x1,x1,#%#x' % (nm & 0xfff), 'cmp w9,#%d' % k, 'cset w2,gt', 'bl @0x1593c40']
it += ['add sp,sp,#0x20', 'ldr x11,[sp,#8]', ('L', 'CHx'), 'b @0x15b1e68']
l2, c2 = G.assemble(it); code.update(c2); labels.update(l2)
code[COL] = b(COL, labels['CH'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(labels['ST']), 'collapse', hex(labels['CH']), 'names', hex(N1), hex(N2), 'words', len(new))
for a in sorted(code):
    if a in (N1, N2) or N1 < a < N1 + 28 or N2 < a < N2 + 28: continue
    i = next(md.disasm(struct.pack('<I', code[a]), a)); print('  %08x %s %s' % (a, i.mnemonic, i.op_str))
