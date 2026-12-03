"""Code patch 'Clear Data Carry-Over' (optional folder), rebuilt 2026-11-30 after the owner's fresh Cai run.
Owner's test save (fresh Cai route, Part 1 Chapter 1, map SC11_01): the clear data was there (86 records, Cai / Tialla
/ Pieter at Lv 50) but the army held Lv 1 Cai, Tialla and Pieter and nothing else: the old chapter-change hook
(0x7187EC) joined and merged nobody, so it is dropped.
Now the join itself takes the record, the way the game's own clear-data recruit does:
- script command Join(pid) (0x119E5A0) creates its unit with 0x1231B80 (find the character's unit, else a fresh one at
  the Person level). Its call at 0x119E7A8 goes through a stub that first tries ClearData::Join 0x8F4970(clear data,
  slot, person, force 4, 0); if that returns a unit it is used, else the original call runs.
- the recruit routine 0x1231D40 (used by the scout, 0xF89548 / 0xF8AF9C) already calls ClearData::Join when it is given
  a slot; when it is given none (w1 == 0) the stub supplies the slot below.
Slot (owner's rule): in Parts 1 and 2 only (state [0x220AB10]+0x3C), of the eight route clears (slots 1-8; 9 = Part 3
not used) the non-empty roster with the highest average level (sum of record levels / count, compared without
division). No slot -> the game's normal join. ClearData::Join itself does nothing for a character who already has a
unit on the player side (0x8F4550: lookup with mask 0xF1) or who is not in that roster, so the normal join runs then.
Roster of slot n: [[0x220AB10]+0xB0] + n*0xD8 + 0x100: records base / end (0x8B0 each, level +0x1F2); the game's own
lookup 0x8FD4E0 indexes the same base. - map spawn 0x743040 (the chapter's Dispos rows; fresh Cai route: SC11_01 Hero = Cai, Friends = Pieter, Tialla, 軍 0):
  its unit-from-row call at 0x7430A8 goes through a stub; for a 軍 0 row whose character is in the chosen roster at a
  higher level, the new unit takes the record with Unit::Merge 0x6E47A0(unit, record, 1). Owner's second test save:
  Cai Lv 1 from that spawn, the Join hook alone never saw him.
Records are not removed from the clear data."""
import os, glob, sys
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Clear Data Carry-Over'
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
JOIN_CALL = 0x119e7a8; RECRUIT_TST = 0x1231d5c; SPAWN_CALL = 0x7430a8
chk(SPAWN_CALL, 'bl #0x6d7a80'); chk(SPAWN_CALL + 4, 'ldr x8, [x20]'); chk(SPAWN_CALL + 0x10, 'ldrb w21, [x8, #0x30]')
chk(JOIN_CALL, 'bl #0x1231b80'); chk(JOIN_CALL - 8, 'mov w1, #4'); chk(JOIN_CALL + 4, 'cbz x0, #0x119e8d8')
chk(RECRUIT_TST, 'tst w1, #0xff'); chk(RECRUIT_TST + 4, 'b.eq #0x1231d88'); chk(0x1231d68, 'ldr x2, [x21]'); chk(0x1231d58, 'mov x21, x0')
chk(0x8f49b4, 'umaddl x8, w8, w9, x23'); chk(0x8f49b8, 'add x0, x8, #0x100'); chk(0x8fd5bc, 'ldr x9, [x0]')
G = Gaps(0x800000, 0xa00000)
items = [
 # ---- Join(pid) call site
 ('L', 'joinstub'),
 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]',
 'bl {ctx}', 'cbz x0,{jnorm}', 'cbz w1,{jnorm}',
 'ldr x9,[sp,#0x10]', 'ldr x2,[x9]', 'cbz x2,{jnorm}', 'ldr w3,[sp,#0x18]', 'mov w4,wzr', 'bl @0x8f4970', 'cbnz x0,{jret}',
 ('L', 'jnorm'), 'ldp x0,x1,[sp,#0x10]', 'bl @0x1231b80',
 ('L', 'jret'), 'ldp x29,x30,[sp],#0x20', 'ret',
 # ---- recruit routine with no slot
 ('L', 'recstub'),
 'tst w1,#0xff', 'b.ne {rgo}',
 'stp x3,x30,[sp,#-0x10]!', 'bl {ctx}', 'mov x9,x0', 'ldp x3,x30,[sp],#0x10',
 'cbz x9,{rno}', 'cbz w1,{rno}',
 ('L', 'rgo'), 'b @0x1231d64',
 ('L', 'rno'), 'mov x0,x21', 'b @0x1231d88',
 # ---- map spawn of a Dispos row (0x743040): after the unit is made, a player-side row (軍 0) whose character is in
 # the chosen roster takes the record with the game's clear-data merge Unit::Merge 0x6E47A0(unit, record, 1) when the
 # record's level is higher. x19 = unit, x20 = row context ([x20] = Dispos row, +0x30 = 軍).
 ('L', 'spawnstub'),
 'stp x29,x30,[sp,#-0x10]!', 'mov x29,sp', 'bl @0x6d7a80',
 'ldr x8,[x20]', 'ldrb w8,[x8,#0x30]', 'cbnz w8,{sret}',
 'bl {ctx}', 'cbz x0,{sret}', 'cbz w1,{sret}',
 'mov w10,#0xd8', 'umaddl x0,w1,w10,x0', 'add x0,x0,#0x100', 'ldr x1,[x19,#0x188]', 'cbz x1,{sret}', 'bl @0x8fd4e0', 'cbz x0,{sret}',
 'ldrb w9,[x19,#0x1f2]', 'ldrb w10,[x0,#0x1f2]', 'cmp w9,w10', 'b.hs {sret}', 'mov x1,x0', 'mov x0,x19', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'sret'), 'ldp x29,x30,[sp],#0x10', 'ret',
 # ---- ctx: x0 = clear data or 0, w1 = chosen slot or 0 (leaf, x8-x17 only)
 ('L', 'ctx'),
 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{cnone}', 'ldr w9,[x8,#0x3c]', 'sub w9,w9,#1', 'cmp w9,#1', 'b.hi {cnone}',
 'ldr x0,[x8,#0xb0]', 'cbz x0,{cnone}',
 'mov w1,#0', 'mov x13,#0', 'mov w14,#0', 'mov w15,#1',
 ('L', 'cs'),
 'mov w10,#0xd8', 'umaddl x8,w15,w10,x0', 'ldp x9,x10,[x8,#0x100]', 'mov x11,#0', 'mov w12,#0',
 ('L', 'cl'),
 'cmp x9,x10', 'b.hs {cdn}', 'ldrb w16,[x9,#0x1f2]', 'add x11,x11,x16', 'add w12,w12,#1', 'add x9,x9,#0x8b0', 'b {cl}',
 ('L', 'cdn'),
 'cbz w12,{cn}', 'mul x16,x11,x14', 'mul x17,x13,x12', 'cmp x16,x17', 'b.hi {ct}', 'cbnz w14,{cn}',
 ('L', 'ct'), 'mov x13,x11', 'mov w14,w12', 'mov w1,w15',
 ('L', 'cn'), 'add w15,w15,#1', 'cmp w15,#8', 'b.ls {cs}', 'ret',
 ('L', 'cnone'), 'mov x0,#0', 'mov w1,#0', 'ret']
n0 = G.i; labels, code = G.assemble(items)
code[JOIN_CALL] = b(JOIN_CALL, labels['joinstub'], True)
code[RECRUIT_TST] = b(RECRUIT_TST, labels['recstub'], False)
code[SPAWN_CALL] = b(SPAWN_CALL, labels['spawnstub'], True)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
show(dict(code), labels['spawnstub'], 40); show(dict(code), labels['joinstub'], 40); show(dict(code), labels['recstub'], 20); show(dict(code), labels['ctx'], 60)
write_ips(NAME, code); print(len(code), 'records, gaps', G.i - n0)
