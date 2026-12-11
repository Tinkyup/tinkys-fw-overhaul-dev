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
  H3a (2026-12-11, inside HK3): no remembered unit (H1 is not reached on the 戦闘モーション route, see CHANGES.md): when the
      current action record's skill ([0x220D168]+0x38) is SID_FW_修理 and this unit is its actor (0x6EC380([0x220D168]+8), as
      warcry_taunt_code.py; same pointer, or same +0x188 and +0x1B8), the hammer row is looked up and used. In game: no
      problem in 4 Repair uses; whether the hammer shows during the hammering is NOT confirmed (too small to make out).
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
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x7baf18, 'bl #0x76f150'), (0x7baedc, 'mov x22, x2'), (0x7baef8, 'mov x22, x2'), (0x7bae90, 'ldr x10, [x10, #0x340]'),
             (0x7baee8, 'add w2, w8, w2, lsl #5'), (0x7baee4, 'sub w8, w8, w2'), (0x76f150, 'cbz x1, #0x76f39c'),
             (0x76f1cc, 'bl #0x81fb60'), (0x81fb60, 'ldr w8, [x0, #0x20]'), (0x81fb64, 'str w1, [x0, #0x10]'),
             (0x7ec58c, 'ldrh w8, [x19, #0x7a0]'), (0x7ec590, 'cbz x8, #0x7ec5ac'), (0x7ec5a8, 'bl #0x7f0e40'),
             (0x7ec5ac, 'mov x0, x19'), (0x7f0e5c, 'ldr x1, [x0]'), (0x7f0f0c, 'ldr x0, [x19, #0x1b8]'),
             (0x81f87c, 'ldr x1, [x0, #8]'), (0x81f8cc, 'bl #0x7ee7a0'), (0x6df5f8, 'bl #0x81f860'),
             (0x8495b0, 'ldr x11, [x11, #0x58]'), (0x849574, 'ldr x10, [x11, #0x60]'), (0x849650, 'ldr x8, [x11, #0x18]'),
             (0x6eb3ec, 'add x9, x9, #0x9f8'), (0x6eb4d8, 'ldr x0, [x11, #0x18]'), (0x7634dc, 'ldr w8, [x0, #0x38]')):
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
 # ---- H2: any motion of a unit
 ('L', 'HK2'), 'adrp x16,%#x' % GP, 'ldr x17,[x16,#%#x]' % O, 'cbz x17,{H2o}', 'cmp x17,x0', 'b.ne {H2o}',
 'ldr w17,[x16,#%#x]' % (O + 0x18), 'cbnz w17,{H2o}', 'movz w17,#%#x' % (DANCE & 0xffff), 'movk w17,#%#x,lsl #16' % (DANCE >> 16),
 'cmp w1,w17', 'b.eq {H2o}', 'str xzr,[x16,#%#x]' % O, 'str xzr,[x16,#%#x]' % (O + 8),
 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'str x2,[sp,#0x20]',
 'mov w17,#1', 'str w17,[x16,#%#x]' % (O + 0x18), 'bl @0x81f860', 'adrp x16,%#x' % GP, 'str wzr,[x16,#%#x]' % (O + 0x18),
 'ldr x2,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30',
 ('L', 'H2o'), 'ldr w8,[x0,#0x20]', 'b @0x81fb64',
 # ---- H3: look request, equipped weapon
 ('L', 'HK3'), 'adrp x16,%#x' % GP, 'ldr x17,[x16,#%#x]' % O, 'cbz x17,{H3a}', 'cmp x17,x19', 'b.eq {H3u}',
 'ldr x17,[x16,#%#x]' % (O + 8), 'cmp x17,x19', 'b.ne {H3a}',
 ('L', 'H3u'), 'ldr w17,[x16,#%#x]' % (O + 0x18), 'cbnz w17,{H3h}',
 'adrp x17,0x220d000', 'ldr x17,[x17,#0x168]', 'cbz x17,{H3o}', 'ldr w17,[x17,#0x38]', 'and w17,w17,#0xfff',
 'ldr w9,[x16,#%#x]' % (O + 0x1c), 'cmp w17,w9', 'b.ne {H3o}',
 ('L', 'H3h'), 'ldr x0,[x16,#%#x]' % (O + 0x10), 'cbz x0,{H3o}', 'bl @0x7f0e40', 'b @0x7ec5ac',
 # H3a (2026-12-11): no remembered unit. The current action is Repair and this unit is its actor -> hammer.
 ('L', 'H3a'), 'adrp x17,0x220d000', 'ldr x17,[x17,#0x168]', 'cbz x17,{H3o}', 'ldr w9,[x17,#0x38]', 'tst w9,#0xfff', 'b.eq {H3o}',
 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x20,x21,[sp,#0x10]', 'and w20,w9,#0xfff', 'mov x21,xzr'] + mov64(8, fnv(RP)) + [
 'str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560',
 'ldr w9,[sp,#0x28]', 'and w9,w9,#0xfff', 'cbz w9,{H3x}', 'cmp w9,w20', 'b.ne {H3x}',
 'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{H3x}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{H3x}',
 'bl @0x6ec380', 'cbz x0,{H3x}', 'cmp x0,x19', 'b.eq {H3r}',
 'ldr x9,[x0,#0x188]', 'ldr x10,[x19,#0x188]', 'cmp x9,x10', 'b.ne {H3x}',
 'ldr x9,[x0,#0x1b8]', 'ldr x10,[x19,#0x1b8]', 'cmp x9,x10', 'b.ne {H3x}',
 ('L', 'H3r')] + mov64(8, fnv(HAM)) + [
 'adrp x9,0x2209000', 'ldr x11,[x9,#0x9f8]', 'cbz x11,{H3x}', 'ldr x10,[x11,#0x60]', 'cbz x10,{H3x}',
 'ldr x12,[x11,#0x58]', 'cbz x12,{H3x}', 'udiv x13,x8,x10', 'msub x13,x13,x10,x8', 'ldr x12,[x12,x13,lsl #3]',
 'cbz x12,{H3x}', 'ldr x12,[x12]',
 ('L', 'Jlp'), 'cbz x12,{H3x}', 'ldr x14,[x12,#0x10]', 'cmp x14,x8', 'b.eq {Jfd}', 'ldr x12,[x12]', 'b {Jlp}',
 ('L', 'Jfd'), 'ldr x21,[x12,#0x18]',
 ('L', 'H3x'), 'mov x0,x21', 'ldp x20,x21,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'cbz x0,{H3o}', 'bl @0x7f0e40', 'b @0x7ec5ac',
 ('L', 'H3o'), 'ldrh w8,[x19,#0x7a0]', 'b @0x7ec590']
GA = fwsw.make_gaps2(gapasm)(0xa00000, 0xaff000); labels, code = GA.assemble(C)
for a in (0x7baf18, 0x81fb60, 0x7ec58c): assert cover(a) is None, hex(a)
code[0x7baf18] = b(0x7baf18, labels['HK1'], True); code[0x81fb60] = b(0x81fb60, labels['HK2'], False)
code[0x7ec58c] = b(0x7ec58c, labels['HK3'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK1', 'HK2', 'HK3')}, 'words', len(code))
