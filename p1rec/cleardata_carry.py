"""Clear Data Carry-Over (owner 2026-12-01: "make the clear data carry over a boon switch as well"): no longer an optional
folder; the code is in the base IPS (Mods/exefs, in place, bak_carry/written.json) and every path goes through 'cdata',
which now also requires the boon 因果報酬_レベル_4章以降 >= 1 and 因果報酬_状態_4章以降 != 1 (Reward.bin kind 64,
carry_boon.py). Switch off -> no record is used anywhere (the game's own clear-data recruit with a slot is unchanged).
Earlier history: rebuilt 2026-11-30 after the owner's fresh Cai run.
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
- every call of the unit-from-person builders 0x6D9C40 (9 calls: script Join's find-or-create, route-start set-ups
  0x666800, 0x89BED0 / 0x89C030, the join prompt, the character creation) and 0x6D9E50 (2: the recruit routine,
  get-or-create 0x14CD2A0) goes through a wrapper that runs the builder and then merges the record the same way
  (owner's third test: Cai is made before the first map; Tialla and Pieter were fixed by the map hook). Wrappers at the
  call sites because the required 'Enemy Levels Whole Army' patch already hooks 0x6D9C40's entry.
  Parts 1-2 only; a record not higher than the new unit is skipped.
- guests (owner, 2026-11-30): a unit whose own character has no record takes the record of the character it borrows
  its look from (Person アセット流用), e.g. the Castor guest in Cai's early maps. Unit::Merge writes class and level
  (+0x190, +0x1F2) and the rest of the record, not the character (+0x188), so the guest stays the guest.
- command battles (owner, 2026-12-01): Script/cmdbtl AddTemporaryGuest / AddTemporaryUnit (natives 0xED0000 /
  0xECFE70) queue a request; its consumer 0x1051820 makes the unit at 0x1051990 with 0x6D8AD0(unit, person, level). That
  call goes through the same wrapper (merge the chosen roster's record when higher), e.g. PID_BD11_02_カストール in Cai's
  early command battle BD11_02 (アセット流用 PID_カストール). The CmdBtl.bin member lists (starting guests, sides A / B)
  are turned into the same request at 0xED3160, so they come through here too. Requests of type 1 (enemy side) are
  skipped, so an enemy copy of one of your characters never takes your record.
- record choice (owner, 2026-12-01): every route clear is searched (slots 1-9, the Part 3 clear included) and the
  character's highest-level record is used (the old rule took the roster with the highest average level, which could
  miss a unit). The Join(pid) stub hands ClearData::Join that record's slot; the recruit routine with no slot gets it too.
Records are not removed from the clear data."""
import os, glob, sys
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME = 'Clear Data Carry-Over'
import json, shutil
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
if os.path.isdir(R + NAME): shutil.rmtree(R + NAME)
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_carry/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
_cur = open(BP, 'rb').read(); RECS = {}; _p = 5
while _cur[_p:_p + 4] != b'EEOF':
    _a, _n = struct.unpack_from('>IH', _cur, _p); _p += 6; RECS[_a] = _cur[_p:_p + _n]; _p += _n
for _a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(_a, None)
def _wr(rs):
    o_ = bytearray(b'IPS32')
    for a_ in sorted(rs): o_ += struct.pack('>IH', a_, len(rs[a_])) + rs[a_]
    open(BP, 'wb').write(bytes(o_ + b'EEOF'))
_wr(RECS)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h or 0xFFFFFFFFFFFFFFFF
def mov64(r, v):
    out = ['movz x%d,#%#x' % (r, v & 0xffff)]
    for k in (1, 2, 3):
        w = (v >> (16 * k)) & 0xffff
        if w: out.append('movk x%d,#%#x,lsl #%d' % (r, w, 16 * k))
    return out
CLV, CST = fnv('因果報酬_レベル_4章以降'), fnv('因果報酬_状態_4章以降')
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
JOIN_CALL = 0x119e7a8; RECRUIT_TST = 0x1231d5c; SPAWN_CALL = 0x7430a8
TAIL = {0x89bf4c}
BSITES = {7183424: [6711700, 6712036, 6712304, 9027404, 9027664, 16291340, 16291428, 19078284, 19079476], 7183952: [19078776, 21812016],
          0x6d8ad0: [0x1051990]}   # command battle temporary units (AddTemporaryGuest / AddTemporaryUnit queue consumer 0x1051820)
for F, ss in BSITES.items():
    for a in ss: chk(a, ('b #0x%x' if a in TAIL else 'bl #0x%x') % F)
chk(SPAWN_CALL, 'bl #0x6d7a80'); chk(SPAWN_CALL + 4, 'ldr x8, [x20]'); chk(SPAWN_CALL + 0x10, 'ldrb w21, [x8, #0x30]')
chk(JOIN_CALL, 'bl #0x1231b80'); chk(JOIN_CALL - 8, 'mov w1, #4'); chk(JOIN_CALL + 4, 'cbz x0, #0x119e8d8')
chk(RECRUIT_TST, 'tst w1, #0xff'); chk(RECRUIT_TST + 4, 'b.eq #0x1231d88'); chk(0x1231d68, 'ldr x2, [x21]'); chk(0x1231d58, 'mov x21, x0')
chk(0x8f49b4, 'umaddl x8, w8, w9, x23'); chk(0x8f49b8, 'add x0, x8, #0x100'); chk(0x8fd5bc, 'ldr x9, [x0]')
G = Gaps(0x1400000, 0x1580000)   # 0x800000-0xa00000 is full since the code moved into the base IPS
items = [
 # ---- Join(pid) call site
 ('L', 'joinstub'),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]',
 'ldr x9,[sp,#0x10]', 'ldr x0,[x9]', 'cbz x0,{jnorm}', 'bl {best}', 'cbz x0,{jnorm}', 'cbz w1,{jnorm}', 'str w1,[sp,#0x20]',
 'bl {cdata}', 'cbz x0,{jnorm}', 'ldr w1,[sp,#0x20]',
 'ldr x9,[sp,#0x10]', 'ldr x2,[x9]', 'ldr w3,[sp,#0x18]', 'mov w4,wzr', 'bl @0x8f4970', 'cbnz x0,{jret}',
 ('L', 'jnorm'), 'ldp x0,x1,[sp,#0x10]', 'bl @0x1231b80',
 ('L', 'jret'), 'ldp x29,x30,[sp],#0x30', 'ret',
 # ---- recruit routine with no slot
 ('L', 'recstub'),
 'tst w1,#0xff', 'b.ne {rgo}',
 'stp x3,x30,[sp,#-0x10]!', 'mov x9,#0', 'mov w1,#0', 'ldr x0,[x21]', 'cbz x0,{rr}', 'bl {best}', 'mov x9,x0',
 ('L', 'rr'), 'ldp x3,x30,[sp],#0x10',
 'cbz x9,{rno}', 'cbz w1,{rno}',
 ('L', 'rgo'), 'b @0x1231d64',
 ('L', 'rno'), 'mov x0,x21', 'b @0x1231d88',
 # ---- map spawn of a Dispos row (0x743040): after the unit is made, a player-side row (軍 0) whose character is in
 # the chosen roster takes the record with the game's clear-data merge Unit::Merge 0x6E47A0(unit, record, 1) when the
 # record's level is higher. x19 = unit, x20 = row context ([x20] = Dispos row, +0x30 = 軍).
 ('L', 'spawnstub'),
 'stp x29,x30,[sp,#-0x10]!', 'mov x29,sp', 'bl @0x6d7a80',
 'ldr x8,[x20]', 'ldrb w8,[x8,#0x30]', 'cbnz w8,{sret}',
 'ldr x0,[x19,#0x188]', 'cbz x0,{sret}', 'bl {best}', 'cbz x0,{sret}',
 'ldrb w9,[x19,#0x1f2]', 'ldrb w10,[x0,#0x1f2]', 'cmp w9,w10', 'b.hs {sret}', 'mov x1,x0', 'mov x0,x19', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'sret'), 'ldp x29,x30,[sp],#0x10', 'ret',
 # ---- calls of the unit-from-person builder 0x6d9c40: run it, then merge the chosen roster's record if higher level
 # (call-site wrapper: the builder's own entry is hooked by the required 'Enemy Levels Whole Army' patch at 0x6D9C40)
 ('L', 'wrap6d9c40'),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl @0x6d9c40', 'str x0,[sp,#0x20]',
 'ldr x9,[sp,#0x10]', 'ldr x0,[x9,#0x188]', 'cbz x0,{fd6d9c40}', 'bl {best}', 'cbz x0,{fd6d9c40}',
 'ldr x9,[sp,#0x10]', 'ldrb w10,[x9,#0x1f2]', 'ldrb w11,[x0,#0x1f2]', 'cmp w10,w11', 'b.hs {fd6d9c40}', 'mov x1,x0', 'mov x0,x9', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'fd6d9c40'), 'ldr x0,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret',
 # ---- calls of the unit-from-person builder 0x6d9e50: run it, then merge the chosen roster's record if higher level
 # (call-site wrapper: the builder's own entry is hooked by the required 'Enemy Levels Whole Army' patch at 0x6D9C40)
 ('L', 'wrap6d9e50'),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl @0x6d9e50', 'str x0,[sp,#0x20]',
 'ldr x9,[sp,#0x10]', 'ldr x0,[x9,#0x188]', 'cbz x0,{fd6d9e50}', 'bl {best}', 'cbz x0,{fd6d9e50}',
 'ldr x9,[sp,#0x10]', 'ldrb w10,[x9,#0x1f2]', 'ldrb w11,[x0,#0x1f2]', 'cmp w10,w11', 'b.hs {fd6d9e50}', 'mov x1,x0', 'mov x0,x9', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'fd6d9e50'), 'ldr x0,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret',
 # ---- command battles (Script/cmdbtl, e.g. BD11_02 AddTemporaryGuest('PID_BD11_02_カストール')): the queued temporary
 # unit is made at 0x1051990 by 0x6d8ad0(unit, person, level); same merge as above (owner 2026-12-01: Castor in Cai's
 # early command battle did not join as clear data). x23 = the request (callee-saved, as at 0x105197C); its type (+0x40) 1
 # is the enemy side (force 1, 0x1051998) -> no merge; 0 = your side, 2 = ally (force 3), 3 = script guest (force 8).
 # The CmdBtl.bin member lists (starting guests 開始時ゲスト, sides A / B) become the same request at 0xED3160.
 ('L', 'wrap6d8ad0'),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl @0x6d8ad0', 'str x0,[sp,#0x20]',
 'ldr w9,[x23,#0x40]', 'cmp w9,#1', 'b.eq {fd6d8ad0}',
 'ldr x9,[sp,#0x10]', 'ldr x0,[x9,#0x188]', 'cbz x0,{fd6d8ad0}', 'bl {best}', 'cbz x0,{fd6d8ad0}',
 'ldr x9,[sp,#0x10]', 'ldrb w10,[x9,#0x1f2]', 'ldrb w11,[x0,#0x1f2]', 'cmp w10,w11', 'b.hs {fd6d8ad0}', 'mov x1,x0', 'mov x0,x9', 'mov w2,#1', 'bl @0x6e47a0',
 ('L', 'fd6d8ad0'), 'ldr x0,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret',
 # ---- look: x0 = roster, x1 = person -> record or 0. Tries the person, then the person it borrows its look from
 # (Person アセット流用, runtime person +0x270, followed to the end as the game does at 0x6DE658): map guests such as
 # PID_SC11_03_カストール (アセット流用 PID_カストール) find the real character's record.
 ('L', 'look'),
 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl @0x8fd4e0', 'cbnz x0,{lret}',
 'ldr x1,[sp,#0x18]',
 ('L', 'lup'), 'ldr x9,[x1,#0x270]', 'cbz x9,{lroot}', 'mov x1,x9', 'b {lup}',
 ('L', 'lroot'), 'ldr x9,[sp,#0x18]', 'cmp x1,x9', 'b.eq {lnone}', 'ldr x0,[sp,#0x10]', 'bl @0x8fd4e0', 'b {lret}',
 ('L', 'lnone'), 'mov x0,#0',
 ('L', 'lret'), 'ldp x29,x30,[sp],#0x20', 'ret',
 # ---- cdata: x0 = clear data or 0 (Parts 1 and 2 only; leaf, x8-x9)
 ('L', 'cdata'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp',
 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'cbz x8,{cdn}', 'ldr w9,[x8,#0x3c]', 'sub w9,w9,#1', 'cmp w9,#1', 'b.hi {cdn}'] + \
 mov64(9, CLV) + ['str x9,[sp,#0x10]', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10', 'bl @0x65cd00', 'cbz x0,{cdn}', 'ldr w9,[x0,#0x20]', 'cbz w9,{cdn}',
 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]'] + mov64(9, CST) + ['str x9,[sp,#0x10]', 'ldr x0,[x8,#0x30]', 'add x1,sp,#0x10',
 'bl @0x65cd00', 'cbz x0,{cdy}', 'ldr w9,[x0,#0x20]', 'cmp w9,#1', 'b.eq {cdn}',
 ('L', 'cdy'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]', 'ldr x0,[x8,#0xb0]', 'b {cdr}',
 ('L', 'cdn'), 'mov x0,#0', ('L', 'cdr'), 'ldp x29,x30,[sp],#0x20', 'ret',
 # ---- best: x0 = person -> x0 = that character's highest-level record over all 9 route clears (following its look
 # link like 'look'), w1 = its slot; 0 / 0 when none (owner 2026-12-01: search every clear, highest level wins)
 ('L', 'best'),
 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'str x23,[sp,#0x30]',
 'mov x19,x0', 'mov x21,#0', 'mov w22,#0', 'bl {cdata}', 'cbz x0,{bdone}', 'mov x20,x0', 'mov w23,#1',
 ('L', 'bl1'), 'mov w10,#0xd8', 'umaddl x0,w23,w10,x20', 'add x0,x0,#0x100', 'mov x1,x19', 'bl {look}', 'cbz x0,{bnx}',
 'cbz x21,{btk}', 'ldrb w9,[x0,#0x1f2]', 'ldrb w10,[x21,#0x1f2]', 'cmp w9,w10', 'b.ls {bnx}',
 ('L', 'btk'), 'mov x21,x0', 'mov w22,w23',
 ('L', 'bnx'), 'add w23,w23,#1', 'cmp w23,#9', 'b.ls {bl1}',
 ('L', 'bdone'), 'mov x0,x21', 'mov w1,w22', 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldr x23,[sp,#0x30]',
 'ldp x29,x30,[sp],#0x40', 'ret']
n0 = G.i; labels, code = G.assemble(items)
code[JOIN_CALL] = b(JOIN_CALL, labels['joinstub'], True)
code[RECRUIT_TST] = b(RECRUIT_TST, labels['recstub'], False)
code[SPAWN_CALL] = b(SPAWN_CALL, labels['spawnstub'], True)
for F, ss in BSITES.items():
    for a in ss: code[a] = b(a, labels['wrap%x' % F], a not in TAIL)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
show(dict(code), labels['wrap6d9c40'], 40); show(dict(code), labels['spawnstub'], 40); show(dict(code), labels['joinstub'], 40); show(dict(code), labels['recstub'], 20); show(dict(code), labels['best'], 60)
assert not any(a + 0x100 in RECS for a in code), 'site already patched in the base IPS'
RECS.update({a + 0x100: struct.pack('<I', w) for a, w in code.items()})
json.dump(sorted(a + 0x100 for a in code), open(WR, 'w')); _wr(RECS)
print(len(code), 'records (base IPS now %d), gaps' % len(RECS), G.i - n0)
