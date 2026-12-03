"""Owner 2026-12-03 (exam levels, "Yes, in code"): the NG+ exam level change (orpheus_roam_code.py writes 兵種_レベル_* at
hub load) is lost after a save load: those variables are in Variable.bin section ゲーム, which the save does not keep (user's
NG+ save set: 0 of 420 ゲーム variables stored), so until the hub stub runs again the exams need the normal levels.
Fix in code: the three reads of the level value go through CAP, which returns min(value, 1) when the saved NG+ switch
FW_周回 (moved to section 状況 by var_ng_saved.py) is 1, else the value unchanged:
  0x676BA0 'ldr w0, [x0, #0x20]'   in 0x676B50 (level for a rank; exam rate 0x96A5EC)
  0x6E6A58 'ldr w8, [x0, #0x20]'   in 0x6E68A0 (class list builder)
  0x15BBC34 'ldr w19, [x0, #0x20]' in 0x15BB540 (UI)
Each site -> b STk: 'ldr w16, [x0, #0x20]', 'bl CAP', 'mov wD, w16', 'b site+4'. x16 / x17 are not used in those functions;
each saves x30 in its frame, so the bl is safe. CAP saves x0-x15 / x17 / x18 and x29 / x30, looks FW_周回 up in the variable
store ([[0x220AB10]+0x30], 0x65CD00, key = FNV-1 64 of the name, as the hub stub does), restores and returns. A missing
variable or no game state -> value unchanged.
Base IPS, in place, records in p1rec/bak_examlv/written.json (first-run IPS backup base.ips). Order: re-run after any script
that rebuilds the base IPS from an older backup."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_examlv/'; os.makedirs(BK, exist_ok=True)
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
def fnv(s):
    h = 0xcbf29ce484222325
    for c in s.encode(): h = ((h * 0x100000001b3) & (2 ** 64 - 1)) ^ c
    return h or 2 ** 64 - 1
def mov64(r, v):
    return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, (v >> s) & 0xffff, s) for s in (16, 32, 48)]
SITES = [(0x676ba0, 'w0', 0x676b50, 0x676bb4), (0x6e6a58, 'w8', 0x6e68a0, 0x6e6b98), (0x15bbc34, 'w19', 0x15bb540, 0x15bc104)]
for a, d, lo, hi in SITES:
    chk(a, 'ldr %s, [x0, #0x20]' % d); assert cover(a) is None, hex(a)
    FN = list(md.disasm(bytes(mem[lo:hi]), lo))
    assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in FN), hex(lo)
    assert FN[0].mnemonic == 'pacibsp' and any(i.mnemonic == 'retab' for i in FN), hex(lo)
# the three are the readers of the rank -> level-variable table 0x1B70CC0 (0x23..0x27 = 兵種_レベル_下級..神将)
assert struct.unpack_from('<5I', mem, 0x1b70cc0) == (0x23, 0x24, 0x25, 0x26, 0x27)
chk(0x676b64, 'adrp x8, #0x1b70000'); chk(0x6e69c8, 'adrp x28, #0x1b70000'); chk(0x15bbbf4, 'adrp x9, #0x1b70000')
chk(0x676b98, 'bl #0x65cd00'); chk(0x6e6a50, 'bl #0x65cd00'); chk(0x15bbc2c, 'bl #0x65cd00')
SV = [('x0', 'x1', 0x10), ('x2', 'x3', 0x20), ('x4', 'x5', 0x30), ('x6', 'x7', 0x40), ('x8', 'x9', 0x50), ('x10', 'x11', 0x60),
      ('x12', 'x13', 0x70), ('x14', 'x15', 0x80), ('x17', 'x18', 0x90)]
CAP = [('L', 'CAP'), 'stp x29,x30,[sp,#-0xc0]!', 'mov x29,sp'] + ['stp %s,%s,[sp,#%#x]' % s for s in SV] + [
       'str x16,[sp,#0xa0]',
       'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{CAPo}'] + mov64(9, fnv('FW_周回')) + [
       'str x9,[sp,#0xb0]', 'str xzr,[sp,#0xb8]', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0xb0', 'bl @0x65cd00', 'cbz x0,{CAPo}',
       'ldr w9,[x0,#0x20]', 'cbz w9,{CAPo}',
       'ldr w16,[sp,#0xa0]', 'mov w9,#1', 'cmp w16,#1', 'csel w16,w16,w9,lt', 'str x16,[sp,#0xa0]',
       ('L', 'CAPo'), 'ldr x16,[sp,#0xa0]'] + ['ldp %s,%s,[sp,#%#x]' % s for s in SV] + ['ldp x29,x30,[sp],#0xc0', 'ret']
items = []
for k, (a, d, lo, hi) in enumerate(SITES):
    items += [('L', 'ST%d' % k), 'ldr w16,[x0,#0x20]', 'bl {CAP}', 'mov %s,w16' % d, 'b @%#x' % (a + 4)]
items += CAP
G = Gaps(0x1800000, 0x1c00000)
labels, code = G.assemble(items)
for k, (a, d, lo, hi) in enumerate(SITES): code[a] = b(a, labels['ST%d' % k], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('CAP', hex(labels['CAP']), 'stubs', [hex(labels['ST%d' % k]) for k in range(3)], 'words', len(new))
