"""Lyrah's Beckoning, code part (owner 2026-12-02, approved plan; data: build_beckon.py).
Hooks (base IPS; every record this script writes is listed in bak_beckon/written.json and removed on re-run):
  0x729240 'bl 0x84CF60' (map phase start: ProcMapSeqPhase jump, label 0; map state [0x220A338], phase byte +0x18)
  0x7296DC 'bl 0x84CF60' (map phase end: label 1)
  -> stub: BK(start = 1 / 0), then the original call with the same x0 / w1.
BK:
  1. Phase start and phase == 0 (Player Phase): each ally-army (force 3, green) unit with marker SID_[e]FW_誘引4 is removed
     from the map (fallback: script native Delete(int) 0x11A4B90: force 9, no death scene); with marker 3 it gets marker 4
     (Poison-type lethal phase-start damage, also added to the skill set +0x6D0 so the next ally phase start sees it
     without waiting for a rebuild); 2 -> 3; 1 -> 2. (Script Die(int) 0x11A4A10 -> 0x11A46F0 needs a running script
     thread: it reads the thread's context [+0x1120] without a null check, so it is not called from here.) Markers are checked and added in the unit's equipped list (+0x550; add = 0x8535A0,
     as elite_code.py does).
  2. Every phase start / end: if no ally-army unit has a marker (one at a time), the first enemy (force 1, then 2 = neutral / third army) unit
     whose skill set (+0x6D0, the set the game's own natives test, check 0x8534F0) has the status SID_[e]FW_誘引 and
     not SID_撃破対象 (boss) gets marker 1 and is moved to the ally army (script native Transfer(int, int) 0x119E1B0,
     force 3). Only one unit per call. (Before 2026-12-02 evening: ally = 2, which is the neutral army.)
Units: army list head [[[0x220A350]+0x38] + force*0x18 + 0x87BE0], next = unit+0x1B0, valid while +0x188 != 0,
index = byte +0x828 (0 = none) (as GetFirstIndex 0x1197140 / GetNextIndex 0x1197190). Skill handles: FNV-1 64 of the
SID (the game's 0x7AC700) -> 0x849560 (Skill index, low 12 bits; 0 = not found -> nothing is done)."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_beckon/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
HOOKS = {0x729240: 1, 0x7296dc: 0}; ORIG = 0x84cf60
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
for h in HOOKS: assert cover(h) is None, hex(h)
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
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
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
for h in HOOKS: chk(h, 'bl #0x84cf60')
chk(0x72923c, 'mov w1, wzr'); chk(0x7296d8, 'mov w1, #1')
chk(0x7291f4, 'adrp x19, #0x220a000'); chk(0x7291f8, 'add x19, x19, #0x338')
chk(0x11e0ff0, 'adrp x8, #0x220a000'); chk(0x11e0ff4, 'add x8, x8, #0x338'); chk(0x11e1000, 'ldrb w0, [x8, #0x18]')
chk(0x119714c, 'adrp x8, #0x220a000'); chk(0x1197158, 'ldr x8, [x8, #0x350]'); chk(0x119715c, 'ldr x8, [x8, #0x38]')
chk(0x1197168, 'ldr x8, [x9, #0x7be0]'); chk(0x1197170, 'ldr x9, [x8, #0x188]'); chk(0x1197178, 'ldrb w8, [x8, #0x828]')
chk(0x11971b4, 'ldr x8, [x0, #0x1b0]'); chk(0x11971ac, 'bl #0x6ec380')
chk(0x119e1b0, 'tbnz w0, #0x1f, #0x119e32c'); chk(0x119e1d4, 'mov w20, w1'); chk(0x11a4b90, 'tbnz w0, #0x1f, #0x11a4cec')
chk(0xecca00, 'add x0, x22, #0x6d0'); chk(0xecca08, 'bl #0x8534f0'); chk(0xecc9fc, 'bl #0x849560')
# part 3 call targets (checked against the game code)
chk(0x76ed60, 'cbz x1, #0x76f034'); chk(0x76ed68, 'cbz x0, #0x76ef28'); chk(0x76ef28, 'cbz x2, #0x76ef70')
chk(0x76ef30, 'ldr x1, [x2, #0x250]'); chk(0x76ef40, 'bl #0x6e18c0'); chk(0x6e1900, 'str x21, [x19, #0x198]')
chk(0x6dec54, 'ldr x2, [x0, #0x198]'); chk(0x6dec64, 'ldr x2, [x0, #0x190]'); chk(0x6dcf60, 'ldrsh w9, [x19, #0x1ec]')
chk(0x11e0fe0, 'ldrh w0, [x8, #0x1a]'); chk(0x677188, 'adrp x8, #0x2209000'); chk(0x67718c, 'add x8, x8, #0xa00')
chk(0x849574, 'ldr x10, [x11, #0x60]'); chk(0x8495b0, 'ldr x11, [x11, #0x58]'); chk(0x849650, 'ldr x8, [x11, #0x18]')
sys.path.insert(0, '/home/claude/p1rec'); import gapasm, fwsw
G = fwsw.make_gaps2(gapasm)(0x1400000, 0x1700000)   # 2026-12-06 (Lyrah part 4): whole free gaps; 7-word gaps ran out
# Army numbers (owner 2026-12-02: the moved foe showed a yellow bar): 0x1867C58 picks the bar colour from the unit's
# army byte ([unit+0x1B8]+0x10): 0 Color_Player, 2 Color_Third (yellow, neutrals), 3 Color_Ally (green), else Color_Enemy.
ALLY, THIRD = 3, 2
chk(0x75f420, 'strb w8, [x19, #0x829]'); chk(0x75f424, 'ldr w8, [x22, #0x1c8]'); chk(0x75f438, 'bl #0x6cc220'); chk(0x75f2ec, 'adrp x22, #0x216b000'); chk(0x75f2f0, 'ldr x22, [x22, #0x370]')
# Exit effect: 0x772840 (unit with +0x829 leaves) takes the person's 帰還エフェクト; persons without one get the game's own Bmap_Summon_Destory (0x1B2E4BE)
chk(0x772840, 'ldr x2, [x8, #0x2a0]'); chk(0x76d0b4, 'adrp x20, #0x1b2e000'); chk(0x76d0b8, 'add x20, x20, #0x4be')
ST, BOSS = fnv('SID_[e]FW_誘引'), fnv('SID_撃破対象'); MK = [fnv('SID_[e]FW_誘引%d' % i) for i in (1, 2, 3, 4)]
items = []
for h, flag in HOOKS.items():
    n = 'S%x' % h
    items += [('L', n), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'mov w0,#%d' % flag, 'bl {BK}',
              'mov w0,#%d' % flag, 'ldr x1,[sp,#0x10]', 'bl {MD}',
              'mov w0,#%d' % flag, 'ldr x1,[sp,#0x10]', 'bl {LD}',
              'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'b @%#x' % ORIG]
# helpers
HH = [('L', 'H'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'str wzr,[sp,#0x18]', 'add x0,sp,#0x18',
      'add x1,sp,#0x10', 'bl @0x849560', 'ldr w0,[sp,#0x18]', 'and w0,w0,#0xfff', 'ldp x29,x30,[sp],#0x20', 'ret']
HAS = [('L', 'HAS'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x1,sp,#0x10', 'bl @0x8534f0',
       'and w0,w0,#1', 'ldp x29,x30,[sp],#0x20', 'ret']
ADD = [('L', 'ADD'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x550', 'add x1,sp,#0x10',
       'mov w2,#1', 'bl @0x8535a0', 'ldp x29,x30,[sp],#0x20', 'ret']
# BK (owner 2026-12-02 evening: "Beckoning target doesn't die after 3 turns"): the earlier countdown kept skill markers
# in the unit's equipped list (+0x550), which the game rebuilds (Transfer / refills), so the markers were lost and nothing
# counted. Now the beckoned unit's index (+0x828) and its turns left are kept in the variables FW_誘引I / FW_誘引T
# (Variable.bin end section; mars_dragon_data.py adds them). One beckoned unit at a time.
#  - Player Phase start of turn 1: FW_誘引T = 0 (new map).
#  - Player Phase start with FW_誘引T > 0: the unit (0x6EC380(&index)) still in the ally army (3) -> FW_誘引T - 1; at 0 it is
#    removed: script native Delete(int) 0x11A4B90. Unit gone or not ally any more -> FW_誘引T = 0.
#  - Every phase start / end with FW_誘引T == 0: the first enemy (army 1, then 2 = neutral) on the map whose skill set
#    (+0x6D0) has SID_[e]FW_誘引 and not SID_撃破対象 -> Transfer(index, 3) 0x119E1B0; FW_誘引I = its index (read again after
#    Transfer), FW_誘引T = 4: it is removed at the 4th Player Phase start after it joined (3 full turns on your side).
# BK frame: 0x10.. x19-x26, 0x60 hS, 0x64 hB, 0x78 lookup byte
VI_, VT_ = fnv('FW_誘引I'), fnv('FW_誘引T')
B = [('L', 'BK'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
     'stp x23,x24,[sp,#0x30]', 'stp x25,x26,[sp,#0x40]', 'mov w25,w0',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{out}', 'ldrb w26,[x8,#0x18]', 'ldrh w22,[x8,#0x1a]',
     'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{out}', 'ldr x8,[x8,#0x38]', 'cbz x8,{out}', 'add x24,x8,#0x80,lsl #12']
for off, v in ((0x60, ST), (0x64, BOSS)):
    B += mov64(0, v) + ['bl {H}', 'cbz w0,{out}', 'str w0,[sp,#%#x]' % off]
B += mov64(0, VI_) + ['bl {VG}', 'cbz x0,{out}', 'mov x20,x0'] + mov64(0, VT_) + ['bl {VG}', 'cbz x0,{out}', 'mov x19,x0']
# x19 = FW_誘引T entry, x20 = FW_誘引I entry (value +0x20)
B += ['cbz w25,{P2}', 'cbnz w26,{P2}', 'cmp w22,#1', 'b.ne {P1}', 'str wzr,[x19,#0x20]', 'b {P2}',
      ('L', 'P1'), 'ldr w8,[x19,#0x20]', 'cmp w8,#0', 'b.le {P2}',
      'ldr w8,[x20,#0x20]', 'strb w8,[sp,#0x78]', 'add x0,sp,#0x78', 'bl @0x6ec380', 'cbz x0,{Pz}',
      'ldr x8,[x0,#0x188]', 'cbz x8,{Pz}', 'ldr x8,[x0,#0x1b8]', 'cbz x8,{Pz}', 'ldrb w8,[x8,#0x10]', 'cmp w8,#%d' % ALLY,
      'b.ne {Pz}', 'ldrb w8,[x0,#0x829]', 'cbz w8,{Pz}', 'ldr w8,[x19,#0x20]', 'subs w8,w8,#1', 'str w8,[x19,#0x20]', 'b.ne {out}',
      'ldr w0,[x20,#0x20]', 'bl @0x11a4b90', 'b {out}',
      ('L', 'Pz'), 'str wzr,[x19,#0x20]', 'b {out}']
# part 2: one enemy with the status -> ally army (only when nothing is beckoned)
B += [('L', 'P2'), 'ldr w8,[x19,#0x20]', 'cmp w8,#0', 'b.gt {out}', 'mov w23,#1']
B += [('L', 'FL'), 'cmp w23,#1', 'b.ne {F3}', 'ldr x21,[x24,#%#x]' % (0x7be0 + 0x18 * 1), 'b {C3}',
      ('L', 'F3'), 'ldr x21,[x24,#%#x]' % (0x7be0 + 0x18 * THIRD),
      ('L', 'C3'), 'cbz x21,{NF}', 'ldr x8,[x21,#0x188]', 'cbz x8,{NF}', 'ldrb w22,[x21,#0x828]', 'cbz w22,{N3}',
      'add x0,x21,#0x6d0', 'ldr w1,[sp,#0x60]', 'bl {HAS}', 'cbz w0,{N3}',
      'add x0,x21,#0x6d0', 'ldr w1,[sp,#0x64]', 'bl {HAS}', 'cbnz w0,{N3}',
      'mov w0,w22', 'mov w1,#%d' % ALLY, 'bl @0x119e1b0',
      'ldrb w8,[x21,#0x828]', 'cbnz w8,{SI}', 'mov w8,w22', ('L', 'SI'), 'str w8,[x20,#0x20]', 'mov w8,#4', 'str w8,[x19,#0x20]',
      # owner 2026-12-08 ("Lyrah beckoned units should vanish like the mummies after 3 rounds"): what ProcSummon gives a summon (0x75F414-0x75F438):
      # +0x829 = the summoner's index (Lyrah, army 0) and the status SID_召喚寿命. The game ends it at the start of the unit's own phase, with the summons' exit.
      # The count above stays as the "one at a time" gate and the fallback (4th Player Phase start), only for a unit that still has the link.
      'ldr x23,[x24,#0x7be0]', ('L', 'Ll'), 'cbz x23,{Lz}', 'ldr x8,[x23,#0x188]', 'cbz x8,{Lz}', 'ldr x0,[x8,#8]', 'cbz x0,{Ln}', 'bl @0x7ac700'] + mov64(9, fnv('PID_FW_ライラー')) + [
      'cmp x0,x9', 'b.eq {Ly}', ('L', 'Ln'), 'ldr x23,[x23,#0x1b0]', 'b {Ll}',
      ('L', 'Ly'), 'ldrb w8,[x23,#0x828]', 'strb w8,[x21,#0x829]',
      ('L', 'Lz'), 'adrp x8,0x216b000', 'ldr x8,[x8,#0x370]', 'ldr w8,[x8,#0x1c8]', 'and w8,w8,#0x7fff', 'str w8,[sp,#0x70]',
      'mov x0,x21', 'add x1,sp,#0x70', 'bl @0x6cc220',
      'b {out}',
      ('L', 'N3'), 'ldr x21,[x21,#0x1b0]', 'b {C3}',
      ('L', 'NF'), 'cmp w23,#%d' % THIRD, 'b.eq {out}', 'mov w23,#%d' % THIRD, 'b {FL}',
      ('L', 'out'), 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]', 'ldp x25,x26,[sp,#0x40]',
      'ldp x29,x30,[sp],#0xb0', 'ret']
ADD6 = [('L', 'ADD6'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'add x1,sp,#0x10',
        'mov w2,#1', 'bl @0x8535a0', 'ldp x29,x30,[sp],#0x20', 'ret']
# ---------------- part 3: Mars's dragon form (owner 2026-12-02; data: mars_dragon_data.py)
# MD(w0 = 1 phase start / 0 phase end), at every phase start and end (same two hooks):
#  - Player Phase start of turn 1 (map turn [map+0x1A], the script GetTurn 0x11E0FD0): FW_マーズ竜化済 = 0, FW_マーズ竜化 = 0.
#  - Mars = the player-army unit (army 0 list) whose person (+0x188) key (+8) hashes (0x7AC700) to PID_マーズ, on the map
#    (index byte +0x828 != 0).
#  - Not transformed (unit +0x198 == 0, the morph class the game's stat code 0x6DEC50 uses instead of +0x190), not yet used
#    on this map, current HP (s16 +0x1EC) > 0 and 3 * HP < max HP (0x6DEC50(unit, &0, 1), as 0x6DC9C0): transform through
#    the game's own direct morph path 0x76ED40(proc = 0, unit, skill, on = 1): with no proc it calls 0x6E18C0(unit,
#    [skill + 0x250]), refits the unit's map position for the new size and refreshes the model. 'skill' is a stack buffer
#    whose +0x250 holds JobData JID_FW_マーズ竜 (job table [0x2209A00], looked up like the game's 0x849560). Then
#    FW_マーズ竜化 = 3 and FW_マーズ竜化済 = 1.
#  - Transformed: at each Player Phase start FW_マーズ竜化 counts down; at 0 he changes back through 0x76ED40(0, unit,
#    buffer, 0) (0x6E18C0(unit, 0)). The game also changes units back when they leave the map (0x6C6840).
#  Variables: [[0x220AB10]+0x30] map, 0x65CD00(map, &hash) -> entry, value +0x20 (as orpheus_roam_code.py).
VT, VU, PM, JM = fnv('FW_マーズ竜化'), fnv('FW_マーズ竜化済'), fnv('PID_マーズ'), fnv('JID_FW_マーズ竜')
# owner 2026-12-02 ('no transform animation and effects'): transform / change back through 0x76ED40 with the phase hook's
# own proc (the x0 it hands to 0x84CF60, as the map sequence's MorphOn step 0x7635F0 hands its proc) and the real skill
# SID_[e]FW_Mars_竜化 (変身先 JID_FW_マーズ竜, mars_dragon_skill.py): the game then builds ProcUnitMorph, which keeps the skill
# and plays the morph. If the skill or its 変身先 is missing, the earlier direct path (no proc, stack buffer) is used.
SM = fnv('SID_[e]FW_Mars_竜化')
FK = 0x80   # fake skill buffer at sp+0x80 .. +0x2d8
MDF = 0x2e0
VG = [('L', 'VG'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x0,[sp,#0x10]', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]',
      'cbz x8,{VGz}', 'ldr x0,[x8,#0x30]', 'cbz x0,{VGz}', 'add x1,sp,#0x10', 'bl @0x65cd00', 'b {VGo}',
      ('L', 'VGz'), 'mov x0,#0', ('L', 'VGo'), 'ldp x29,x30,[sp],#0x20', 'ret']
# LOOK(x0 = table object, x1 = key) -> x0 data or 0 (buckets +0x58, bucket count +0x60, size +0x70; node: next, hash, key, data)
LK = [('L', 'LK'), 'cbz x0,{LKz}', 'ldr x10,[x0,#0x60]', 'ldr x9,[x0,#0x70]', 'cbz x10,{LKz}', 'cbz x9,{LKz}',
      'sub x12,x10,#1', 'tst x10,x12', 'b.ne {LKm}', 'and x9,x1,x12', 'b {LKb}',
      ('L', 'LKm'), 'udiv x9,x1,x10', 'msub x9,x9,x10,x1',
      ('L', 'LKb'), 'ldr x11,[x0,#0x58]', 'ldr x11,[x11,x9,lsl #3]', 'cbz x11,{LKz}', 'ldr x11,[x11]', 'mov w13,#0x2000',
      ('L', 'LKl'), 'cbz x11,{LKz}', 'subs w13,w13,#1', 'b.eq {LKz}', 'ldr x12,[x11,#8]', 'cmp x12,x1', 'b.ne {LKn}',
      'ldr x12,[x11,#0x10]', 'cmp x12,x1', 'b.ne {LKn}', 'ldr x0,[x11,#0x18]', 'ret',
      ('L', 'LKn'), 'ldr x11,[x11]', 'b {LKl}',
      ('L', 'LKz'), 'mov x0,#0', 'ret']
# owner 2026-12-02 ("using Fortuna's blessing will make him not transform even the time has rewinded"): no separate
# 'used' flag any more. FW_マーズ竜化 holds the stamp of the moment he transformed, C = turn * 16 + phase * 2 + (end ? 1 : 0)
# (0 = not used on this map). A later check always has a higher stamp, so a check whose stamp is <= the stored one can
# only come after a rewind to before the transform: then the stamp is cleared and he can transform again. He changes
# back at the Player Phase start of turn (stamp turn + 4), so a rewind into his dragon turns keeps the right end.
# ---------------- part 4: Lyrah's dragon form (owner 2026-12-06: "transforms into dragon whenever she receives a fatal blow";
# choices: survive, full HP as the dragon, once per map, 3 of her phases, own stats, size 2; data lyrah_dragon_data.py).
# The same routine as Mars's (dragon(..., lyr=True), labels LD*), for the player unit whose person key hashes to
# PID_FW_ライラー, variable FW_ライラー竜化, skill SID_[e]FW_Lyrah_竜化, class JID_FW_ライラー竜. Differences:
#  - Trigger: current HP == 1 at a phase start / end check (instead of 3 * HP < max HP). Her hidden skill
#    SID_[e]FW_Lyrah_竜化守り (effect 23, marker 0xF1, closecall_anyhp_code.py) leaves her at 1 HP from a fatal blow while
#    the stamp is 0, so a fatal blow is checked at the end of the phase it happened in. A phase that ends with her at
#    exactly 1 HP from a normal hit also counts (not told apart).
#  - After the transform call: current HP (s16 +0x1EC) = max HP (0x6DEC50(unit, &0, 1)); her dragon class has her own
#    class's stats, so the value is the same before and after the class swap.
def dragon(VT, PM, SM, JM, lyr):
    MD = [('L', 'MD'), 'sub sp,sp,#%#x' % MDF, 'stp x29,x30,[sp]', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
          'stp x23,x24,[sp,#0x30]', 'mov w23,w0', 'str x1,[sp,#0x40]',
          'adrp x8,0x220a000', 'ldr x8,[x8,#0x338]', 'cbz x8,{MDo}', 'ldrb w24,[x8,#0x18]', 'ldrh w22,[x8,#0x1a]',
          'lsl w9,w22,#4', 'add w9,w9,w24,lsl #1', 'cmp w23,#0', 'cinc w9,w9,eq', 'str w9,[sp,#0x48]', 'str w22,[sp,#0x4c]',
          'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{MDo}', 'ldr x8,[x8,#0x38]', 'cbz x8,{MDo}', 'add x21,x8,#0x80,lsl #12']
    MD += mov64(0, VT) + ['bl {VG}', 'cbz x0,{MDo}', 'mov x19,x0',
          'cbz w23,{MDf}', 'cbnz w24,{MDf}', 'cmp w22,#1', 'b.ne {MDf}', 'str wzr,[x19,#0x20]',
          ('L', 'MDf'), 'ldr x22,[x21,#0x7be0]',
          ('L', 'MDl'), 'cbz x22,{MDo}', 'ldr x8,[x22,#0x188]', 'cbz x8,{MDo}', 'ldrb w9,[x22,#0x828]', 'cbz w9,{MDn}',
          'ldr x0,[x8,#8]', 'cbz x0,{MDn}', 'bl @0x7ac700'] + mov64(9, PM) + ['cmp x0,x9', 'b.eq {MDy}',
          ('L', 'MDn'), 'ldr x22,[x22,#0x1b0]', 'b {MDl}',
          ('L', 'MDy'), 'ldr w20,[x19,#0x20]', 'ldr w10,[sp,#0x48]', 'ldr x8,[x22,#0x198]', 'cbnz x8,{MDm}',
          # not transformed: stamp at or after this check -> rewound, clear it
          'cbz w20,{MDc}', 'cmp w10,w20', 'b.hi {MDo}', 'str wzr,[x19,#0x20]',
          ('L', 'MDc'), 'ldrsh w9,[x22,#0x1ec]', 'cmp w9,#0', 'b.le {MDo}',
          ] + (['ldrsh w9,[x22,#0x1ec]', 'cmp w9,#1', 'b.ne {MDo}'] if lyr else [
          'strb wzr,[sp,#0x50]', 'mov x0,x22', 'add x1,sp,#0x50', 'mov w2,#1', 'bl @0x6dec50',
          'ldrsh w9,[x22,#0x1ec]', 'add w9,w9,w9,lsl #1', 'cmp w9,w0', 'b.ge {MDo}',
          ]) + mov64(0, SM) + ['bl {H}', 'cbz w0,{MDb}', 'adrp x8,0x2209000', 'ldr x8,[x8,#0x9f0]', 'ldr x8,[x8,#0x40]',
          'ldr x2,[x8,w0,uxtw #3]', 'cbz x2,{MDb}', 'ldr x8,[x2,#0x250]', 'cbz x8,{MDb}',
          'ldr x0,[sp,#0x40]', 'mov x1,x22', 'mov w3,#1', 'bl @0x76ed40', 'b {MDs}',
          ('L', 'MDb'), 'adrp x8,0x2209000', 'ldr x0,[x8,#0xa00]'] + mov64(1, JM) + ['bl {LK}', 'cbz x0,{MDo}',
          'str x0,[sp,#%#x]' % (FK + 0x250), 'mov x0,#0', 'mov x1,x22', 'add x2,sp,#%#x' % FK, 'mov w3,#1', 'bl @0x76ed40',
          ('L', 'MDs'), 'ldr w8,[sp,#0x48]', 'str w8,[x19,#0x20]'] + ([
          'strb wzr,[sp,#0x50]', 'mov x0,x22', 'add x1,sp,#0x50', 'mov w2,#1', 'bl @0x6dec50', 'strh w0,[x22,#0x1ec]'] if lyr else []) + [
          'b {MDo}',
          # transformed: unknown start (e.g. after loading) -> start counting now; change back at Player Phase start of turn
          # stamp turn + 4
          ('L', 'MDm'), 'cbnz w20,{MDk}', 'str w10,[x19,#0x20]', 'mov w20,w10',
          ('L', 'MDk'), 'cbz w23,{MDo}', 'cbnz w24,{MDo}', 'lsr w8,w20,#4', 'add w8,w8,#4', 'ldr w9,[sp,#0x4c]', 'cmp w9,w8', 'b.lo {MDo}']
    MD += mov64(0, SM) + ['bl {H}', 'cbz w0,{MDq}', 'adrp x8,0x2209000', 'ldr x8,[x8,#0x9f0]',
          'ldr x8,[x8,#0x40]', 'ldr x2,[x8,w0,uxtw #3]', 'cbz x2,{MDq}', 'ldr x0,[sp,#0x40]', 'mov x1,x22', 'mov w3,#0',
          'bl @0x76ed40', 'b {MDo}',
          ('L', 'MDq'), 'str xzr,[sp,#%#x]' % (FK + 0x250), 'mov x0,#0', 'mov x1,x22', 'add x2,sp,#%#x' % FK, 'mov w3,#0',
          'bl @0x76ed40',
          ('L', 'MDo'), 'ldp x19,x20,[sp,#0x10]', 'ldp x21,x22,[sp,#0x20]', 'ldp x23,x24,[sp,#0x30]',
          'ldp x29,x30,[sp]', 'add sp,sp,#%#x' % MDF, 'ret']
    if lyr:
        MD = [(x[0], 'LD' + x[1][2:]) if isinstance(x, tuple) else x.replace('{MD', '{LD') for x in MD]
    return MD
MD = dragon(VT, PM, SM, JM, False)
LD = dragon(fnv('FW_ライラー竜化'), fnv('PID_FW_ライラー'), fnv('SID_[e]FW_Lyrah_竜化'), fnv('JID_FW_ライラー竜'), True)
VE = [('L', 'VE'), 'ldr x2,[x8,#0x2a0]', 'cbnz x2,{VEo}', 'adrp x2,0x1b2e000', 'add x2,x2,#0x4be', ('L', 'VEo'), 'b @0x772844']
labels, code = G.assemble(items + B + HH + HAS + VG + LK + MD + LD + VE)
assert cover(0x772840) is None; code[0x772840] = b(0x772840, labels['VE'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(x if isinstance(x, bytes) else struct.pack('<I', x))
for h in HOOKS:
    new[h + 0x100] = bytearray(struct.pack('<I', b(h, labels['S%x' % h], True)))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('BK at', hex(labels['BK']), 'MD', hex(labels['MD']), 'LD', hex(labels['LD']), 'words', len(code), {hex(h): hex(labels['S%x' % h]) for h in HOOKS})
