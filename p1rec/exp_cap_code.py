"""Always-on code patch (Mods/exefs), owner 2026-12-01: no EXP lock in early chapters.
Found: the EXP gain routine 0x8050D0 reads variable index 0x40 (0x9B0840(0x40) -> registry 0x2234ED0 + 0x40*16, whose
name, set by the static init at 0x9B0F98, is 成長制限_レベル, Variable.bin default 0). When that variable is non-zero, the
gain is cut so the unit's total EXP never passes the total for that level (Growth.bin EID_ユニットレベル table at 0x2219A18):
a unit already above that level gets 0. The story sets it in early chapters, so units carried in above it got no EXP.
Patch: 0x8053B8 'cbz w9, #0x805408' (skip the cap when the variable is 0) -> 'b #0x805408' (always skip); same for the two
other readers 0x8CD4F8 and 0xED4A24 (added 2026-12-01 after the owner's test). Records set in
the current base IPS (idempotent). Backup before the first run: p1rec/bak_expcap/base.ips."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_expcap/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
chk(0x8053b8, 'cbz w9, #0x805408'); chk(0x8053b0, 'ldr w9, [x0, #0x20]')
# owner's test 2026-12-01 (still no EXP in Dietrich's first battle, lock 成長制限_レベル = 19 in the save): two more routines
# read the same variable (index 0x40) and cut the gain the same way: 0x8CD4A0 (cbz at 0x8CD4F8 -> 0x8CD540) and 0xED49D0
# (cbz at 0xED4A24 -> 0xED4A6C); both now always skip as well.
chk(0x8cd4f8, 'cbz w9, #0x8cd540'); chk(0x8cd4f4, 'ldr w9, [x0, #0x20]'); chk(0x8cd4d0, 'mov w0, #0x40')
chk(0xed4a24, 'cbz w9, #0xed4a6c'); chk(0xed4a20, 'ldr w9, [x0, #0x20]'); chk(0xed4a00, 'mov w0, #0x40')
code = {0x8053b8: b(0x8053b8, 0x805408, False), 0x8cd4f8: b(0x8cd4f8, 0x8cd540, False), 0xed4a24: b(0xed4a24, 0xed4a6c, False)}
for a in code: assert not any(a <= r - 0x100 < a + 4 or r - 0x100 <= a < r - 0x100 + len(v) for r, v in recs.items() if r - 0x100 not in code), hex(a)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
ips = bytearray(b'IPS32')
for a in sorted(recs): ips += struct.pack('>IH', a, len(recs[a])) + recs[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
print(len(recs), 'records ->', len(ips), 'bytes')
