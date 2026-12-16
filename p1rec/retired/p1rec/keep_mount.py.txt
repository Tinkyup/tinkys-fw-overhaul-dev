"""Code patch 'Keep Own Mount' (reworked 2026-11-28 after a user's report on Cai's route).
The party mount-list sync 0x9480E0 runs when a unit changes force. It
 a) empties the unit's mount slot when the unit joins the army side and its mount is not in the list (0x9482D4), and
 b) hands the unit to the release routine 0x948FE0 when the unit is not on the army side (branches at 0x948148 and
    0x948170), which frees the list entry and empties the slot.
The mod's Dagda start-up moves the lords Absent -> Away and they re-enter by placement, so their mounts were dropped.
Earlier versions removed the slot-emptying call and the owner-clear INSIDE the release routine. But the release
routine is also what the stable menu, a mount swap and a class change use (ten callers), so mounts could no longer be
unassigned: a swapped-in mount was lost when the menu closed and a dismounted class still showed its mount.
Now the release routine is untouched. Only the sync is changed: a) the empty-slot call is removed as before, and
b) the two 'not on the army side' branches go to the routine's plain exit instead of to the release hand-off, so a
unit that merely changes force keeps its mount and its list entry. A unit with no force or with an empty slot still
reaches the release as in the game."""
import os, glob, struct, sys
sys.path.insert(0, "/home/claude/exefs"); os.chdir("/home/claude/exefs")
from gapasm import *
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
for f in glob.glob(R + 'Keep Own Mount/exefs/*.ips'): os.remove(f)
chk(0x9482d4, 'bl #0x6d4650'); chk(0x9482d8, 'ldp x20, x19, [sp, #0x20]'); chk(0x9482e4, 'retab ')
chk(0x948144, 'tst w9, w10'); chk(0x948148, 'b.ne #0x9481c0'); chk(0x94816c, 'ccmp w8, #0, #4, ls'); chk(0x948170, 'b.eq #0x9481c0')
chk(0x948130, 'cbz x8, #0x9481c0'); chk(0x948150, 'cbz x8, #0x9481c0'); chk(0x948178, 'cbz w8, #0x9481c0'); chk(0x9481d8, 'b #0x948fe0')
chk(0x949114, 'bl #0x6d4650'); chk(0x9490d4, 'tbnz w19, #0x1f, #0x94912c')          # release routine: left as the game has it
def retarget(a, to):
    w = struct.unpack('<I', bytes(mem[a:a + 4]))[0]; assert (w & 0xFF000010) == 0x54000000
    d = (to - a) >> 2; return (w & ~(0x7FFFF << 5)) | ((d & 0x7FFFF) << 5)
code = {0x9482d4: asm('nop'), 0x948148: retarget(0x948148, 0x9482d8), 0x948170: retarget(0x948170, 0x9482d8)}
for a, t in ((0x948148, 'b.ne #0x9482d8'), (0x948170, 'b.eq #0x9482d8')):
    v = code[a]; v = v if isinstance(v, int) else struct.unpack('<I', v)[0]
    i = next(md.disasm(struct.pack('<I', v), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (i.mnemonic, i.op_str)
U = used(); assert not any((a + k) in U for a in code for k in range(4))
write_ips('Keep Own Mount', code); print(len(code), 'records')
