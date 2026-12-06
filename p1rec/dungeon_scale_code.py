"""Owner 2026-12-06: "Can you make the static level encounters scale as well" (dungeon visits outside the listed story
chapters). Traced (CHANGES "Dungeon enemy levels traced"): the dungeon level is 0xE00BA0(row, route, part, chapter): a
matching 条件 entry -> army base + that entry's 相対レベル; else part 0 / 1 / 2 -> the fixed 0部 / 1部 / 2部 (row +0x50..+0x52),
part 3 -> army base + the row's single 相対レベル (row +0x53) when it is >= -99. Enemies then get that level + their own
相対成長 (builder 0xCC6F50, cap already patched).
Patch (base IPS, in place; records in p1rec/bak_dgscale/written.json, first-run IPS backup base.ips):
  0xE00C90 'mov w21, wzr' (first instruction of the no-match fallback; reached from 0xE00C58 'cbz x8' and by falling
  through 0xE00C8C) -> b ST.
  ST: Original Difficulty ON (fwsw.sw_sub key 6章以降, result in w16; preserves every other register) -> the game's path
  (mov w21, wzr; b 0xE00C94). OFF: w8 = s8 [row + 0x53]; < -99 -> the game's path; else w21 = army base
  ([[0x220AB10]+0x44], 0 without a state) + w8 -> 0xE00CF8 (the function's return with the level). So every dungeon visit
  uses Part 3's rule; Part 3 itself gives the same result as before; listed story visits keep their own entries.
  x16 is not used in 0xE00BA0 (checked); x30 is restored from the function's own frame at 0xE00D08.
In-place script: run it again after any script that rebuilds the IPS from an older backup."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_dgscale/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/exefs'); sys.path.insert(0, '/home/claude/p1rec'); os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
HK = 0xe00c90
for a, t in ((0xe00c58, 'cbz x8, #0xe00c90'), (0xe00c8c, 'tbnz w22, #0, #0xe00cf8'), (HK, 'mov w21, wzr'),
             (0xe00c94, 'cmp w20, #1'), (0xe00cc0, 'ldrsb w8, [x19, #0x53]'), (0xe00cc4, 'cmn w8, #0x63'),
             (0xe00cf0, 'ldr w9, [x9, #0x44]'), (0xe00cf8, 'mov w8, w21'), (0xe00d08, 'ldp x29, x30, [sp, #0x20]'),
             (0xe00ba8, 'stp x29, x30, [sp, #0x20]'), (0xf7b8a8, 'bl #0xe00ba0')):
    chk(a, t)
for i in md.disasm(bytes(mem[0xe00ba0:0xe00d14]), 0xe00ba0):
    assert 'x16' not in i.op_str and 'w16' not in i.op_str, hex(i.address)
assert cover(HK) is None
it = [('L', 'ST'), 'bl {SW}', 'cbnz w16,{van}', 'ldrsb w8,[x19,#0x53]', 'cmn w8,#0x63', 'b.lt {van}',
      'mov w9,#0', 'adrp x10,0x220a000', 'ldr x10,[x10,#0xb10]', 'cbz x10,{add}', 'ldr w9,[x10,#0x44]',
      ('L', 'add'), 'add w21,w9,w8', 'b @0xe00cf8',
      ('L', 'van'), 'mov w21,wzr', 'b @0xe00c94'] + fwsw.sw_sub('SW', fwsw.DIFF)
G = fwsw.make_gaps2(gapasm)(0x1700000, 0x1a00000)
labels, code = G.assemble(it)
code[HK] = b(HK, labels['ST'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('stub', hex(labels['ST']), 'words', len(new))
