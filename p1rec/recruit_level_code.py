"""Always-on code patch (Mods/exefs), owner's option 2 (2026-11-30): recruits always join at their own level (Person
固定成長, which the pack sets to 1 for every recruit), never at the chapter's recruit level.
Found: the chapter's recruit level is 0x717EE0 = BattleField.bin 勧誘 of the current map (or the army base level when 0)
+ variable 自成_スカウト_レベル差. Two join routines use it:
- 0x6D9E50 (unit from person, used by find-or-create 0x1231D40): asks 0x717EE0 when no level is passed and then
  ignores the Person level fields whenever that is non-zero -> 0x6D9E78 'bl 0x717ee0' becomes 'mov w0,#0', so the
  Person fields decide (固定成長, else army level + 相対成長, at least 最低成長: the game's own rule).
- 0xF895B0 (join with the 'Level up and recruit' / 'Recruit as is' prompt, MID_Joyn_AutoGrow_Confirm): builds the unit
  at its own level and only offers the level-up when 0x717EE0 is higher -> 0xF8961C 'b.le 0xf896a8' becomes
  'b 0xf896a8' (always the 'as is' path, no prompt).
Clear-data joins (0x6DD200) are left alone. Records are set in the current base IPS (idempotent: re-running replaces
them). Backup of the IPS before the first run: p1rec/bak_reclevel/base.ips."""
import os, sys, struct, shutil
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
P = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_reclevel/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(P, BK + 'base.ips')
cur = open(P, 'rb').read(); recs = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; recs[a] = cur[p:p + n]; p += n
chk(0x6d9e78, 'bl #0x717ee0'); chk(0xf8961c, 'b.le #0xf896a8'); chk(0xf89614, 'bl #0x717ee0')
code = {0x6d9e78: asm('mov w0,#0'), 0xf8961c: b(0xf8961c, 0xf896a8, False)}
for a in code: assert not any(a <= r - 0x100 < a + 4 or r - 0x100 <= a < r - 0x100 + len(v) for r, v in recs.items() if r - 0x100 not in code), hex(a)
recs.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
ips = bytearray(b'IPS32')
for a in sorted(recs): ips += struct.pack('>IH', a, len(recs[a])) + recs[a]
ips += b'EEOF'; open(P, 'wb').write(ips)
for a, w in code.items(): print(hex(a), next(md.disasm(struct.pack('<I', w), a)).mnemonic, next(md.disasm(struct.pack('<I', w), a)).op_str)
print(len(recs), 'records ->', len(ips), 'bytes')
