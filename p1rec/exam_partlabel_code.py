"""Owner 2026-12-03 (screenshot after the 0x96A958 fix): the NG+ Part 1 master exam is unlocked, but the panel still shows
'Salvation Arc' in red. Code 0x16F0CD0-0x16F0D60 (exam / class info panel): Part 3 -> animation 'LvOff' (0x1B1D2D8); other
Parts, rank 4 / 5 (+0x60 & 0xFE == 4) -> 'LvOnPart1_2' (0x1B02118, the part-requirement label); other ranks -> 0x16F0DA0.
Patch: 0x16F0D30 'adrp x1, 0x1B02000' -> b ST. ST reads the rank's permission variable the way 0x96A964-0x96A9A8 does
(table 0x1B70CD4 -> registry 0x9B0840 -> variable store 0x65CD00, value +0x20): set (the NG+ stub sets 兵種_許可_最上 / 神将)
-> 'LvOff' (as in Part 3); not set / missing -> 'LvOnPart1_2' (the game's label). Then the game's 0x16F0D38.
After 0x16F0D38 only x19-x21 (callee-saved) and the frame are used, and the function saves x30, so ST may call.
Base IPS, in place, records in p1rec/bak_partlabel/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_partlabel/'; os.makedirs(BK, exist_ok=True)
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
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
HK = 0x16f0d30
for a, t in ((0x16f0d08, 'ldr w8, [x8, #0x3c]'), (0x16f0d0c, 'cmp w8, #3'), (0x16f0d14, 'adrp x1, #0x1b1d000'), (0x16f0d18, 'add x1, x1, #0x2d8'),
             (0x16f0d20, 'ldrb w8, [x20, #0x60]'), (0x16f0d24, 'and w9, w8, #0xfe'), (0x16f0d28, 'cmp w9, #4'), (0x16f0d2c, 'b.ne #0x16f0da0'),
             (HK, 'adrp x1, #0x1b02000'), (0x16f0d34, 'add x1, x1, #0x118'), (0x16f0d38, 'mov x0, x21'), (0x16f0d3c, 'bl #0x1595a70'),
             (0x16f0d40, 'ldrb w8, [x20, #0x60]'), (0x96a964, 'adrp x9, #0x1b70000'), (0x96a968, 'add x9, x9, #0xcd4'),
             (0x96a970, 'ldur w0, [x8, #-4]'), (0x96a974, 'bl #0x9b0840'), (0x96a978, 'mov x1, x0'), (0x96a99c, 'bl #0x65cd00')):
    chk(a, t)
assert mem[0x1b1d2d8:0x1b1d2de] == b'LvOff\0' and mem[0x1b02118:0x1b02124] == b'LvOnPart1_2\0'
assert struct.unpack_from('<5I', mem, 0x1b70cd4) == (0x1e, 0x1f, 0x20, 0x21, 0x22)
# registers after 0x16F0D38 up to the epilogue: only x19 / x20 / x21 / x8-x10 / x0-x1 written before read
FN = list(md.disasm(bytes(mem[0x16f0d38:0x16f0da0]), 0x16f0d38))
hits = [(i.address, i.mnemonic) for i in FN if re.search(r'\b[xw](2[2-8]|1[0-8])\b', i.op_str)]
assert hits == [(0x16f0d4c, 'adrp'), (0x16f0d50, 'add'), (0x16f0d5c, 'csel'), (0x16f0d90, 'ldp')], hits   # x10 written first; x22 epilogue restore
assert cover(HK) is None
it = [('L', 'ST'), 'ldrb w8,[x20,#0x60]', 'adrp x9,0x1b70000', 'add x9,x9,#0xcd4', 'add x8,x9,w8,uxtw #2', 'ldur w0,[x8,#-4]',
      'bl @0x9b0840', 'mov x1,x0', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{LK}', 'ldr x0,[x8,#0x30]', 'bl @0x65cd00',
      'cbz x0,{LK}', 'ldr w8,[x0,#0x20]', 'cbz w8,{LK}',
      'adrp x1,0x1b1d000', 'add x1,x1,#0x2d8', 'b @0x16f0d38',
      ('L', 'LK'), 'adrp x1,0x1b02000', 'add x1,x1,#0x118', 'b @0x16f0d38']
G = Gaps(0x1800000, 0x1c00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['ST'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(labels['ST']), 'words', len(new))
