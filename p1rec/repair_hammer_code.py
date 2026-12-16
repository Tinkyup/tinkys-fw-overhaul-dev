"""Owner 2026-12-10 (Repair gesture): "I rather have the real hammer", then picked "Hammer only during Repair" (code route).
While the Blacksmith's Repair map gesture plays, the map model is rebuilt with the forge hammer (AssetTable row
[IID_デモ_ハンマー] -> 右手 EV_064, as the forge scene's smith holds it) instead of the equipped weapon; the next motion
the unit plays (its idle after the gesture) rebuilds it with the equipped weapon again.
Traced (main.mem, read only):
  - Skill map gesture: 0x7BAE60(seq, unit, &skill) takes the skill's BMAPモーション string ([row+0x340] -> +0x28 -> chars;
    row = [[0x22099F0]+0x40][skill & 0xfff]), hashes it h = h*31 + c (0 start; e.g. "Charge" = 0x783C0ED4, "Thanks" =
    0x953E62E9, both used as constants by the game) and calls 0x76F150(seq, unit, hash, s0 speed) at 0x7BAF18, which plays
    it with 0x81FB60(unit, motion hash, params) and waits for its end (game::map::(anon)::ProcWaitMotion). "Dance" =
    0x03EBFF93 (Repair's BMAPモーション, repair.py).
  - 0x81FB60(unit, hash, params): every map motion of a unit goes through it (stores the hash at unit+0x10); after the
    gesture the idle comes back through it too (e.g. 0x772EA0 -> 0x81F560 idle choice -> 0x81FB60).
  - Map look: 0x81F860(unit) rebuilds the map model when the resolved look changed (the game calls it after equip changes,
    e.g. 0x6DF574, and from script natives, e.g. 0x119E314). It builds the request with 0x7EE7A0(req, [unit+8], "BMAP") ->
    0x7EC460(req, unit), which at 0x7EC58C takes the equipped-weapon copy unit+0x7A0 and calls 0x7F0E40(Item row): the
    row's own IID hash ([row+0]) and its アセットフラグ ([row+0x1B8], e.g. AID_鉄の斧 -> 右手 W3_001) become conditions.
  - Item rows by name: table [0x22099F8], hash map like 0x849560's skill lookup (+0x58 buckets, +0x60 bucket count, node
    +0x10 key = FNV-1 64 of the name, +0x18 row), as 0x6EB3E8 reads saved item keys.
Patches (globals in the unused tail of the last .bss page: bss ends 0x22B3D08 (MOD0), page end 0x22B4000; no code
reference to 0x22B3E00..0x22B3E1F; +0 unit, +8 [unit+8], +0x10 hammer Item row, +0x18 busy flag, +0x1C Repair index):
  H1: 0x7BAF18 'bl 0x76F150' -> bl HK1. Hash "Dance" and the skill ([x22], the caller's &skill) is SID_FW_修理 and the
      IID_デモ_ハンマー row exists: remember unit / row / index, 0x81F860(unit) with the busy flag set. Then 0x76F150.
  H2: 0x81FB60 entry 'ldr w8, [x0, #0x20]' -> b HK2. Unit is the remembered one, not busy, hash is not "Dance": forget the
      unit, 0x81F860(unit) with the busy flag set (axe back), then the original motion.
  H3: 0x7EC58C 'ldrh w8, [x19, #0x7a0]' -> b HK3. Unit is the remembered one and (busy, or the current action record
      [0x220D168]+0x38 is still Repair): 0x7F0E40(hammer row) instead of the equipped weapon's, continue at 0x7EC5AC.
      Otherwise the original instructions.
  2026-12-11, second version (the H3a case of the first one did not show the hammer: owner "she was holding an axe"; removed):
  Read: 0x7B4244 calls 0x7BAA40(seq, 1, 1); 0x7BAA40 puts w1 into bit 23 of [seq+0x2CBC] (= byte +0x2C0E bit 7 of the object
  at seq+0xB0), 0x11097B4 turns that into scene flag 0x8000, and with it both 戦闘モーション readers let only 'Dance' through
  (0x10AFBEC, 0x110A340). Owner: Majidi makes no gesture on War Cry.
  HKB: 0x110A340 'b.ne 0x110A424' -> b HKB. 'Dance' and the skill ([x24+8]) is SID_FW_修理: ARM = the action record's actor
       (0x6EC380([0x220D168]+8)) is remembered with the hammer row and 0x81F860(actor) is called (busy). 'Command' /
       'GuardStart' of SID_FW_鬨の声 / 決闘 / 盾の守り / リポストの構え go on to 0x110A344 as 'Dance' does. Else as before.
  HKA: 0x10AFBEC 'tbnz w10, #7, 0x10AFE18' -> b HKA: the same four commands ([x21+8] = skill row) with 'Command' /
       'GuardStart' go on to 0x10AFBF0.
  Third version (same day; with the second one the hammer shows during Repair, seen in game with HDR off, but afterwards she
  stands with empty hands on the map and in the close-up):
  H2 now: the remembered unit plays any motion other than 'Dance' through 0x81FB60 -> forget and rebuild (axe back).
  H3 now: the remembered unit (or [unit+8]) gets the hammer row only during ARM's own 0x81F860 call (busy flag), so every
          other look request (close-up model, the game's own refreshes) gets the equipped weapon.
  Fourth version (same day; with the third one the axe is back after Repair, but she swings the axe: restored too early, or
  the hammer look is asked for outside ARM's call; not told apart):
  H2 now: as the third, but a call whose return address x30 is in 0x81F000-0x820FFF (three 0x81FB60 callers sit there, next
          to the rebuild 0x81F860; ASSUMED to be the rebuild putting the idle back, not read) does not restore.
  H3 now: as the second version (the remembered unit or [unit+8] gets the hammer row while it is remembered).
Not verified (needs an in-game test): that 0x81F860 rebuilds at once during the map action (it returns early while
[[0x220D130]+8]+8 > 0 or the unit's +0x1A3 bit 3 is set) and before the gesture starts; that the gesture then plays on
the new model; which animation row (W0 or W3) the hammer look selects (repair.py fills Dance on both).
Base IPS in place, records bak_repairhammer/written.json. Run after the other in-place code scripts, then
skill_limit_code.py (OWN 'repairhammer'). Untested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_repairhammer/'; os.makedirs(BK, exist_ok=True)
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
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def jhash(t):
    h = 0
    for c in t.encode(): h = (h * 31 + c) & 0xFFFFFFFF
    return h
assert jhash('Charge') == 0x783c0ed4 and jhash('Thanks') == 0x953e62e9 and jhash('BmapDieStart') == 0xca50afbc
DANCE = jhash('Dance'); assert DANCE == 0x03ebff93
CMD = jhash('Command'); GST = jhash('GuardStart'); assert CMD == 0x9bde772b
GEST = ('SID_FW_鬨の声', 'SID_FW_決闘', 'SID_FW_盾の守り', 'SID_FW_リポストの構え', 'SID_FW_祈り', 'SID_FW_集中', 'SID_FW_狙い', 'SID_FW_隠密', 'SID_FW_天翔', 'SID_FW_疾走', 'SID_FW_竜哮', 'SID_FW_双持', 'SID_FW_充填')   # 2026-12-14: Energize (energize.py, 位置替え = 'Attack1'); 2026-12-13: pathcmd4.py's / pathcmd5.py's commands (補助 = 'Rod', 計略)
# 2026-12-12 (Pray / Channel / Aim): their gestures 補助 -> 'Rod', 'Charge', 射弱 -> 'AttackS1' pass HKA / HKB like 'Command' / 'GuardStart'
GH = [CMD, GST, jhash('Rod'), jhash('Charge'), jhash('AttackS1'), jhash('Attack1')]; KSZ = (8 * len(GEST) + 15) & ~15
def hchain(reg, tmp, hit):   # compare reg with every gesture hash, branch to hit on a match
    o = []   # b.ne over an unconditional b: the gaps of this window are too far apart for one conditional branch
    for n, h in enumerate(GH):
        o += ['movz %s,#%#x' % (tmp, h & 0xffff), 'movk %s,#%#x,lsl #16' % (tmp, h >> 16), 'cmp %s,%s' % (reg, tmp), 'b.ne {%s_n%d}' % (hit, n), 'b {%s}' % hit, ('L', '%s_n%d' % (hit, n))]
    return o
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x7baf18, 'bl #0x76f150'), (0x7baedc, 'mov x22, x2'), (0x7baef8, 'mov x22, x2'), (0x7bae90, 'ldr x10, [x10, #0x340]'),
             (0x7baee8, 'add w2, w8, w2, lsl #5'), (0x7baee4, 'sub w8, w8, w2'), (0x76f150, 'cbz x1, #0x76f39c'), (0x7baf38, 'ldr x8, [x9, #0x358]'), (0x7baf3c, 'ldrh w9, [x9, #0x290]'), (0x7baf34, 'ldr x9, [x9, x8, lsl #3]'), (0x820bc0, 'cbz x1, #0x820c94'), (0x6e1878, 'bl #0x820bc0'), (0x10f7978, 'ldr x1, [x9, #0x350]'),
             (0x76f1cc, 'bl #0x81fb60'), (0x81fb60, 'ldr w8, [x0, #0x20]'), (0x81fb64, 'str w1, [x0, #0x10]'),
             (0x7ec58c, 'ldrh w8, [x19, #0x7a0]'), (0x7ec590, 'cbz x8, #0x7ec5ac'), (0x7ec5a8, 'bl #0x7f0e40'),
             (0x7ec5ac, 'mov x0, x19'), (0x7f0e5c, 'ldr x1, [x0]'), (0x7f0f0c, 'ldr x0, [x19, #0x1b8]'),
             (0x81f87c, 'ldr x1, [x0, #8]'), (0x81f8cc, 'bl #0x7ee7a0'), (0x6df5f8, 'bl #0x81f860'),
             (0x8495b0, 'ldr x11, [x11, #0x58]'), (0x849574, 'ldr x10, [x11, #0x60]'), (0x849650, 'ldr x8, [x11, #0x18]'),
             (0x6eb3ec, 'add x9, x9, #0x9f8'), (0x110a340, 'b.ne #0x110a424'), (0x110a33c, 'cmp w13, w12'), (0x110a344, 'tbnz w10, #2, #0x110a350'),
             (0x10afbec, 'tbnz w10, #7, #0x10afe18'), (0x10afbe8, 'mov w8, w9'), (0x110a1c4, 'and x14, x14, #0xfff'), (0x10afabc, 'ldr x8, [x21, #8]'), (0x6eb4d8, 'ldr x0, [x11, #0x18]'), (0x7634dc, 'ldr w8, [x0, #0x38]')):
    chk(a, t)
assert struct.unpack_from('<Q', mem, 0x216b010)[0] == 0x220d168
mo = struct.unpack_from('<I', mem, 4)[0]; assert mem[mo:mo + 4] == b'MOD0'
bss_end = mo + struct.unpack_from('<I', mem, mo + 12)[0]; assert bss_end == 0x22b3d08, hex(bss_end)
G = 0x22b3e00; GP = G & ~0xfff; O = G & 0xfff   # +0 unit, +8 [unit+8], +0x10 row, +0x18 busy, +0x1C Repair index
RP, HAM = 'SID_FW_修理', 'IID_デモ_ハンマー'
C = [
 # ---- H1: gesture about to play
 ('L', 'HK1'), 'movz w16,#%#x' % (DANCE & 0xffff), 'movk w16,#%#x,lsl #16' % (DANCE >> 16), 'cmp w2,w16', 'b.eq {H1go}', 'b @0x76f150', ('L', 'H1go'),
 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x0,x1,[sp,#0x20]', 'stp x2,x3,[sp,#0x30]',
 'str d0,[sp,#0x40]', 'mov x19,x1', 'cbz x19,{H1o}'] + mov64(8, fnv(RP)) + [
 'str x8,[sp,#0x50]', 'str wzr,[sp,#0x58]', 'add x0,sp,#0x58', 'add x1,sp,#0x50', 'bl @0x849560',
 'ldr w20,[sp,#0x58]', 'and w20,w20,#0xfff', 'cbz w20,{H1o}', 'ldr w9,[x22]', 'and w9,w9,#0xfff', 'cmp w9,w20', 'b.ne {H1o}'] + \
 mov64(8, fnv(HAM)) + [
 'adrp x9,0x2209000', 'ldr x11,[x9,#0x9f8]', 'cbz x11,{H1o}', 'ldr x10,[x11,#0x60]', 'cbz x10,{H1o}',
 'ldr x12,[x11,#0x58]', 'cbz x12,{H1o}', 'udiv x13,x8,x10', 'msub x13,x13,x10,x8', 'ldr x12,[x12,x13,lsl #3]',
 'cbz x12,{H1o}', 'ldr x12,[x12]',
 ('L', 'Ilp'), 'cbz x12,{H1o}', 'ldr x14,[x12,#0x10]', 'cmp x14,x8', 'b.eq {Ifd}', 'ldr x12,[x12]', 'b {Ilp}',
 ('L', 'Ifd'), 'ldr x10,[x12,#0x18]', 'cbz x10,{H1o}',
 'adrp x16,%#x' % GP, 'str x19,[x16,#%#x]' % O, 'ldr x9,[x19,#8]', 'str x9,[x16,#%#x]' % (O + 8), 'str x10,[x16,#%#x]' % (O + 0x10),
 'str w20,[x16,#%#x]' % (O + 0x1c), 'mov w9,#1', 'str w9,[x16,#%#x]' % (O + 0x18), 'mov x0,x19', 'bl @0x81f860',
 'adrp x16,%#x' % GP, 'str wzr,[x16,#%#x]' % (O + 0x18),
 ('L', 'H1o'), 'ldr d0,[sp,#0x40]', 'ldp x2,x3,[sp,#0x30]', 'ldp x0,x1,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]',
 'ldp x29,x30,[sp],#0x70', 'b @0x76f150',
 # ---- H2: any motion of a unit. Remembered unit, not busy, motion is not 'Dance' -> forget and rebuild (axe back)
 ('L', 'HK2'), 'adrp x16,%#x' % GP, 'ldr x17,[x16,#%#x]' % O, 'cbz x17,{H2o}', 'cmp x17,x0', 'b.ne {H2o}',
 'ldr w17,[x16,#%#x]' % (O + 0x18), 'cbnz w17,{H2o}', 'movz w17,#%#x' % (DANCE & 0xffff), 'movk w17,#%#x,lsl #16' % (DANCE >> 16),
 'cmp w1,w17', 'b.eq {H2o}',
 # fourth version: calls that return into the model code 0x81F000-0x820FFF (the rebuild putting the idle back) do not count
 'movz x17,#0xf000', 'movk x17,#0x81,lsl #16', 'cmp x30,x17', 'b.lo {H2r}',
 'movz x17,#0x1000', 'movk x17,#0x82,lsl #16', 'cmp x30,x17', 'b.lo {H2o}',
 ('L', 'H2r'), 'str xzr,[x16,#%#x]' % O, 'str xzr,[x16,#%#x]' % (O + 8), 'str wzr,[x16,#%#x]' % (O + 0x1c),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'str x2,[sp,#0x20]',
 'bl @0x81f860', 'ldr x2,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30',
 ('L', 'H2o'), 'ldr w8,[x0,#0x20]', 'b @0x81fb64',
 # ---- H3: look request, equipped weapon. The remembered unit gets the hammer row only inside ARM's own rebuild (busy)
 ('L', 'HK3'), 'adrp x16,%#x' % GP, 'ldr x17,[x16,#%#x]' % O, 'cbz x17,{H3o}', 'cmp x17,x19', 'b.eq {H3h}',
 'ldr x17,[x16,#%#x]' % (O + 8), 'cmp x17,x19', 'b.ne {H3o}',
 ('L', 'H3h'), 'ldr x0,[x16,#%#x]' % (O + 0x10), 'cbz x0,{H3o}', 'bl @0x7f0e40', 'b @0x7ec5ac',
 ('L', 'H3o'), 'ldrh w8,[x19,#0x7a0]', 'b @0x7ec590',
 # ---- SAVE / REST: x0-x18, x29, x30, d0-d7 (slot of xN = 8*N)
 ('L', 'SAVE'), 'sub sp,sp,#0x100'] + ['stp x%d,x%d,[sp,#%#x]' % (n, n + 1, 8 * n) for n in range(0, 18, 2)] + [
 'str x18,[sp,#0x90]', 'str x29,[sp,#0xa0]'] + ['stp d%d,d%d,[sp,#%#x]' % (n, n + 1, 0xb0 + 8 * n) for n in range(0, 8, 2)] + ['ret',
 ('L', 'REST')] + ['ldp d%d,d%d,[sp,#%#x]' % (n, n + 1, 0xb0 + 8 * n) for n in range(0, 8, 2)] + ['ldr x29,[sp,#0xa0]', 'ldr x18,[sp,#0x90]'] + \
 ['ldp x%d,x%d,[sp,#%#x]' % (n, n + 1, 8 * n) for n in range(2, 18, 2)] + ['ldp x0,x1,[sp]', 'add sp,sp,#0x100', 'ret',
 # ---- OURS(w0 skill index or 0, x1 skill row or 0, x2 -> list of name keys, w3 count) -> w0 1 / 0
 ('L', 'OURS'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
 'mov w19,w0', 'mov x20,x1', 'mov x21,x2', 'mov w22,w3',
 ('L', 'Olp'), 'cbz w22,{Ono}', 'ldr x8,[x21],#8', 'sub w22,w22,#1', 'str x8,[sp,#0x30]', 'str wzr,[sp,#0x38]',
 'add x0,sp,#0x38', 'add x1,sp,#0x30', 'bl @0x849560', 'ldr w9,[sp,#0x38]', 'and w9,w9,#0xfff', 'cbz w9,{Olp}',
 'cbz w19,{Orow}', 'cmp w9,w19', 'b.eq {Oyes}', 'b {Olp}',
 ('L', 'Orow'), 'adrp x10,0x2209000', 'ldr x10,[x10,#0x9f0]', 'cbz x10,{Olp}', 'ldr x10,[x10,#0x40]', 'cbz x10,{Olp}',
 'ldr x10,[x10,x9,lsl #3]', 'cmp x10,x20', 'b.eq {Oyes}', 'b {Olp}',
 ('L', 'Oyes'), 'mov w0,#1', 'b {Oret}', ('L', 'Ono'), 'mov w0,wzr',
 ('L', 'Oret'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret',
 # ---- KEYS(w0 0 = the four gesture commands, 1 = Repair) -> x2 list on the caller's stack area [x4], w3 count
 ('L', 'KG')] + sum([mov64(8, fnv(n_)) + ['str x8,[x4,#%#x]' % (8 * k_)] for k_, n_ in enumerate(GEST)], []) + ['mov x2,x4', 'mov w3,#%d' % len(GEST), 'ret',
 ('L', 'KR')] + mov64(8, fnv(RP)) + ['str x8,[x4]', 'mov x2,x4', 'mov w3,#1', 'ret',
 # ---- ARM: Repair's actor (action record) is remembered and its map model rebuilt with the hammer
 ('L', 'ARM'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x19,[sp,#0x10]',
 'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{Ax}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{Ax}',
 'bl @0x6ec380', 'cbz x0,{Ax}', 'mov x19,x0', 'ldr x9,[x19,#0x188]', 'cbz x9,{Ax}'] + mov64(8, fnv(HAM)) + [
 'adrp x9,0x2209000', 'ldr x11,[x9,#0x9f8]', 'cbz x11,{Ax}', 'ldr x10,[x11,#0x60]', 'cbz x10,{Ax}',
 'ldr x12,[x11,#0x58]', 'cbz x12,{Ax}', 'udiv x13,x8,x10', 'msub x13,x13,x10,x8', 'ldr x12,[x12,x13,lsl #3]',
 'cbz x12,{Ax}', 'ldr x12,[x12]',
 ('L', 'Jlp'), 'cbz x12,{Ax}', 'ldr x14,[x12,#0x10]', 'cmp x14,x8', 'b.eq {Jfd}', 'ldr x12,[x12]', 'b {Jlp}',
 ('L', 'Jfd'), 'ldr x10,[x12,#0x18]', 'cbz x10,{Ax}',
 'adrp x16,%#x' % GP, 'str x19,[x16,#%#x]' % O, 'ldr x9,[x19,#8]', 'str x9,[x16,#%#x]' % (O + 8), 'str x10,[x16,#%#x]' % (O + 0x10),
 'str wzr,[x16,#%#x]' % (O + 0x1c), 'mov w9,#1', 'str w9,[x16,#%#x]' % (O + 0x18), 'mov x0,x19', 'bl @0x81f860',
 'adrp x16,%#x' % GP, 'str wzr,[x16,#%#x]' % (O + 0x18),
 ('L', 'Ax'), 'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret',
 # ---- HKB: 0x110A340 (scene flag bit 15 set; flags of 'cmp w13, Dance'). Dance: Repair -> ARM. Command / GuardStart of
 #      the four gesture commands go on too. Everything else leaves as before.
 ('L', 'HKB'), 'b.eq {Bd}'] + hchain('w13', 'w12', 'Bq') + ['b @0x110a424',
 ('L', 'Bq'), 'str x30,[sp,#-0x10]!', 'bl {SAVE}', 'sub sp,sp,#%#x' % KSZ, 'mov x4,sp', 'bl {KG}', 'ldr w0,[x24,#8]', 'and w0,w0,#0xfff',
 'mov x1,xzr', 'bl {OURS}', 'add sp,sp,#%#x' % KSZ, 'str x0,[sp,#0x60]', 'bl {REST}', 'ldr x30,[sp],#0x10',
 'cbnz w12,{Bgo}', 'b @0x110a424', ('L', 'Bgo'), 'b @0x110a344',
 ('L', 'Bd'), 'str x30,[sp,#-0x10]!', 'bl {SAVE}', 'sub sp,sp,#0x20', 'mov x4,sp', 'bl {KR}', 'ldr w0,[x24,#8]', 'and w0,w0,#0xfff',
 'mov x1,xzr', 'bl {OURS}', 'add sp,sp,#0x20', 'cbz w0,{Bdx}', 'bl {ARM}',
 ('L', 'Bdx'), 'bl {REST}', 'ldr x30,[sp],#0x10', 'b @0x110a344',
 # ---- HKA: 0x10AFBEC (w8 = motion hash, w10 = flag byte, bit 7 = Dance only; [x21+8] = skill row)
 ('L', 'HKA'), 'and w10,w10,#0x80', 'cbnz w10,{Af}', 'b @0x10afbf0',
 ('L', 'Af')] + hchain('w8', 'w10', 'Aq') + ['b @0x10afe18',
 ('L', 'Aq'), 'str x30,[sp,#-0x10]!', 'bl {SAVE}', 'sub sp,sp,#%#x' % KSZ, 'mov x4,sp', 'bl {KG}', 'mov w0,wzr', 'ldr x1,[x21,#8]',
 'bl {OURS}', 'add sp,sp,#%#x' % KSZ, 'str x0,[sp,#0x50]', 'bl {REST}', 'ldr x30,[sp],#0x10',
 'cbnz w10,{Ago}', 'b @0x10afe18', ('L', 'Ago'), 'b @0x10afbf0']
# 2026-12-12: with the three new gesture commands the old window (0xa00000-0x1000000, which has a hole of 3 MB) no longer fits
# its conditional branches. Every conditional branch to a label becomes "inverted branch over an unconditional b", and the
# code moves to the dense window 0x1200000-0x15ff000.
import re as _re
_INV = {'eq': 'ne', 'ne': 'eq', 'lo': 'hs', 'hs': 'lo', 'hi': 'ls', 'ls': 'hi', 'lt': 'ge', 'ge': 'lt', 'gt': 'le', 'le': 'gt', 'mi': 'pl', 'pl': 'mi'}
def far(items):
    o = []
    for n, it in enumerate(items):
        m = isinstance(it, str) and (_re.match(r'b\.(\w+) (\{\w+\})$', it) or _re.match(r'(cbz|cbnz) (\w+),(\{\w+\})$', it))
        if not m: o.append(it); continue
        sk = '_f%d' % n
        if m.group(1) in ('cbz', 'cbnz'): o += ['%s %s,{%s}' % ('cbnz' if m.group(1) == 'cbz' else 'cbz', m.group(2), sk), 'b ' + m.group(3), ('L', sk)]
        else: o += ['b.%s {%s}' % (_INV[m.group(1)], sk), 'b ' + m.group(2), ('L', sk)]
    return o
# ---- HV (2026-12-15, owner: "rev up and dual wield do not have voiceline"): 0x7BAF38 'ldr x8, [x9, #0x358]' in the map gesture
#      0x7BAE60, reached after the gesture and also when the skill has no gesture (x9 skill row, x0 seq, x1 unit). When the
#      skill's 演出ボイス ([row+0x350], a char pointer, as 0x10F7978 passes it to 0x10B0500) is exactly "Strategy" and its
#      gesture is not 'Command' (計略's; that clip says it itself through Signal_Voice), the unit says it through the game's map
#      voice call 0x820BC0(unit, category, s0 1.0) (as the unit-select voice at 0x6E1878 with "Select_A"). The gesture hash is
#      taken as the game takes it (0x7BAE90..0x7BAEF0: [row+0x340] -> +0x20 count, +0x28 -> first name, h = h*31 + c).
CV = [('L', 'HV'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x9,x19,[sp,#0x20]', 'str x20,[sp,#0x30]',
 'cbz x1,{HVo}', 'mov x19,x1', 'ldr x20,[x9,#0x350]', 'cbz x20,{HVo}'] + mov64(10, int.from_bytes(b'Strategy', 'little')) + [
 'ldr x11,[x20]', 'cmp x11,x10', 'b.ne {HVo}', 'ldrb w11,[x20,#8]', 'cbnz w11,{HVo}',
 'ldr x11,[x9,#0x340]', 'cbz x11,{HVs}', 'ldrh w12,[x11,#0x20]', 'cbz w12,{HVs}', 'ldr x11,[x11,#0x28]', 'ldr x11,[x11]', 'cbz x11,{HVs}',
 'mov w12,wzr', ('L', 'HVh'), 'ldrb w13,[x11],#1', 'cbz w13,{HVc}', 'lsl w14,w12,#5', 'sub w14,w14,w12', 'add w12,w14,w13', 'b {HVh}',
 ('L', 'HVc'), 'movz w13,#%#x' % (CMD & 0xffff), 'movk w13,#%#x,lsl #16' % (CMD >> 16), 'cmp w12,w13', 'b.eq {HVo}',
 # Only these two gestures need the command-scene exception. Keep the
 # original voice path for all other non-Command Strategy gestures.
 ('L', 'HVs'), 'sub sp,sp,#0x10'] + mov64(8, fnv('SID_FW_疾走')) + mov64(10, fnv('SID_FW_双持')) + [
 'stp x8,x10,[sp]', 'mov x2,sp', 'mov w3,#2', 'mov w0,wzr', 'mov x1,x9', 'bl {OURS}',
 'add sp,sp,#0x10', 'mov x1,x20', 'fmov s0,#1.0', 'cbz w0,{HVnormal}', 'mov x0,x19',
 ('L', 'HVcommand'), 'bl @0x820bc0', 'b {HVo}',
 ('L', 'HVnormal'), 'mov x0,x19', 'bl @0x820bc0',
 ('L', 'HVo'), 'ldr x20,[sp,#0x30]', 'ldp x9,x19,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40',
 'ldr x8,[x9,#0x358]', 'b @0x7baf3c']
GA = fwsw.make_gaps2(gapasm)(0x1200000, 0x15ff000); labels, code = GA.assemble(far(C))
# HV has its own window from 0xA00000 (0x1200000-0x15ff000 is full; 2026-12-15)
GV = fwsw.make_gaps2(gapasm)(0xa00000, 0x1a40000)
GV.G = [a for a in GV.G if a < 0xb00000 or a >= 0x1900000]
CV = ["bl @%#x" % labels["OURS"] if t == "bl {OURS}" else t for t in CV]
lv, cv = GV.assemble(far(CV))
# 0x820BC0 saves LR at sp+0x20 before the scene check. Compare the low
# 32 bits (PAC in the high bits) with the relocated return PC, including
# when the next instruction is a gap branch. Leave the busy check intact.
chk(0x820bc8, 'sub sp, sp, #0x40')
chk(0x820bd0, 'stp x29, x30, [sp, #0x18]')
chk(0x820c6c, 'tbnz w8, #7, #0x820c84')
chk(0x820c7c, 'bl #0x100100')
retpc = lv['HVcommand'] + 4
gate, words = GV.assemble(far([('L','HVgate'), 'tst w8,#0x80', 'b.eq {HVplay}',
    'ldr w9,[sp,#0x20]', 'adrp x10,%#x' % (retpc & ~4095), 'add x10,x10,#%#x' % (retpc & 4095),
    'cmp w9,w10', 'b.eq {HVplay}', 'b @0x820c84', ('L','HVplay'), 'b @0x820c70']))
assert not set(words) & set(cv)
cv.update(words)
cv[0x820c6c] = b(0x820c6c, gate['HVgate'], False)
assert not set(cv) & set(code); labels.update(lv); code.update(cv)
for a in (0x7baf18, 0x7baf38, 0x81fb60, 0x7ec58c, 0x110a340, 0x10afbec): assert cover(a) is None, hex(a)
code[0x7baf38] = b(0x7baf38, labels['HV'], False)
code[0x7baf18] = b(0x7baf18, labels['HK1'], True); code[0x81fb60] = b(0x81fb60, labels['HK2'], False)
code[0x7ec58c] = b(0x7ec58c, labels['HK3'], False)
code[0x110a340] = b(0x110a340, labels['HKB'], False); code[0x10afbec] = b(0x10afbec, labels['HKA'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK1', 'HK2', 'HK3', 'HKA', 'HKB', 'HV')}, 'words', len(code))
