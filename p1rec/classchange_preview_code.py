"""Always-on code patch (Mods/exefs), owner 2026-12-01: master and divine classes get a preview model in the class change
screen in Parts 1 and 2 (the pack lists every class in every unit's Part 1 default class list, Person.bin 前期デフォルト兵種).
Found: the class change menu (ClassChangeJobMenu) has four places that test the class's rank (Job ランク, +0x31: & 0xFE == 4,
i.e. rank 4 master / 5 divine) and then require the Part ([0x220AB10]+0x3C) to be 3, otherwise take the other path:
  0x16E99F8 (0x16E98B0, the item refresh: Part 3 path builds the preview with 0x15BA6C0(.., menu+0xCE0, menu+0x430, ..),
            the other path calls 0x15BC850(.., menu+0xCE0) instead),
  0x16E9E64 and 0x16EA024 (flags passed on to the same refresh), 0x16EAE18 (0x16EAD80: class info panel L_ClassInfo,
            then 0x15BA6C0).
Each 'b.ne' (taken when the Part is not 3) becomes 'nop', so ranks 4-5 are handled as in Part 3 in every Part. The level
text check at 0x16F0D08 (LvOn / LvOnPart1_2) is left as it is. Records set in the current base IPS (idempotent).
Owner 2026-12-03 (preview model still empty in Parts 1-2 on the reclass and exam screens): those four only change the 2D
panel (0x15BA6C0 / 0x15BC850 / 0x15BC580 fill the layout). The 3D model is shown by the ClassExaminer scene: 0x149BF30
(examiner, job; reached from the scene callbacks 0x149A1B4, 0x149F1A0, 0x149F4A4, 0x149F7A4; both menus use
ClassExaminerUtil) writes the character object's visible byte [x19+8]+0x121: 0 when the status (0x96A7C0) gives
(flags & 0xBC1) == 0x100, else 1, except rank 4 / 5 classes, which get 0 unless Part == 3 (0x149C0B4 / 0x149C0B8 /
0x149C0BC 'b.ne 0x149C084'). Fifth record: 0x149C0BC -> nop, so ranks 4 / 5 get 1 in every Part as in Part 3 (the status
hide case stays). Found by a read-only trace, re-checked here.
Backup before the first run: p1rec/bak_ccpreview/base.ips."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_ccpreview/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
SITES = {0x16e99f8: 'b.ne #0x16e9ae0', 0x16e9e64: 'b.ne #0x16e9cd4', 0x16ea024: 'b.ne #0x16e9f30', 0x16eae18: 'b.ne #0x16eaf8c',
         0x149c0bc: 'b.ne #0x149c084'}
chk(0x149c098, 'ldrb w8, [x20, #0x31]'); chk(0x149c0a0, 'cmp w8, #4'); chk(0x149c0b4, 'ldr w8, [x8, #0x3c]')
chk(0x149c0c0, 'b #0x149c0e0'); chk(0x149c0e8, 'mov w9, #1'); chk(0x149c0ec, 'strb w9, [x8, #0x121]'); chk(0x149c08c, 'mov w9, wzr')
for a, t in SITES.items():
    chk(a, t); chk(a - 4, 'cmp w8, #3')
code = {a: asm('nop') for a in SITES}
for a in code: assert not any(a <= r - 0x100 < a + 4 or r - 0x100 <= a < r - 0x100 + len(v) for r, v in recs.items() if r - 0x100 not in code), hex(a)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
ips = bytearray(b'IPS32')
for a in sorted(recs): ips += struct.pack('>IH', a, len(recs[a])) + recs[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
print(len(recs), 'records ->', len(ips), 'bytes')
