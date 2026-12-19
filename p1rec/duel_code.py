"""Owner 2026-12-10 (Duel, Fist path): "mark an adjacent foe; unit and marked foe can only attack each other until one is fallen.
Unit gets hit, crit and avo+5 for each turn (enemy turn counts as a turn)". Code half; data rows from duel.py.
Readings taken (posted to the owner, not yet confirmed): other units can still attack both; +5 per phase of either side with no
practical cap (32 stacks); the bonus ends with the duel; one duel at a time per unit; a marked foe that can't reach its duelist
attacks nobody.
Traced (main.mem, read only):
  - 0x6CC220(unit, &skill) adds a status (list +0x550, add 0x8535A0, then 0x6CF3B0 rebuilds); 0x6CCB40(unit, &skill) removes
    one (0x854320 on +0x550, then 0x6CF3B0). Adding a status the unit already has raises its stack count (0x853794: up to
    Skill +0x119 重複数), and flat combat stats are multiplied by the stack count (stack_pct_code.py).
  - Per-unit phase start: 0x728DC0 walks every unit of every army (0x6EC490(0xF)) and calls 0x6E0DC0(unit, &phase army)
    (phase army byte from [[0x216AED0]]+0x18; same numbers as the unit's army byte [unit+0x1B8]+0x10).
  - Target checks: 0x77F5B0 (TargetData for a tile; player menus MapTargetSelector and AITarget, whose vtable slot 2 0x77F020
    returns 1) calls 0x6CB7B0(actor, unit on tile) at 0x77F66C; 0 = the unit is not a target. The enemy attack planner
    0x121FD20 calls 0x6CB7B0(attacker, candidate) at 0x121FE88; 0 = skip the candidate. 0x6CB7B0 itself is a sight check
    (1 for the same / allied army, fog test otherwise) with 37 callers, so it is not patched; only these two call sites are.
Patches (in place; records bak_duel/written.json; globals 0x22B3E40.. in the unused .bss page tail, next to repair_hammer_code.py's):
  T: 0x77F66C and 0x121FE88 'bl 0x6CB7B0' -> bl TF: the original check, then DF(actor, target): for a hostile pair (armies
     differ and are not player / ally 0 / 3), when the actor holds a duel marker (甲k or 乙k) and its partner (the unit on the
     map holding the matching 乙k / 甲k) is on the map and is not the target -> 0. A gone partner = no restriction.
  P: 0x6E0DC0 entry 'pacibsp' -> b PH: DP(unit, phase army) first, then the original. DP: unit on the map with a duel marker:
     partner gone -> remove the marker (and the bonus on the duelist); partner there and the phase army is the duelist's or
     the partner's -> add the bonus status again (one more stack).
  G: 0x6CC240 'ldr x9, [x0, #0x6f8]' (in 0x6CC220 after the empty-skill test; 0x6CC234 is warcry_taunt_code.py's, 0x6CC238
     skill_limit_code.py's) -> b GR: when the granted status has 配置確率 0xFA (SID_[e]FW_決闘[印]): actor = unit of the
     action record [0x220D168]+8; actor and receiver have persons, are hostile, neither holds a duel marker -> the first pair
     k (1-8) no unit on the map holds: 甲k to the actor, 乙k to the receiver. Then the original instruction.
Skill handles: FNV-1 64 of the name -> 0x849560, low 15 bits (skill_limit_code.py layout), cached at 0x22B3E40 (17 words,
flag +0x44) once all are found. Army lists: [[0x220A350]+0x38] + 0x87BE0 + army*0x18, next +0x1B0, end at null or +0x188 == 0,
on the map when index +0x828 != 0 (as beckon_code.py), HP s16 +0x1EC > 0.
Also holds Shield Ally (owner 2026-12-10, data shield_ally.py): hooks GS (inside GR, 配置確率 0xFB), SB 0x794A84, GH 0x7974C8,
CM 0x79AB20, DH 0x7B960C, and a pending-death fallback at the start of PH; see the Shield Ally entry in CHANGES.md. Handle cache is now 33 words (甲 乙 印 強化 盾 護), flag +0x84.
Run after warcry_taunt_code.py and the other in-place code scripts, before skill_limit_code.py. Not tested in game."""
from dw_magic import attack_magic
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_duel/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'base.ips'): shutil.copy(BP, BK + 'base.ips')
WR = BK + 'written.json'
cur = open(BP, 'rb').read(); RECS = {}; p = 5
while cur[p:p + 4] != b'EEOF':
    a, n = struct.unpack_from('>IH', cur, p); p += 6; RECS[a] = bytearray(cur[p:p + n]); p += n
for a in (json.load(open(WR)) if os.path.exists(WR) else []): RECS.pop(a, None)
def cover(addr):
    o = addr + 0x100
    return next((a for a, v in RECS.items() if a <= o < a + len(v)), None)
from patch_publish import reserve, publish
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
reserve(gapasm, BP, RECS)
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
def fnv(t):
    h = 0xcbf29ce484222325
    for c in t.encode(): h = ((h * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF) ^ c
    return h
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x77f66c, 'bl #0x6cb7b0'), (0x77f664, 'mov x0, x23'), (0x77f668, 'mov x1, x22'), (0x77f670, 'tbz w0, #0, #0x77f6b4'),
             (0x121fe88, 'bl #0x6cb7b0'), (0x121fe80, 'mov x0, x24'), (0x121fe84, 'mov x1, x23'), (0x121fe8c, 'tbz w0, #0, #0x121fe60'),
             (0x6e0dc0, 'pacibsp'), (0x6e0dc4, 'sub sp, sp, #0x50'), (0x6e0ddc, 'ldrb w21, [x1]'), (0x6e0de0, 'ldr x8, [x0, #0x1b8]'),
             (0x728e60, 'bl #0x6e0dc0'), (0x728e58, 'ldrb w8, [x8, #0x18]'),
             (0x6cc240, 'ldr x9, [x0, #0x6f8]'), (0x6cc244, 'ldr x8, [x0, #0x6f0]'), (0x6cc23c, 'b.eq #0x6cc2a8'),
             (0x6ccb40, 'pacibsp'), (0x6ccb54, 'ldrh w8, [x1]'), (0x6ccc80, 'add x0, x19, #0x550'), (0x6ccc84, 'bl #0x854320'),
             (0x6cc360, 'add x0, x19, #0x550'), (0x6cc368, 'bl #0x8535a0'), (0x8534f0, 'ldr w8, [x1]'),
             (0x6cb7b0, 'cbz x1, #0x6cb7c4'), (0x7634c0, 'ldrb w8, [x0, #8]!'), (0x7634c8, 'bl #0x6ec380'),
             (0x8537b8, 'ldrb w11, [x11, #0x119]'),
             (0x119714c, 'adrp x8, #0x220a000'), (0x1197158, 'ldr x8, [x8, #0x350]'), (0x119715c, 'ldr x8, [x8, #0x38]'),
             (0x1197168, 'ldr x8, [x9, #0x7be0]'), (0x1197170, 'ldr x9, [x8, #0x188]'), (0x1197178, 'ldrb w8, [x8, #0x828]'),
             (0x11971b4, 'ldr x8, [x0, #0x1b0]'),
             # Shield Ally: battle run entry, the game's guard rule, side fill as 0x7941C0, combat commit (duty_redirect_code.py)
             (0x794a80, 'pacibsp'), (0x794a84, 'sub sp, sp, #0x100'), (0x7974bc, 'ldrb w9, [x8, #0x12]'), (0x7974c0, 'cmp w9, #3'),
             (0x7974a4, 'ldr x9, [x25, #8]'), (0x79748c, 'ldrb w8, [x25, #0x10]'), (0x7974f4, 'str wzr, [x25, #0x78]'), (0x7974f8, 'orr w21, w21, #8'),
             (0x794308, 'str x20, [x8, #0x28]'), (0x79430c, 'stp w9, w10, [x8, #0x58]'), (0x794310, 'stp w9, w10, [x8, #0x60]'),
             (0x794318, 'str w21, [x8, #0x38]'), (0x79431c, 'str w9, [x8, #0x68]'), (0x7942fc, 'ldrsb w10, [x20, #0x249]'),
             (0x794304, 'ldrsb w9, [x20, #0x248]'), (0x794314, 'ldr w9, [x20, #0x250]'), (0xef7b90, 'strb w8, [x19, #0x612]'),
             (0x79ab1c, 'mov x0, x19'), (0x79ab20, 'bl #0x79a6c0'),
             (0x797224, 'mov x0, x27'), (0x797218, 'mov x3, x25'), (0x797228, 'bl #0x7a7020'), (0x79720c, 'sub x1, x29, #0x50'),
             (0x7974c4, 'b.ne #0x797500'), (0x7974c8, 'ldrb w8, [x8, #0x10]'), (0x7974cc, 'ldr x9, [x19, #0x2c00]'),
             (0x7ab920, 'ldr w9, [x8, #0x70]'), (0x7a15cc, 'str w8, [x19, #0x60]'), (0x7951c0, 'bl #0x7a1560'), (0x7951d4, 'add x0, x19, #0x8f8'),
             (0x79aaf8, 'add x0, x19, #0x600'), (0x79ab0c, 'bl #0x7a2950'), (0x7a29dc, 'strh w8, [x20, #0x1ec]'), (0x7b8cb0, 'bl #0x79aaa0'),
             (0x7b8cac, 'add x0, x0, #0xb0'), (0x7b9590, 'bl #0x76dcc0'), (0x7b9588, 'mov x0, x19'), (0x7b95c8, 'ldrb w8, [x19, #0x434]'),
             (0x7b9574, 'ldrb w8, [x19, #0x13c]'), (0x7b9564, 'ldr x8, [x19, #0xc8]'), (0x7b95b8, 'ldr x8, [x19, #0x3c0]'),
             (0x7b960c, 'ldp x20, x19, [sp, #0x90]'), (0x7b9610, 'ldp x22, x21, [sp, #0x80]'), (0x7b9624, 'retab')):
    chk(a, t)
assert struct.unpack_from('<Q', mem, 0x216b010)[0] == 0x220d168
# every call of the sight check 0x6CB7B0(actor, target) in the enemy AI's target walkers (0x12xxxxx; callers.py 6cb7b0)
AISITES = (0x1214624, 0x1214838, 0x1214a20, 0x1214d38, 0x121fe88, 0x1220330, 0x1220410, 0x122d830, 0x123bf58, 0x123ff9c, 0x124365c,
           0x1243828, 0x12439e8, 0x1243bdc, 0x12515cc, 0x1251c98, 0x1251d38, 0x12a7c88, 0x12cdfa4, 0x12ce16c, 0x12ce32c, 0x12ce5b8)
for a in AISITES: chk(a, 'bl #0x6cb7b0')
# 2026-12-12 (owner: "make it so duel cannot be used again until the target falls (also the unit cannot target anyone other than the
# target marked with duel)"). Read (main.mem): the unit menu's target listing 0x776880 (Attack: 0x1A2C180 -> 0x776880; command
# skills: DirectSkillMenuItem's enable check 0x1A33A90 -> 0x778970 -> 0x776880) and its helpers 0x7789E0 / 0x779B80 / 0x780F40 /
# 0x783C50 / 0x7837B0 call the sight check 0x6CB7B0 directly (x0 = the selector's unit, x1 = the unit on the tile; only when the
# selector's vtable +0x10 says so), not through 0x77F5B0, so TF's lock never reached the player's menus. MENUSITES -> bl TF.
MENUSITES = (0x776b60, 0x7770c0, 0x778360, 0x779ae0, 0x77a278, 0x77a768, 0x78152c, 0x783e10, 0x783874)
for a in MENUSITES: chk(a, 'bl #0x6cb7b0'); chk(a - 4, 'mov x1, x%d' % {0x776b60: 23, 0x7770c0: 23, 0x779ae0: 23, 0x77a278: 20, 0x77a768: 24, 0x78152c: 25, 0x783e10: 23, 0x783874: 20}[a]) if a != 0x778360 else chk(a - 8, 'ldr x1, [sp, #0x58]')
# DE at 0x1A33B88 'bl 0x778970' (x0 = the target selector, +0x28 = the skill index (& 0xFFF in the game, 0x7FFF with skill_limit_code.py); x20 = the unit): SID_FW_決闘 and the
# unit holds any duel marker (MINE < 16) -> 0 (the command is not available), else the original call.
chk(0x1a33b88, 'bl #0x778970'); chk(0x1a33b84, 'str w8, [sp, #0x30]'); chk(0x1a33b80, 'add x0, sp, #8')
mo = struct.unpack_from('<I', mem, 4)[0]; assert mem[mo:mo + 4] == b'MOD0'
assert mo + struct.unpack_from('<I', mem, mo + 12)[0] == 0x22b3d08
G = 0x22b3e40; GP = G & ~0xfff; O = G & 0xfff   # 33 handle words (甲1..8, 乙1..8, bonus, 盾1..8, 護1..8), +0x84 flag
G2 = 0x22b3ed0; O2 = G2 & 0xfff   # Shield Ally: +0 battle (SB), +0x20 shielder whose death is pending (CM -> DH / PH)
assert G >= 0x22b3e20 and G + 0x88 <= G2 and G2 + 0x18 < 0x22b3fa8 and G2 & ~0xfff == GP
NAMES = ['SID_[e]FW_決闘[甲%d]' % k for k in range(1, 9)] + ['SID_[e]FW_決闘[乙%d]' % k for k in range(1, 9)] + ['SID_[e]FW_決闘[強化]'] + \
        ['SID_[e]FW_盾の守り[盾%d]' % k for k in range(1, 9)] + ['SID_[e]FW_盾の守り[護%d]' % k for k in range(1, 9)]   # 17..24 / 25..32
_n = [0]
def army(dst, src):   # w<dst> = army byte of unit x<src> (9 if no army record); clobbers x9
    _n[0] += 1; L = 'ar%d' % _n[0]
    return ['ldr x9,[x%d,#0x1b8]' % src, 'mov w%d,#9' % dst, 'cbz x9,{%s}' % L, 'ldrb w%d,[x9,#0x10]' % dst, ('L', L)]
def hostile(wa, wb, no):   # branches to {no} when armies wa / wb are not hostile; clobbers w9, w10
    return ['cmp w%d,w%d' % (wa, wb), 'b.eq {%s}' % no, 'add w9,w%d,w%d' % (wa, wb), 'cmp w9,#3', 'b.ne {%s_h}' % no,
            'mul w10,w%d,w%d' % (wa, wb), 'cbz w10,{%s}' % no, ('L', '%s_h' % no)]
LOGON = '--log' in sys.argv
DWLOG = '--dwlog' in sys.argv   # 2026-12-14 TEMPORARY (never ship): Dual Wield pick lines FWP / FWQ / FWB / FWA
DVLOG = '--dvlog' in sys.argv   # 2026-12-14 TEMPORARY (never ship): only BCS's FWb / FWV lines
SLOG = '--slog' in sys.argv   # 2026-12-12 TEMPORARY Shield Ally measuring build (never ship): FWS (SB per side), FWg (GS), FWH (GH)
if LOGON or SLOG or DVLOG or DWLOG:   # TEMPORARY measuring build, never ship: LOG / HEX as in miss_log.py
    C0 = [('L', 'LOG'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x4,x5,[sp,#0x30]',
     'stp x6,x7,[sp,#0x40]', 'stp x8,x14,[sp,#0x50]', 'stp x15,x16,[sp,#0x60]', 'str x17,[sp,#0x70]', 'mrs x14,nzcv', 'str x14,[sp,#0x78]',
     'add x1,sp,#0x80', 'mov w16,#0x46', 'strb w16,[x1],#1', 'mov w16,#0x57', 'strb w16,[x1],#1', 'strb w9,[x1],#1',
     'bl {HEX}', 'mov x10,x11', 'bl {HEX}', 'mov x10,x12', 'bl {HEX}', 'mov x10,x13', 'bl {HEX}',
     'add x0,sp,#0x80', 'mov x1,#39', 'svc #0x27',
     'ldr x14,[sp,#0x78]', 'msr nzcv,x14', 'ldr x17,[sp,#0x70]', 'ldp x15,x16,[sp,#0x60]', 'ldp x8,x14,[sp,#0x50]', 'ldp x6,x7,[sp,#0x40]',
     'ldp x4,x5,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0xb0', 'ret',
     ('L', 'HEX'), 'mov w16,#0x20', 'strb w16,[x1],#1', 'mov w14,#28',
     ('L', 'HXl'), 'lsr w15,w10,w14', 'and w15,w15,#0xf', 'add w16,w15,#0x30', 'add w17,w15,#0x57', 'cmp w15,#10', 'csel w16,w16,w17,lo',
     'strb w16,[x1],#1', 'subs w14,w14,#4', 'b.ge {HXl}', 'ret']
C = []
# ---- HC: x0 = handle table (G) or 0 when a row is missing
C += [('L', 'HC'), 'adrp x16,%#x' % GP, 'add x16,x16,#%#x' % O, 'ldr w17,[x16,#0x84]', 'cbz w17,{HCl}', 'mov x0,x16', 'ret',
      ('L', 'HCl'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'mov x19,x16']
for k, nme in enumerate(NAMES):
    C += mov64(8, fnv(nme)) + ['str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560',
                               'ldr w8,[sp,#0x28]', 'and w8,w8,#0x7fff', 'cbnz w8,{HCk%d}' % k, 'b {HCz}', ('L', 'HCk%d' % k), 'str w8,[x19,#%#x]' % (4 * k)]
C += ['mov w8,#1', 'str w8,[x19,#0x84]', 'mov x0,x19', 'b {HCo}', ('L', 'HCz'), 'mov x0,#0',
      ('L', 'HCo'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
# ---- HAS(x0 unit, w1 handle) -> w0 1 / 0 (skill set +0x6D0, 0x8534F0)
C += [('L', 'HAS'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'add x1,sp,#0x10',
      'bl @0x8534f0', 'and w0,w0,#1', 'ldp x29,x30,[sp],#0x20', 'ret']
# ---- ADD / REM(x0 unit, w1 handle): 0x6CC220 / 0x6CCB40
for lab, fn in (('ADD', 0x6cc220), ('REM', 0x6ccb40)):
    C += [('L', lab), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x1,sp,#0x10', 'bl @%#x' % fn,
          'ldp x29,x30,[sp],#0x20', 'ret']
# ---- MINE(x0 unit) -> w0 = slot k (0-15) of the first duel marker it holds, or 16; x1 = handle table
C += [('L', 'MINE'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0',
      'bl {HC}', 'mov w20,#16', 'mov x21,x0', 'cbz x0,{Mo}', 'mov w20,#0',
      ('L', 'Ml'), 'ldr w1,[x21,w20,uxtw #2]', 'mov x0,x19', 'bl {DStatus}', 'cbnz w0,{Mo}', 'add w20,w20,#1', 'cmp w20,#16', 'b.lo {Ml}',
      ('L', 'Mo'), 'mov w0,w20', 'mov x1,x21', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
# ---- TF(x0 actor, x1 target): original sight check, then the duel lock
C += [('L', 'TF'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0', 'mov x20,x1',
      'bl @0x6cb7b0', 'and w0,w0,#1', 'cbz w0,{To}', 'cbz x19,{T1}', 'cbz x20,{T1}'] + army(21, 19) + army(22, 20) + hostile(21, 22, 'T1') + [
      'mov x0,x20', 'bl {INV}', 'cbnz w0,{T0}',
      'mov x0,x19', 'bl {MINE}', 'cmp w0,#16', 'b.hs {T1}', 'eor w8,w0,#8', 'ldr w21,[x1,w8,uxtw #2]',
      'mov x0,x20', 'mov w1,w21', 'bl {DStatus}', 'cbnz w0,{T1}', ('L', 'T0'), 'mov w0,#0', 'b {To}',
      ('L', 'T1'), 'mov w0,#1',
      ('L', 'To'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
# ---- TFA(x0 actor, x1 target): the enemy AI's target walkers. TF, then War Cry's taunt: an actor that holds the War Cry debuff
#      only sees the hostile unit that holds the taunt marker, while such a unit is alive on the map. A live duel goes first.
# --log: line "FWT lr actorHP targetHP result|MINE(actor)<<8" for every sight check of the AI (x20 may be the taunter by then)
TLOG = ['mov w22,w0', 'cbz x19,{TLx}', 'cbz x20,{TLx}', 'mov x0,x19', 'bl {MINE}', 'orr w13,w22,w0,lsl #8', 'ldr x10,[sp,#8]',
        'ldrsh w11,[x19,#0x1ec]', 'ldrsh w12,[x20,#0x1ec]', 'mov w9,#0x54', 'bl {LOG}', ('L', 'TLx'), 'mov w0,w22'] if '--log' in sys.argv else []
def _hd(name, dst): return mov64(8, fnv(name)) + ['str x8,[sp,#0x30]', 'str wzr,[sp,#0x38]', 'add x0,sp,#0x38', 'add x1,sp,#0x30', 'bl @0x849560',
                                                  'ldr w%d,[sp,#0x38]' % dst, 'and w%d,w%d,#0x7fff' % (dst, dst)]
C2 = [('L', 'TFA'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0', 'mov x20,x1',
      'bl {TF}', 'cbz w0,{TAo}', 'cbz x19,{TA1}', 'cbz x20,{TA1}'] + army(21, 19) + army(22, 20) + hostile(21, 22, 'TA1') + [
      'mov x0,x19', 'bl {MINE}', 'cmp w0,#16', 'b.hs {TAw}', 'eor w8,w0,#8', 'ldr w0,[x1,w8,uxtw #2]', 'bl {FIND}', 'cbnz x0,{TA1}',
      ('L', 'TAw')] + _hd('SID_[e]FW_鬨の声[効果]', 22) + ['cbz w22,{TA1}', 'mov x0,x19', 'mov w1,w22', 'bl {HAS}', 'cbz w0,{TA1}'] + \
      _hd('SID_[e]FW_鬨の声[挑発]', 22) + ['cbz w22,{TA1}', 'mov x0,x20', 'mov w1,w22', 'bl {HAS}', 'cbnz w0,{TA1}',
      'mov w0,w22', 'bl {FIND}', 'cbz x0,{TA1}', 'mov x20,x0'] + army(22, 20) + hostile(21, 22, 'TA2') + ['mov w0,#0', 'b {TAo}',
      ('L', 'TA2'), ('L', 'TA1'), 'mov w0,#1',
      ('L', 'TAo')] + TLOG + ['ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
# ---- PH: 0x6E0DC0 entry
C += [('L', 'PH'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]',
      # Shield Ally: a shielder left at 0 HP that no death sequence took (pending, set by CM) gets 1 HP back
      'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % O2, 'ldr x10,[x9,#0x20]', 'cbz x10,{PHn}', 'str xzr,[x9,#0x20]', 'ldrsh w11,[x10,#0x1ec]',
      'cmp w11,#0', 'b.gt {PHn}', 'mov w11,#1', 'strh w11,[x10,#0x1ec]', ('L', 'PHn'),
      'ldrb w1,[x1]', 'bl {DP}',
      'ldp x0,x1,[sp,#0x10]', 'ldrb w1,[x1]', 'bl {RVP}',   # 2026-12-13 Rev Up: phase-start position
      'ldp x0,x1,[sp,#0x10]', 'ldrb w1,[x1]', 'bl {FXP}',   # 2026-12-13 Backstab / Soar: hidden / shown on the map
      # 2026-12-13 Shield Ally turn 2 (owner: "in turn 2 the guarding does not work anymore"): the original runs as a call, then PHX
      'ldp x0,x1,[sp,#0x10]', 'bl {PHO}', 'str x0,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'bl {PHX}', 'ldr x0,[sp,#0x20]',
      'ldp x29,x30,[sp],#0x30', 'ret',
      ('L', 'PHO'), 'pacibsp', 'b @0x6e0dc4']
# ---- DP(x0 unit, w1 phase army)
C += [('L', 'DP'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
      'mov x19,x0', 'mov w20,w1', 'cbz x19,{Do}', 'ldr x8,[x19,#0x188]', 'cbz x8,{Do}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{Do}',
      'mov x0,x19', 'bl {PhaseDuel}', 'cmp w0,#16', 'b.hs {Do}', 'mov w21,w0', 'mov x22,x1', 'mov x0,x2'] + (['mov x12,x0', 'mov w10,w21', 'ldrsh w11,[x19,#0x1ec]', 'mov w13,w20', 'mov w9,#0x44', 'bl {LOG}'] if LOGON else []) + ['cbnz x0,{Dp}',
      'ldr w1,[x22,w21,uxtw #2]', 'mov x0,x19', 'bl {REM}', 'cmp w21,#8', 'b.hs {Do}', 'ldr w1,[x22,#0x40]', 'mov x0,x19', 'bl {REM}', 'b {Do}',
      ('L', 'Dp'), 'mov x23,x0', 'cmp w21,#8', 'b.hs {Do}'] + army(24, 19) + ['cmp w20,w24', 'b.eq {Db}'] + army(24, 23) + [
      'cmp w20,w24', 'b.ne {Do}',
      ('L', 'Db'), 'ldr w1,[x22,#0x40]', 'mov x0,x19', 'bl {ADD}',
      ('L', 'Do'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
# ---- GR: 0x6CC240 in 0x6CC220 (x0 receiving unit, x1 &skill)
# GVC (2026-12-14 night, owner: "duel still does not have voiceline. how did you fix it for war cry?" / "Duel does not go into a fight.
#  It only marks the target"): when the duel pair is placed (Duel's mark granted, actor x19 got 甲k), the actor says the mark row's
#  演出ボイス (row +0x350; duel_voice.py sets SID_[e]FW_決闘[印] to War Cry's 'Strategy') through 0x820BC4(unit, voice category, s0
#  1.0): the game's map-unit voice call, 'V_AV_<VoiceID>_<Arg>' -> 0x10B4190 (as the battle scene's 0x10B0500), returns w0, no x8
#  result. Read (main.mem): the skill's own 演出ボイス is read only at 0x10F7978 (ActionRazeBlaze, built only for jh('OverBlaze1')), so
#  the data alone never played on the map. NOT traced: what plays War Cry's shout (Eden log 12-14: War Cry runs the map gesture
#  0x7BAE60 and the sound call 0x7AE860; Duel's route was not logged, Duel stayed greyed out in that test).
GVC = ['ldr x1,[sp,#0x38]', 'ldr w8,[x1]', 'and w8,w8,#0x7fff', 'adrp x9,0x2209000', 'ldr x9,[x9,#0x9f0]', 'ldr x9,[x9,#0x40]', 'ldr x9,[x9,x8,lsl #3]',
       'cbz x9,{Gd}', 'ldr x1,[x9,#0x350]', 'cbz x1,{Gd}'] + (['mov w9,#0x56', 'mov x10,x19', 'mov x11,x1', 'ldr w12,[x1]', 'mov x13,#0', 'bl {LOG}'] if LOGON or DVLOG else []) + [
       'mov x0,x19', 'fmov s0,#1.0', 'bl @0x820bc4']
C += [('L', 'GR')] + (['stp x29,x30,[sp,#-0x40]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x30]', 'mov w9,#0x67', 'mov x10,x0', 'ldr w11,[x1]', 'adrp x12,0x220d000', 'ldr x12,[x12,#0x168]', 'mov x13,x30', 'bl {LOG}', 'ldr x13,[sp,#0x30]', 'ldp x11,x12,[sp,#0x20]', 'ldp x9,x10,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40'] if LOGON else []) + ['stp x29,x30,[sp,#-0x20]!', 'stp x0,x1,[sp,#0x10]', 'bl {GV}', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ldr w16,[x1]', 'and w16,w16,#0x7fff', 'cbz w16,{Gorig}', 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f0]', 'ldr x17,[x17,#0x40]',
      'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{Gorig}', 'ldrb w16,[x17,#0x27a]', 'cmp w16,#0xfb', 'b.eq {GS}', 'cmp w16,#0xfa', 'b.ne {Gorig}',
      'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]',
      'mov x20,x0'] + ([ 'mov w8,#1', 'str w8,[sp,#0x40]' ] if LOGON else []) + ['cbz x20,{Gd}', 'ldr x8,[x20,#0x188]', 'cbz x8,{Gd}',
      'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{Gd}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{Gd}', 'bl @0x6ec380',
      'cbz x0,{Gd}', 'mov x19,x0'] + ([ 'mov w8,#2', 'str w8,[sp,#0x40]' ] if LOGON else []) + ['cmp x19,x20', 'b.eq {Gd}', 'ldr x8,[x19,#0x188]', 'cbz x8,{Gd}'] + army(21, 19) + army(22, 20) + \
     hostile(21, 22, 'Gd') + ([ 'mov w8,#3', 'str w8,[sp,#0x40]' ] if LOGON else []) + [
      'mov x0,x19', 'bl {MINE}', 'cmp w0,#16', 'b.lo {Gd}', 'mov x0,x20', 'bl {MINE}', 'cmp w0,#16', 'b.lo {Gd}', 'cbz x1,{Gd}', 'mov x22,x1'] + ([ 'mov w8,#4', 'str w8,[sp,#0x40]' ] if LOGON else []) + [
      'mov w21,#0',
      ('L', 'Gk'), 'ldr w0,[x22,w21,uxtw #2]', 'bl {DOwner}', 'cbnz x0,{Gn}', 'add w8,w21,#8', 'ldr w0,[x22,w8,uxtw #2]', 'bl {DOwner}', 'cbnz x0,{Gn}',
      'ldr w1,[x22,w21,uxtw #2]', 'mov x0,x19', 'bl {ADD}', 'add w8,w21,#8', 'ldr w1,[x22,w8,uxtw #2]', 'mov x0,x20', 'bl {ADD}'] + ([ 'mov w8,#5', 'str w8,[sp,#0x40]' ] if LOGON else []) + GVC + ['b {Gd}',
      ('L', 'Gn'), 'add w21,w21,#1', 'cmp w21,#8', 'b.lo {Gk}',
      ('L', 'Gd')] + (['cbz x20,{Gdx}', 'ldr w10,[sp,#0x40]', 'mov w11,w21', 'ldrsh w12,[x20,#0x1ec]', 'mov x13,x19', 'mov w9,#0x47', 'bl {LOG}', ('L', 'Gdx')] if LOGON else []) + ['ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50',
      ('L', 'Gorig'), 'ldr x9,[x0,#0x6f8]', 'b @0x6cc244']

# ======== Shield Ally (owner 2026-12-10; data shield_ally.py). See the Shield Ally entry in CHANGES.md for the trace.
# SM(x0 unit) -> w0 = k of the first shield marker it holds (0-7 盾k, 8-15 護k) or 16; x1 = handle table + 17*4
C += [('L', 'SM'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0',
      'bl {HC}', 'mov w20,#16', 'add x21,x0,#0x44', 'cbz x0,{SMo}', 'mov w20,#0',
      ('L', 'SMl'), 'ldr w1,[x21,w20,uxtw #2]', 'mov x0,x19', 'bl {HAS}', 'cbnz w0,{SMo}', 'add w20,w20,#1', 'cmp w20,#16', 'b.lo {SMl}',
      ('L', 'SMo'), 'mov w0,w20', 'mov x1,x21', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
# GS: grant of the 0xFB mark (in GR's frame layout): actor / receiver allied, neither shielding nor shielded -> 盾k / 護k
C += [('L', 'GS'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]',
      'mov x20,x0'] + (['mov x19,#0', 'mov w21,#0xee'] if SLOG else []) + ['cbz x20,{GSd}', 'ldr x8,[x20,#0x188]', 'cbz x8,{GSd}',
      'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{GSd}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{GSd}', 'bl @0x6ec380',
      'cbz x0,{GSd}', 'mov x19,x0', 'cmp x19,x20', 'b.eq {GSd}', 'ldr x8,[x19,#0x188]', 'cbz x8,{GSd}'] + army(21, 19) + army(22, 20) + [
      'cmp w21,w22', 'b.eq {GSa}', 'add w9,w21,w22', 'cmp w9,#3', 'b.ne {GSd}', 'mul w10,w21,w22', 'cbnz w10,{GSd}', ('L', 'GSa'),
      'mov x0,x19', 'bl {SM}', 'cmp w0,#16', 'b.lo {GSd}', 'mov x0,x20', 'bl {SM}', 'cmp w0,#16', 'b.lo {GSd}', 'mov x22,x1', 'mov w21,#0',
      ('L', 'GSk'), 'ldr w0,[x22,w21,uxtw #2]', 'bl {FIND}', 'cbnz x0,{GSn}', 'add w8,w21,#8', 'ldr w0,[x22,w8,uxtw #2]', 'bl {FIND}', 'cbnz x0,{GSn}',
      'ldr w1,[x22,w21,uxtw #2]', 'mov x0,x19', 'bl {ADD}', 'add w8,w21,#8', 'ldr w1,[x22,w8,uxtw #2]', 'mov x0,x20', 'bl {ADD}', 'mov w0,w21', 'mov x1,x19', 'mov x2,x20', 'bl {GST}', 'b {GSd}',
      ('L', 'GSn'), 'add w21,w21,#1', 'cmp w21,#8', 'b.lo {GSk}',
      ('L', 'GSd')] + (['mov w10,w21', 'mov x11,x19', 'mov x12,x20', 'mov w13,#0', 'mov w9,#0x67', 'bl {LOG}'] if SLOG else []) + ['ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'b {Gorig}']
# SB: 0x794A84 (2nd word of the battle run 0x794A80; the 1st is aura_refresh_code's hook, which returns here) (battle run; sides 0 / 1 set). x0 = battle, sides at +0x10 + n*0x2F8.
C += [('L', 'SBH'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'bl {SB}', 'ldp x0,x1,[sp,#0x10]',
      'ldp x29,x30,[sp],#0x20', 'sub sp,sp,#0x100', 'b @0x794a88']
C += [('L', 'SB'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
      'mov x19,x0', 'adrp x16,%#x' % GP, 'add x16,x16,#%#x' % O2, 'str x19,[x16]', 'stp xzr,xzr,[x16,#8]', 'mov w20,#0',
      # 2026-12-12 (owner: "the camera goes dark if i heal the guarded unit"): fill the guard side only when the two main units are hostile
      'mov w24,#0', 'ldr x8,[x19,#0x28]', 'cbz x8,{SBh0}', 'ldr x10,[x19,#0x320]', 'cbz x10,{SBh0}'] + army(21, 8) + army(22, 10) + hostile(21, 22, 'SBh0') + [
      # 2026-12-12 (owner: "Send me proof that Tobias guarded Sophia when enemy attacks Sophia"): only real battles (battle +0x2C0C bit 0 clear)
      # get the guard side, so forecasts and the enemy AI see the normal hit and still attack the guarded unit
      'mov w9,#0x2c0c', 'ldrb w9,[x19,x9]', 'and w9,w9,#1', 'cbnz w9,{SBh0}',
      'mov w24,#1', 'ldr x0,[x19,#0x28]', 'bl {RVS}', ('L', 'SBh0'),   # 2026-12-13 Rev Up: Atk + spaces moved (RVS)
      ('L', 'SBs'), 'mov w9,#0x2f8', 'umaddl x21,w20,w9,x19', 'add x21,x21,#0x10', 'add w10,w20,#2', 'umaddl x22,w10,w9,x19', 'add x22,x22,#0x10',
      'mov x23,#0', 'ldr x0,[x21,#0x18]', 'cbz x0,{SBc}', 'bl {SBF}', 'cbnz x0,{SBf}', 'ldr x0,[x21,#0x18]', 'bl {SM}', 'cmp w0,#8', 'b.lo {SBc}', 'cmp w0,#16', 'b.hs {SBc}',
      'sub w8,w0,#8', 'ldr w0,[x1,w8,uxtw #2]', 'ldr x1,[x21,#0x18]', 'bl {FINDA}', 'cbz x0,{SBc}', ('L', 'SBf'), 'ldr x8,[x19,#0x28]', 'cmp x8,x0', 'b.eq {SBc}',
      'ldr x8,[x19,#0x320]', 'cmp x8,x0', 'b.eq {SBc}', 'mov x23,x0',
      ('L', 'SBc'), 'cbnz w24,{SBk}', 'mov x23,#0', ('L', 'SBk'), ] + (['ldr x0,[x21,#0x18]', 'mov w13,#0xff', 'cbz x0,{SBl}', 'bl {SM}', 'mov w13,w0', ('L', 'SBl'), 'cmp w13,#16', 'b.hs {SBl2}', 'ldr x8,[x22,#0x18]', 'ldrb w9,[x22,#0x12]', 'orr w13,w13,w9,lsl #8', 'orr w13,w13,w20,lsl #16', 'orr w13,w13,w24,lsl #20', 'ldr x10,[x21,#0x18]', 'mov x11,x23', 'mov x12,x8', 'mov w9,#0x53', 'bl {LOG}', ('L', 'SBl2')] if SLOG else []) + ['ldr x8,[x22,#0x18]', 'ldrb w9,[x22,#0x12]', 'cbz x23,{SBclr}',   # a pending guard always takes the partner side (owner 2026-12-10: a second pair in the same turn did not fire)

      ('L', 'SBfill'), 'str x23,[x22,#0x18]', 'ldrsb w9,[x23,#0x248]', 'ldrsb w10,[x23,#0x249]', 'stp w9,w10,[x22,#0x48]', 'stp w9,w10,[x22,#0x50]',
      'ldr w9,[x23,#0x250]', 'str w9,[x22,#0x58]',
      'adrp x11,0x2209000', 'ldr x11,[x11,#0x9f8]', 'ldr x11,[x11,#0x40]', 'add x12,x23,#0x33c', 'mov w13,#0',
      ('L', 'SBw'), 'ldrh w14,[x12]', 'cbz w14,{SBwn}', 'ldrb w15,[x12,#3]', 'and w15,w15,#1', 'cbz w15,{SBwn}', 'ldr x15,[x11,x14,lsl #3]', 'cbz x15,{SBwn}',
      'ldrb w15,[x15,#0x48]', 'cmp w15,#8', 'b.lo {SBwf}',
      ('L', 'SBwn'), 'add x12,x12,#8', 'add w13,w13,#1', 'cmp w13,#30', 'b.lo {SBw}', 'mov w13,#-1',
      ('L', 'SBwf'), 'str w13,[x22,#0x28]', 'mov w9,#3', 'strb w9,[x22,#0x12]', 'b {SBn}',
      ('L', 'SBclr'), 'cmp w9,#3', 'b.ne {SBn}', 'cbz x8,{SBn}', 'mov x0,x8', 'bl {SM}', 'cmp w0,#8', 'b.hs {SBn}',   # only a stale shielder (a 盾 holder), never the game's own guard
      'str xzr,[x22,#0x18]', 'strb wzr,[x22,#0x12]',
      ('L', 'SBn'), 'add w20,w20,#1', 'cmp w20,#2', 'b.lo {SBs}',
      'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret']
# GH: 0x7974C8 'ldrb w8, [x8, #0x10]' (the game's guard rule, partner side x8 has state 3; x25 = strike, +0x78 damage):
# when the guard is a shielder (holds a 盾 marker), it takes (damage + 1) / 2 off its battle HP (side +0x60, logged per
# strike and written to the unit by the commit 0x7A2950, as for every side); a shielder already at 0 no longer guards
# (the strike goes on to 0x797500, the normal hit on the ally).
# 2026-12-13: the blocked hit's damage is not in the struck side's +0x78 yet at this point (Eden log: 0 in every guard fight,
# so the shielder never lost HP). The normal hit path gets it from 0x7A6970(attacking side x27) (0x797708, then stored at
# 0x797EB8), a pure function (no stores), so GH calls it here.
C += [('L', 'GH'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x8,[sp,#0x20]', 'mov x19,x8',
      'ldr x0,[x19,#0x18]', 'cbz x0,{GHr}', 'bl {SM}', 'cmp w0,#8', 'b.hs {GHr}',
      'ldr w9,[x19,#0x60]', 'cmp w9,#0', 'b.le {GHu}',
      'bl {GBdamage}', 'mov w20,w0'] + (['mov w10,w20', 'ldr w11,[x19,#0x60]', 'ldr x12,[x19,#0x18]', 'mov w13,#0', 'mov w9,#0x48', 'bl {LOG}'] if SLOG else []) + [
      'cmp w20,#0', 'b.le {GHr}','ldr w9,[x19,#0x60]',
      'add w16,w20,#1', 'lsr w16,w16,#1', 'sub w9,w9,w16', 'mov w10,#1', 'cmp w9,#1', 'csel w9,w9,w10,gt', 'str w9,[x19,#0x60]',   # 2026-12-13: down to 1 HP (Eden: a guard left at 0 HP was not removed, it stayed on the map at 0 HP and stopped guarding)
      ('L', 'GHr'), 'ldr x8,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30',
      'ldrb w8,[x8,#0x10]', 'b @0x7974cc',
      ('L', 'GHu'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'b @0x797500']
# GM: 0x7975B4 'ldr x0, [x27, #0x40]' (the strike routine's miss path; reached only in a real fight, after the hit roll at 0x7973E4 or the
# defender's dodge-skill test at 0x797554) (owner 2026-12-15: "if a hit would miss the guarded unit, make it still hit the guarding unit so
# the guarding unit doesn't walk back stuck"): when the struck side's partner side is set up as its guard (state 3, the test of the game's
# guard rule at 0x79748C..0x7974C4) and that guard is a shielder (holds a 盾 marker) with HP left, the strike goes to the hit path 0x797558
# instead (its crit roll, then 0x7973F8 -> the guard rule -> GH: the guard takes it). Registers there: x28 = [sp,#0x10] (loaded on both
# ways in), w21 / w22 crit and roll, x23 / w26 set at 0x797558; GM keeps x19..x28. Any other miss runs as before.
GMB = [('L', 'GM'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x19,[sp,#0x10]',
      'ldrb w8,[x25,#0x10]', 'cmp w8,#3', 'b.hi {GMi}', 'adrp x9,0x1b3a000', 'add x9,x9,#0xbc0', 'ldr x8,[x9,x8,lsl #3]',
      ('L', 'GMi'), 'ldr x9,[x25,#8]', 'mov w10,#0x2f8', 'madd x19,x8,x10,x9', 'add x19,x19,#0x10',
      'ldrb w9,[x19,#0x12]', 'cmp w9,#3', 'b.ne {GMn}',
      'ldr x0,[x19,#0x18]', 'cbz x0,{GMn}', 'bl {SMX}', 'cmp w0,#8', 'b.hs {GMn}',
      'ldr w9,[x19,#0x60]', 'cmp w9,#0', 'b.le {GMn}',
      'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'b @0x797558',
      ('L', 'GMn'), 'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ldr x0,[x27,#0x40]', 'b @0x7975b8']
# CG: 0x763EF8 'bl 0x6CAF30' (after a player unit's action: may it move again (canto)? x0 = the unit) (owner 2026-12-12:
# "tobias' horse triggered canto after guarding which shouldn't be - guarding should end the unit's turn"): a unit that
# holds a 盾 marker (it has just used Shield Ally this turn) gets no canto.
C += [('L', 'CG'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str x19,[sp,#0x10]', 'mov x19,x0', 'bl @0x6caf30', 'and w0,w0,#1', 'cbz w0,{CGo}',
      'mov x0,x19', 'bl {SM}', 'cmp w0,#8', 'cset w0,hs',
      ('L', 'CGo'), 'ldr x19,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'ret']
# CM: 0x79AB20 'bl 0x79A6C0' (combat commit, after the HP loop and duty_redirect_code.py's D): a shielder on side 2 / 3
# (holds a 盾 marker) whose HP the commit set to 0 -> pending death (G2 +0x20).
C += [('L', 'CM'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]', 'mov x19,x0', 'mov w20,#2',
      ('L', 'CMs'), 'mov w9,#0x2f8', 'umaddl x8,w20,w9,x19', 'ldr x21,[x8,#0x28]', 'cbz x21,{CMn}', 'ldrsh w9,[x21,#0x1ec]', 'cmp w9,#0', 'b.gt {CMn}',
      'mov x0,x21', 'bl {SM}', 'cmp w0,#8', 'b.hs {CMn}', 'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % O2, 'str x21,[x9,#0x20]',
      ('L', 'CMn'), 'add w20,w20,#1', 'cmp w20,#4', 'b.lo {CMs}',
      'mov x0,x19', 'ldr x21,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'b @0x79a6c0']
# DH: 0x7B960C 'ldp x20, x19, [sp, #0x90]' (epilogue of the map battle's after-combat step 0x7B8C80, x19 = proc, battle at
# proc +0xB0; it has just started ProcUnitDead with 0x76DCC0(proc, unit) for side 0 or 1 when that side's dead flag +0x7C bit 0
# is set and battle +0x2C0C bit 0 is clear): a pending shielder still at 0 HP -> the same 0x76DCC0(proc, shielder) when no
# side 0 / 1 death was started, else 1 HP (only one death sequence per combat is started here).
C += [('L', 'DH'), 'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % O2, 'ldr x1,[x9,#0x20]', 'cbz x1,{DHo}', 'str xzr,[x9,#0x20]',
      'ldrsh w10,[x1,#0x1ec]', 'cmp w10,#0', 'b.gt {DHo}', 'mov w10,#0x2c0c',
      'ldr x8,[x19,#0xc8]', 'ldrb w8,[x8,x10]', 'and w8,w8,#1', 'cbnz w8,{DHb}', 'ldrb w8,[x19,#0x13c]', 'and w8,w8,#1', 'cbnz w8,{DH1}',
      ('L', 'DHb'), 'ldr x8,[x19,#0x3c0]', 'ldrb w8,[x8,x10]', 'and w8,w8,#1', 'cbnz w8,{DHk}', 'ldrb w8,[x19,#0x434]', 'and w8,w8,#1', 'cbnz w8,{DH1}',
      ('L', 'DHk'), 'mov x0,x19', 'bl @0x76dcc0', 'b {DHo}',
      ('L', 'DH1'), 'mov w10,#1', 'strh w10,[x1,#0x1ec]',
      ('L', 'DHo'), 'ldp x20,x19,[sp,#0x90]', 'b @0x7b9610']
# ---- PAIR(x0 actor, x1 receiver): the duel pair itself (GR's rule): both have persons, hostile, neither holds a duel marker
#      -> the first pair k no unit on the map holds: 甲k to the actor, 乙k to the receiver.
# ---- DS: 0x797224 'mov x0, x27' in the strike routine (x27 attacking side, x25 defending side; side +8 battle, +0x18 unit,
#      +0x38 action skill row): a real strike (battle +0x2C0C bit 0 clear) whose action skill is SID_FW_決闘 -> PAIR.
#      Measured 2026-12-12 (Eden, FWG log): the commit never calls 0x6CC220 with SID_[e]FW_決闘[印] for Duel, so GR never ran.
C2 += [('L', 'PAIR'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'mov x19,x0', 'mov x20,x1',
       'mov w21,#0x100', 'cbz x19,{Pd}', 'cbz x20,{Pd}', 'cmp x19,x20', 'b.eq {Pd}', 'ldr x8,[x19,#0x188]', 'cbz x8,{Pd}', 'ldr x8,[x20,#0x188]', 'cbz x8,{Pd}'] + \
      army(21, 19) + army(22, 20) + hostile(21, 22, 'Pd0') + [
       'mov w21,#0x200', 'mov x0,x19', 'bl {MINE}', 'cmp w0,#16', 'b.lo {Pd}', 'mov w21,#0x300', 'mov x0,x20', 'bl {MINE}', 'cmp w0,#16', 'b.lo {Pd}',
       'mov w21,#0x400', 'cbz x1,{Pd}', 'mov x22,x1', 'mov w21,#0',
       ('L', 'Pk'), 'ldr w0,[x22,w21,uxtw #2]', 'bl {DOwner}', 'cbnz x0,{Pn}', 'add w8,w21,#8', 'ldr w0,[x22,w8,uxtw #2]', 'bl {DOwner}', 'cbnz x0,{Pn}',
       'ldr w1,[x22,w21,uxtw #2]', 'mov x0,x19', 'bl {ADD}', 'add w8,w21,#8', 'ldr w1,[x22,w8,uxtw #2]', 'mov x0,x20', 'bl {ADD}', 'b {Pd}',
       ('L', 'Pn'), 'add w21,w21,#1', 'cmp w21,#8', 'b.lo {Pk}', 'b {Pd}',
       ('L', 'Pd0'), 'mov w21,#0x180',
       ('L', 'Pd')] + (['cbz x19,{Pdx}', 'cbz x20,{Pdx}', 'mov w10,w21', 'ldrsh w11,[x19,#0x1ec]', 'ldrsh w12,[x20,#0x1ec]', 'mov x13,x30', 'mov w9,#0x50', 'bl {LOG}',
                       ('L', 'Pdx')] if LOGON else []) + [
       'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
C2 += [('L', 'DS'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]',
       'ldr x8,[x27,#8]', 'cbz x8,{DSo}', 'mov w9,#0x2c0c', 'ldrb w8,[x8,x9]', 'and w8,w8,#1', 'cbnz w8,{DSo}',
       'ldr x8,[x27,#0x38]', 'cbz x8,{DSo}', 'ldrh w19,[x8,#0x10]', 'and w19,w19,#0x7fff', 'cbz w19,{DSo}'] + mov64(8, fnv('SID_FW_決闘')) + [
       'str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560', 'ldr w8,[sp,#0x28]', 'and w8,w8,#0x7fff',
       'cmp w8,w19', 'b.ne {DSo}', 'ldr x0,[x27,#0x18]', 'ldr x1,[x25,#0x18]', 'bl {PAIR}',
       ('L', 'DSo'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'mov x0,x27', 'b @0x797228']
C2 += [('L', 'DE'), 'stp x29,x30,[sp,#-0x40]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x0,[sp,#0x30]',
       'mov x19,x20', 'ldr w20,[x0,#0x28]', 'and w20,w20,#0x7fff', 'cbz x19,{DEc}'] + mov64(8, fnv('SID_FW_決闘')) + [
       'str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560', 'ldr w8,[sp,#0x28]', 'and w8,w8,#0x7fff',
       'cmp w8,w20', 'b.ne {DEc}', 'mov x0,x19', 'bl {MINE}', 'cmp w0,#16', 'b.hs {DEc}', 'mov w0,#0', 'b {DEo}',
       ('L', 'DEc'), 'ldr x0,[sp,#0x30]', 'bl @0x778970',
       ('L', 'DEo'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40', 'ret']
# FIND / FINDA (2026-12-13) go in their own block CF, assembled first in C2's window (0x1600000-0x1A00000): in C they pushed the
# branches of other blocks out of range. CF has its own copy of HAS.
# ---- FIND(w0 handle) -> x0 = a living unit on the map that holds it, or 0
# ---- FINDA(w0 handle, x1 unit) -> the same, but only a unit that is not hostile to x1 and stands next to it (grid distance <= 1).
# 2026-12-13 (owner: "turn 2 ... the guarding stopped working, enemies are able to hit sofia"): Eden log run (slog, 潮畔废屋, by me):
# after Tobias (the shielder) fell, the 盾1 marker was held by 大刀, a far-off player Fortress that never used Shield Ally (no
# 0x6CC220 call for him in the log, so it was copied by some other path, NOT traced), and FIND (the first holder in the army lists)
# made him the guard of Sophia. SB's lookup now takes only a holder next to the defender. Whether this is also the cause of the
# owner's turn-2 failure is NOT verified (not reproduced yet).
CF = [('L', 'FIND'), 'mov x1,#0', ('L', 'FINDA'), 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
      'stp x23,x24,[sp,#0x30]', 'mov w20,w0', 'mov w23,#0xff', 'cbnz x1,{Fr0}', 'b {Fr}', ('L', 'Fr0')] + army(23, 1) + ['ldrsb w24,[x1,#0x248]', 'ldrsb w9,[x1,#0x249]', 'bfi w24,w9,#16,#16', 'str w24,[sp,#0x40]', ('L', 'Fr'),
      'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Fz}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Fz}', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16',
      'add x21,x8,x9', 'mov w22,#0',
      ('L', 'Fa'), 'ldr x19,[x21]',
      ('L', 'Fl'), 'cbz x19,{Fna}', 'ldr x8,[x19,#0x188]', 'cbz x8,{Fna}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{Fnx}',
      'ldrsh w8,[x19,#0x1ec]', 'cmp w8,#0', 'b.le {Fnx}', 'cmp w23,#0xff', 'b.ne {Fh0}', 'b {Fh}', ('L', 'Fh0')] + army(24, 19) + hostile(23, 24, 'Fa1') + ['b {Fnx}', ('L', 'Fa1'),
      # and only a holder next to x1 (grid +0x248 / +0x249): both have acted, so the pair stands where it was formed until the foe's
      # phase (Eden 2026-12-13: a far-off ally, 大刀, held the marker after the shielder fell and was taken as the guard)
      'ldr w24,[sp,#0x40]', 'sxth w10,w24', 'asr w11,w24,#16', 'ldrsb w9,[x19,#0x248]', 'subs w10,w10,w9', 'cneg w10,w10,mi',
      'ldrsb w9,[x19,#0x249]', 'subs w11,w11,w9', 'cneg w11,w11,mi', 'add w10,w10,w11', 'cmp w10,#1', 'b.ls {Fh}', 'b {Fnx}', ('L', 'Fh'),
      'mov x0,x19', 'mov w1,w20', 'bl {HASF}', 'cbz w0,{Fnx}', 'mov x0,x19', 'b {Fo}',
      ('L', 'Fnx'), 'ldr x19,[x19,#0x1b0]', 'b {Fl}',
      ('L', 'Fna'), 'add x21,x21,#0x18', 'add w22,w22,#1', 'cmp w22,#4', 'b.lo {Fa}',
      ('L', 'Fz'), 'mov x0,#0',
      ('L', 'Fo'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50', 'ret']
# ---- INV(x0 unit) -> w0 1 when the unit is hidden: holds SID_[e]FW_隠密[効果] (Backstab, pathcmd4.py) or SID_[e]FW_天翔[効果] (Soar)
#      (2026-12-13, owner: "no enemies will target them" / "cannot be targeted by enemies"). Called by TF for hostile pairs only.
def _hdF(name, dst): return mov64(8, fnv(name)) + ['str x8,[sp,#0x20]', 'str wzr,[sp,#0x28]', 'add x0,sp,#0x28', 'add x1,sp,#0x20', 'bl @0x849560',
                                                   'ldr w%d,[sp,#0x28]' % dst, 'and w%d,w%d,#0x7fff' % (dst, dst)]
CF += [('L', 'INV'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'mov x19,x0', 'mov w20,#0', 'cbz x19,{IVo}'] + \
      _hdF('SID_[e]FW_隠密[効果]', 1) + ['cbz w1,{IV2}', 'mov x0,x19', 'bl {HASF}', 'mov w20,w0', 'cbnz w20,{IVo}', ('L', 'IV2')] + \
      _hdF('SID_[e]FW_天翔[効果]', 1) + ['cbz w1,{IVo}', 'mov x0,x19', 'bl {HASF}', 'mov w20,w0',
      ('L', 'IVo'), 'mov w0,w20', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', 'ret']
# ---- Rev Up / Backstab (2026-12-13, pathcmd4.py; owner: "Backstab, rev up and dual wield ... can not be used again until the unit has
#      attacked with the buff effect"; Rev Up: "for the next attack, atk up by distance travelled : eg if moved 10 spaces then atk +10").
#  Save each holder's phase origin in its PID_R variable. Record actual route
#  steps at ProcUnitMove and validate both ends before using the distance.
#  RVS applies the resulting stacks only to real hostile attacks.
#  ATK at 0x79A808 (in 0x79A6C0, the attacker's event 0x40 call of a hostile combat; side 0 unit = battle +0x28): the original call,
#       then the attacker loses SID_[e]FW_隠密[効果], SID_[e]FW_疾走[効果], SID_[e]FW_疾走[突撃] and (2026-12-13, pathcmd5.py)
#       SID_[e]FW_双持[効果] (all stacks).
RVT = 0x22b3f78; assert RVT >= 0x22b3f70 + 8 and RVT + 6 * 8 <= 0x22b3fa8 and RVT & ~0xfff == GP
def _hdS(name, dst): return mov64(8, fnv(name)) + ['str x8,[sp,#0x40]', 'str wzr,[sp,#0x48]', 'add x0,sp,#0x48', 'add x1,sp,#0x40', 'bl @0x849560',
                                                   'ldr w%d,[sp,#0x48]' % dst, 'and w%d,w%d,#0x7fff' % (dst, dst)]
_P = ['stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]']
_E = ['ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'ret']
# REMALL(x0 unit, w1 handle): remove while held (at most 40 times)
CF += [('L', 'REMALL'), 'cbz w1,{RAr}', 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]',
       'mov x19,x0', 'mov w20,w1', 'mov w21,#40',
       ('L', 'RAl'), 'mov x0,x19', 'mov w1,w20', 'bl {HASF}', 'cbz w0,{RAo}', 'str w20,[sp,#-0x10]!', 'mov x0,x19', 'mov x1,sp', 'bl @0x6ccb40',
       'add sp,sp,#0x10', 'subs w21,w21,#1', 'b.ne {RAl}',
       ('L', 'RAo'), 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30', ('L', 'RAr'), 'ret']
# RVP(x0 unit, w1 phase army)
CF += [('L', 'RVP')] + _P + ['mov x19,x0', 'mov w20,w1', 'cbz x19,{RPo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{RPo}'] + army(21, 19) + [
       'cmp w21,w20', 'b.ne {RPo}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{RPo}',
       'adrp x8,%#x' % GP, 'ldr x9,[x8,#%#x]' % (RVT & 4095), 'cmp x9,x19', 'b.ne {RPcheck}',
       'str xzr,[x8,#%#x]' % (RVT & 4095), ('L','RPcheck')] + _hdS('SID_[e]FW_疾走[効果]', 1) + [
       'cbz w1,{RPo}', 'mov x0,x19', 'bl {HASF}', 'cbz w0,{RPo}',
       'mov x0,x19', 'mov w1,#82', 'bl {STATE}', 'cbz x0,{RPo}',
       'ldrh w8,[x19,#0x248]', 'add w8,w8,#1', 'str w8,[x0,#0x20]',
       ('L', 'RPo')] + _E
# RVS(x0 attacker)
CF += [('L', 'RVS')] + _P + ['mov x19,x0', 'cbz x19,{RSo}', 'bl {BSV}', 'mov x0,x19'] + _hdS('SID_[e]FW_疾走[効果]', 1) + ['cbz w1,{RSo}', 'mov x0,x19', 'bl {HASF}', 'cbz w0,{RSo}',
       'mov x0,x19', 'bl {RVCOUNT}', 'mov w20,w0',
       ('L', 'RSn')] + _hdS('SID_[e]FW_疾走[突撃]', 21) + ['cbz w21,{RSo}', 'mov x0,x19', 'mov w1,w21', 'bl {REMALL}', 'cbz w20,{RSo}',
       ('L', 'RSa'), 'str w21,[sp,#0x50]', 'mov x0,x19', 'add x1,sp,#0x50', 'bl @0x6cc220', 'subs w20,w20,#1', 'b.ne {RSa}',
       ('L', 'RSo')] + _E
# ATK at 0x79A808 (x0 = attacker, x1 = &event 0x40)
# Capture after the HP loop at CM, before events 0x20 and 0x40 can
# change effects/equipment. Keep cleanup at ATK. Use the status list
# directly as for Duel, not the merged temporary skills.
CF += [('L','LootCapture')] + _P + [
      'mov x23,x19','adrp x9,0x22b3000','str xzr,[x9,#0xfd0]',
      'ldr x19,[x23,#0x28]','cbz x19,{AKs}',
      'ldr x22,[x23,#0x320]', 'cbz x22,{AKs}', 'cmp x22,x19', 'b.eq {AKs}',
      'ldrsh w8,[x22,#0x1ec]', 'cmp w8,#0', 'b.gt {AKs}'] + _hdS('SID_[e]FW_隠密[効果]',1) + [
      'mov x0,x19','bl {LootStatus}','cbz w0,{AKs}',
      'ldrh w8,[x22,#0x7a0]', 'cbz w8,{AKs}', 'adrp x9,0x2209000', 'ldr x9,[x9,#0x9f8]', 'cbz x9,{AKs}', 'ldr x9,[x9,#0x40]', 'cbz x9,{AKs}',
      'ldr x1,[x9,x8,lsl #3]', 'cbz x1,{AKs}', 'mov x24,x1', 'mov w21,w8',
      'bl {LootQueue}', 'cbnz w0,{AKs}', 'add x9,x19,#0x33c', 'mov w10,#0',
      ('L', 'AKf'), 'add x12,x9,w10,uxtw #3', 'ldrh w11,[x12]', 'cbz w11,{AKad}', 'add w10,w10,#1', 'cmp w10,#6', 'b.lo {AKf}',
      # the 6 weapon / item slots are full (0x715100 then stores nothing): to the convoy as 0x715640 hands a slot over,
      # 0x8A25C0([[[0x216AFB8]]+8], &record, 1) with x8 = an 8-byte result; record = Item index | 1 << 32 (0x6D3F40's form)
      'adrp x9,0x216a000', 'ldr x9,[x9,#0xfb8]', 'cbz x9,{AKs}', 'ldr x9,[x9]', 'cbz x9,{AKs}', 'ldr x0,[x9,#8]', 'cbz x0,{AKs}',
      'mov x10,#1', 'lsl x10,x10,#32', 'orr x10,x10,x21', 'str x10,[sp,#0x50]', 'add x1,sp,#0x50', 'mov w2,#1', 'add x8,sp,#0x58',
      'bl @0x8a25c0'] + (['mov w10,w0', 'ldr x11,[sp,#0x58]', 'mov w12,w21', 'mov w13,#0', 'mov w9,#0x43', 'bl {LOG}'] if LOGON else []) + ['b {AKs}',
      ('L', 'AKad'), 'mov x0,x19', 'mov x1,x24', 'mov w2,#0', 'mov w3,#0', 'bl @0x6d3f40',
      ('L','AKs')] + _E
CF += [('L','ATK')] + _P + ['mov x19,x0','bl @0x6d09c0','mov w20,w0','cbz x19,{AKo}',
      'mov x0,x19', 'bl {BFIN}'] + \
      sum([_hdS(n_, 1) + ['mov x0,x19', 'bl {REMALL}'] for n_ in ('SID_[e]FW_隠密[効果]', 'SID_[e]FW_疾走[効果]', 'SID_[e]FW_疾走[突撃]', 'SID_[e]FW_双持[効果]')], []) + [
      ('L', 'AKo'), 'mov w0,w20'] + _E
CF += [('L', 'HASF'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'add x1,sp,#0x10',
       'bl @0x8534f0', 'and w0,w0,#1', 'ldp x29,x30,[sp],#0x20', 'ret']
# ---- Backstab / Soar on the map (2026-12-13, owner: "invisibility should have proper disappearing and reappearing visual and sound
#      effects"; Soar: "flies up out of the camera ... lowers at the end of the enemy phase"). The game's warp fade (read in main.mem):
#      0x76E9D0(proc, unit, effect name, hide) fades the unit's map model (fader at unit +0x98) out (hide 1) or in (hide 0); with a
#      proc it runs as a child proc of it and plays the named effect (none when the name is 0); with proc 0 it sets the end state
#      at once (0x76EBD0). The warp code passes Bmap_Warp_Start / Bmap_Warp_Hit / Bmap_BrazeArts_ShadowBladeA_Start (0x76D198..1A4).
#  VAN at 0x7B7F14 (the epilogue of 0x7B7BF0, the command's 発動エフェクト player; x19 = its proc; unit = 0x6EC380(action
#      record [proc +0xA8] +8), skill index = record +0x28, as 0x7B7BF0 reads them; the replaced 'ldp x20, x19, [sp, #0x50]' is
#      redone at the end. Tried first in Eden and never ran for Backstab: 0x7BAF1C in the BMAP-motion player 0x7BAE60, and
#      0x7B7DE0 after 0x7B7BF0's 0x96D920 call, which commands with 表示 bit 0 skip): SID_FW_隠密 -> fade out with Bmap_BrazeArts_ShadowBladeA_Start; SID_FW_天翔 -> fade out, no extra effect
#      (the command's own wind effect plays).
#  BSV(x0 unit): holds SID_[e]FW_隠密[効果] -> arm combat reveal only. From RVS (real hostile battles, before the fight is shown) and ATK.
#  FXP(x0 unit, w1 phase army) from PH (each unit's phase start, before the game's status tick): on the map and holding
#      SID_[e]FW_天翔[効果]: its own army's phase -> fades back in (child of the phase proc kept at PHP; Eden 2026-12-13: by PSS
#      time the status has already ended, so PSS never saw it), else hidden; holding SID_[e]FW_隠密[効果] -> hidden (also hides the unit
#      again after a save is loaded).
#  PSS at 0x729210 (ProcMapSeqPhase, phase start, x0 = the proc, w9 = the phase's army slot, x19 = &[0x220A338]; the replaced
#      'cmp w9, #1' is run at the end; 0x72923C is army_match_code.py's hook and 0x729240 beckon_code.py's): units of the starting army that
#      hold SID_[e]FW_天翔[効果] fade back in (proc path, no extra effect).
SOE_N, BSE_N = 'SID_[e]FW_天翔[効果]', 'SID_[e]FW_隠密[効果]'
def _fade(proc, unit, name, hide):   # x-registers / 0
    r = ['mov x0,%s' % proc, 'mov x1,x%d' % unit]
    r += (['mov x2,#0'] if name is None else ['adrp x2,%#x' % (name & ~0xfff), 'add x2,x2,#%#x' % (name & 0xfff)])
    return r + ['mov w3,#%d' % hide, 'bl @0x76e9d0']
SHADOW_START = 0x1afc41a
assert mem[SHADOW_START:SHADOW_START + 34] == b'Bmap_BrazeArts_ShadowBladeA_Start\0'
_VAN_UNUSED = [('L', 'VAN')] + _P + ['mov x24,x19', 'ldr x8,[x24,#0xa8]', 'cbz x8,{VNo}'] + (['mov w9,#0x75', 'mov x10,x24', 'ldr w11,[x8,#0x28]', 'ldrb w12,[x8,#8]', 'mov x13,x8', 'bl {LOG}', 'ldr x8,[x24,#0xa8]'] if LOGON else []) + [ 'ldr w23,[x8,#0x28]', 'and w23,w23,#0x7fff', 'cbz w23,{VNo}',
      'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{VNo}', 'bl @0x6ec380', 'cbz x0,{VNo}', 'mov x20,x0'] + _hdS('SID_FW_隠密', 1) + \
      (['mov w9,#0x76', 'mov x10,x24', 'mov x11,x20', 'mov w12,w1', 'mov w13,w23', 'bl {LOG}'] if LOGON else []) + ['cmp w23,w1', 'b.ne {VN2}'] + \
      _fade('x24', 20, SHADOW_START, 1) + (['mov w9,#0x56', 'mov x10,x24', 'mov x11,x20', 'mov w12,#1', 'mov w13,w23', 'bl {LOG}'] if LOGON else []) + ['b {VNo}',
      ('L', 'VN2')] + _hdS('SID_FW_天翔', 1) + ['cmp w23,w1', 'b.ne {VNo}'] + _fade('x24', 20, None, 1) + \
      (['mov w9,#0x56', 'mov x10,x24', 'mov x11,x20', 'mov w12,#2', 'mov w13,w23', 'bl {LOG}'] if LOGON else []) + [
      ('L', 'VNo'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60',
      'ldp x20,x19,[sp,#0x50]', 'b @0x7b7f18']
# CFX at 0x7B43B8 (2026-12-13, Eden log run fx5log by me: 0x7B7BF0 never runs for these commands, the command's 命中エフェクト is
#  played by 0x7B4260 at 0x7B43B4 with x19 = proc, x22 = actor, x20 = target, x23 = the skill row; the replaced
#  'ldrh w8, [x23, #0x10]' is redone at the end): SID_FW_隠密 / 天翔 / 疾走 -> the row's 発動エフェクト (+0x2F8) on the actor
#  (0x96D920, as 0x7B7BF0 would); 隠密 then fades the actor out with Bmap_BrazeArts_ShadowBladeA_Start, 天翔 fades it out.
_CFX_UNUSED = [('L', 'CFX')] + _P + ['mov x24,x19', 'mov x21,x22', 'mov x22,x23', 'ldrh w23,[x22,#0x10]', 'and w23,w23,#0x7fff'] + \
      (['mov w9,#0x63', 'mov x10,x24', 'mov x11,x21', 'mov w12,w23', 'mov x13,x20', 'bl {LOG}'] if LOGON else []) + \
      _hdS('SID_FW_隠密', 1) + ['mov w20,#1', 'cmp w23,w1', 'b.eq {CXe}'] + _hdS('SID_FW_天翔', 1) + ['mov w20,#2', 'cmp w23,w1', 'b.eq {CXe}'] + \
      _hdS('SID_FW_疾走', 1) + ['mov w20,#3', 'cmp w23,w1', 'b.ne {CXo}',
      ('L', 'CXe'), 'ldr x8,[x22,#0x2f8]', 'cbz x8,{CXf}', 'mov x0,x24', 'add x1,x22,#0x2f8', 'mov x2,x21', 'bl @0x96d920',
      ('L', 'CXf'), 'cmp w20,#3', 'b.eq {CXo}', 'cmp w20,#1', 'b.ne {CX2}'] + _fade('x24', 21, SHADOW_START, 1) + ['b {CXl}', ('L', 'CX2')] + \
      _fade('x24', 21, None, 1) + [('L', 'CXl')] + \
      (['mov w9,#0x56', 'mov x10,x24', 'mov x11,x21', 'mov w12,w20', 'mov w13,w23', 'bl {LOG}'] if LOGON else []) + [
      ('L', 'CXo'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60',
      'ldrh w8,[x23,#0x10]', 'b @0x7b43bc']
# GV(x0 unit, x1 &handle) from GR (every status grant, 0x6CC220; Eden log run fx5log by me: Backstab's status is granted there
#  once, right after the command is confirmed, and no 0x96D920 effect call of the command path ran in run fx7log): granting
#  SID_[e]FW_隠密[効果] -> the unit fades out with Bmap_BrazeArts_ShadowBladeA_Start, SID_[e]FW_天翔[効果] -> fades out. The fade
#  runs as a child of the phase proc that PSS keeps at PHP (0x22B3EF8, after G2's words); with none kept, it is hidden at once.
PHP = 0x22b3ef8; assert G2 + 0x28 <= PHP and PHP + 8 <= 0x22b3f00 and PHP & ~0xfff == GP
# PHK (0x22B3F00): [[0x216AED0]] (the phase object PSS reads the army from) and the proc's first word, both kept by PSS with
#  PHP. PHG -> x0 = the kept proc only while both still match (a proc kept on an earlier map is not used), else 0.
#  0x22B3F00..0x22B3F3F: no other script uses it (checked 2026-12-13: the constants of every code script; shield ARCG is 0x22B3F40).
PHK = 0x22b3f00; assert PHK + 0x10 <= 0x22b3f40 and PHK & ~0xfff == GP
PHG = [('L', 'PHG'), 'adrp x9,%#x' % GP, 'ldr x0,[x9,#%#x]' % (PHP & 0xfff), 'cbz x0,{PGr}', 'adrp x8,0x216a000', 'ldr x8,[x8,#0xed0]', 'ldr x8,[x8]',
       'ldr x10,[x9,#%#x]' % (PHK & 0xfff), 'cmp x8,x10', 'b.ne {PGz}', 'ldr x8,[x0]', 'ldr x10,[x9,#%#x]' % ((PHK + 8) & 0xfff), 'cmp x8,x10', 'b.eq {PGr}',
       ('L', 'PGz'), 'mov x0,#0', ('L', 'PGr'), 'ret']
# SQP (2026-12-13, owner: Soar should start flying up during the effect): 0x7634A0 is a step function of the map command
#  sequence (its proc in x0; the status grant 0x748B60 -> 0x6CC220 -> GR -> GV runs inside it). SQ1 at 0x7634B4 keeps that proc
#  in SQP while the step runs, SQ2 at 0x76351C clears it. GV makes Soar's fly-up a child of that proc (as 0x7B4260 parents its
#  ProcUnitTranslate to the sequence proc), so it ticks while the whirlwind plays; with no SQP it uses the phase proc (PHG).
SQP = 0x22b3fa8; assert SQP >= RVT + 6 * 8 and SQP + 8 <= 0x22b3fb0 and SQP & ~0xfff == GP   # page tail after RVT, below DUB
# _LEFT (2026-12-13, Eden log: a full tome was never picked): inventory entry +2 is the uses SPENT, not left (SetEnduranceItem
#  0x119BB00: +2 = clamp(max - n), max = item row +0x57 (耐久) x entry +4 low nibble; 0 = no durability). Branch to skip when
#  the entry has no use left. Uses w16 / w17.
def _LEFT(slot, row, skip):
    return ['ldrb w16,[%s,#0x57]' % row, 'ldr w17,[%s,#4]' % slot, 'and w17,w17,#0xf', 'mul w16,w16,w17', 'cmp w16,#0',
            'csinv w16,w16,wzr,ne', 'ldrb w17,[%s,#2]' % slot, 'cmp w17,w16', 'b.hs {%s}' % skip]
NEWF = PHG + [('L', 'GV')] + _P + ['mov x19,x0', 'cbz x19,{GVo}', 'ldr w20,[x1]', 'and w20,w20,#0x7fff', 'cbz w20,{GVo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{GVo}'] + \
      _hdS(BSE_N, 1) + ['mov w21,#1', 'cmp w20,w1', 'b.eq {GV1}'] + _hdS(SOE_N, 1) + ['mov w21,#0', 'cmp w20,w1', 'b.ne {GVo}',
      ('L', 'GV1'), 'bl {PHG}', 'cbnz w21,{GV2}', 'adrp x9,%#x' % GP, 'ldr x8,[x9,#%#x]' % (SQP & 0xfff), 'cbz x8,{GVq}', 'mov x0,x8', ('L', 'GVq'), 'mov x1,x19', 'mov w2,#1', 'bl {SMV}'] + (['mov x22,x0', 'mov w9,#0x73', 'mov x10,x22', 'mov x11,x19', 'ldrsb w12,[x19,#0x248]', 'ldrsb w13,[x19,#0x249]', 'bl {LOG}', 'mov x0,x22'] if LOGON else []) + ['cbnz x0,{GVo}',
      'mov x0,#0', 'mov x1,x19', 'mov x2,#0', 'mov w3,#1', 'bl @0x76e9d0', 'b {GVo}', ('L', 'GV2'), 'mov x1,x19',
      'adrp x2,%#x' % (SHADOW_START & ~0xfff), 'add x2,x2,#%#x' % (SHADOW_START & 0xfff), 'mov w3,#1', 'mov x22,x0', 'bl @0x76e9d0'] + \
      (['mov w9,#0x68', 'mov x10,x22', 'mov x11,x19', 'mov w12,w21', 'mov w13,w20', 'bl {LOG}'] if LOGON else []) + ['b {GVo}',
      ('L', 'GVo')] + _E
NEWF += [('L', 'SQ1'), 'adrp x9,%#x' % GP, 'str x0,[x9,#%#x]' % (SQP & 0xfff), 'adrp x19,0x220d000', 'b @0x7634b8',
         ('L', 'SQ2'), 'adrp x9,%#x' % GP, 'str xzr,[x9,#%#x]' % (SQP & 0xfff), 'ldp x20,x19,[sp,#0x20]', 'b @0x763520']
# REV identifies the pending combat reveal. Map visibility still follows the status.
REV = 0x22b3fc8; assert REV >= 0x22b3fb0 + 0x18 and REV + 8 <= 0x22b4000 and REV & ~0xfff == GP
# SMK 0 awaits the first attack, 1..16 reveals the attacker, 17 is
# finished. Never reset to zero at result apply while REV is live.
SMK = 0x22b3d30; assert 0x22b3d08 < SMK and SMK + 8 <= 0x22b3d40 and SMK & ~0xfff == GP
NEWF += [('L', 'BSV')] + _P + ['mov x19,x0', 'cbz x19,{BVo}'] + _hdS(BSE_N, 1) + ['cbz w1,{BVo}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{BVo}',
      'adrp x9,%#x' % GP, 'str x19,[x9,#%#x]' % (REV & 0xfff), 'strb wzr,[x9,#%#x]' % (SMK & 0xfff)] + \
      (['mov w9,#0x62', 'mov x10,#0', 'mov x11,x19', 'mov w12,#0', 'mov w13,#0', 'bl {LOG}'] if LOGON else []) + \
      [('L', 'BVo')] + _E
# GHOST (2026-12-13, owner: "backstab - if you make unit completely [in]visible it should have some marker so the player still can
#  select the unit"): after FXP's phase-start hide of a Backstab holder of the player's army (army 0), its model's alpha is set to
#  0.35 through the same call the hide uses (0x76E9D0's immediate path: [unit+0x98] vtable +0x18 (obj, s0 = s1 = alpha)), so the
#  player sees a faint ghost on its tile. 2026-12-13 pm (owner's pick "Solid model, normal look": the game draws every alpha
#  below 1 with a dot pattern, seen at 0.35 and 0.6 in Eden): the alpha is now 1.0, so the player's own hidden unit looks normal. Other armies stay fully hidden. The enemy AI does not use the model (TF / INV decide).
def _ghost(sk): return army(22, 19) + ['cbnz w22,{%s}' % sk, 'add x0,x19,#0x98', 'ldr x8,[x0]', 'cbz x8,{%s}' % sk, 'ldr x8,[x8,#0x18]', 'movz w9,#0x3f80,lsl #16',
                        'fmov s0,w9', 'fmov s1,w9', 'blr x8', ('L', sk)]
# 2026-12-13 eve (owner, after the alpha 1.0 build: "backstab still shows unit as invisible"): setting the alpha after the hide
#  does not bring the model back at 1.0 (0.35 / 0.6 showed a dithered ghost; 1.0 apparently leaves the hidden state, not traced).
#  The player's own Backstab unit (army 0) is now simply not hidden on the map (no fade-out); other armies are hidden as before.
#  Targeting is unchanged (TF / INV).
# 2026-12-13 night (owner, 15:42 video: "backstab lost the vfx ... can you restore the vfx and invisibility, but show the portrait and hp
#  bar still"): the fade-out at the grant (GV, with the Backstab vanish effect) is back for every army. At phase start (FXP) and on the
#  re-hide (BGH) the unit is hidden at once (0x76E9D0 immediate path: alpha 0, [unit+0x14] |= 8, [+0xB0] = 0x100); then, for the
#  player's army (0) only, the hidden bit 3 of [unit+0x14] is cleared again (the map-unit code tests it: 0x820E78 / 0x82125C /
#  0x8213FC; what the cursor info window tests is NOT traced) and the model alpha is set to 0.02 through [unit+0x98] vtable +0x18
#  (as GHOST did; 0.35 / 0.6 drew a dithered ghost, so 0.02 should draw next to nothing). Not tested when written.
# 2026-12-14 (owner: "show the portrait and hp bar still"): UnitActor::UpdateAlpha (0x821240, runs while bit 3 of [unit+0x14] is set)
#  applies the fader's value to the body model [unit+0x108] (0x10A3380(model, s0 alpha, w1 force)), the legion models [+0x110..] and the
#  effects [+0x140], then clears bit 3. The map HP model (0xF9D000), the circle (0xF3B6A0) and other map markers read the fader value
#  itself ([unit+0x98] vtable +0x10), so at 0.02 they were not drawn. For the player's army (0) the body model now gets alpha 0 directly
#  (0x10A3380, force 1), bit 3 is cleared (UpdateAlpha does not apply the fader again) and the fader is set to 1.0, so the markers that
#  read it are drawn while the body stays hidden. The unit's ground shadow (0x80DAE0, which also reads the fader) is skipped by SHD.
#  Eden 2026-12-14 (test Job.bin, Sophia): body hidden, vanish effect plays, HP ring shows right after the command (HPR) and at the next
#  player phase the HP ring and the blue ground circle show, no shadow. The portrait pentagon above the unit does NOT show: it is not
#  restored by setting the attached effects [+0x140] or legion models [+0x110] back to 1.0 (both tried in Eden, removed); what draws it
#  is NOT traced (possibly part of the body model itself, not verified).
def _phide(sk): return _fade('xzr', 19, None, 1) + army(22, 19) + ['cbnz w22,{%s}' % sk, 'ldr x0,[x19,#0x108]', 'cbz x0,{%s_m}' % sk,
    'movi d0,#0', 'mov w1,#1', 'bl @0x10a3380', ('L', '%s_m' % sk), 'ldrh w8,[x19,#0x14]', 'and w8,w8,#0xfffffff7',
    'strh w8,[x19,#0x14]', 'add x0,x19,#0x98', 'ldr x8,[x0]', 'cbz x8,{%s}' % sk, 'ldr x8,[x8,#0x18]', 'fmov s0,#1.0', 'fmov s1,#1.0', 'blr x8', ('L', sk)]
NEWF += [('L', 'FXP')] + _P + ['mov x19,x0', 'mov w20,w1', 'cbz x19,{FXo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{FXo}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{FXo}'] + \
      _hdS(SOE_N, 1) + ['cbz w1,{FX2}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{FX2}'] + army(21, 19) + ['cmp w21,w20', 'cset w22,ne'] + \
      ['cbnz w22,{FX3}', 'mov x0,x19', 'bl {SQA}', 'cbnz w0,{FX4}', 'bl {PHG}', 'mov x23,x0', 'mov x0,#0', 'mov x1,x19', 'mov x2,#0', 'mov w3,#0', 'bl @0x76e9d0',
       'mov x0,x23', 'mov x1,x19', 'mov w2,#0', 'bl {SMV}', 'b {FX4}',
       ('L', 'FX3'), 'mov x0,#0', 'mov x1,x19', 'mov x2,#0', 'mov w3,#1', 'bl @0x76e9d0', ('L', 'FX4')] + \
      (['mov w9,#0x58', 'mov x10,x19', 'mov w11,w20', 'mov w12,w22', 'mov w13,#2', 'bl {LOG}'] if LOGON else []) + ['b {FXo}', ('L', 'FX2')] + \
      _hdS(BSE_N, 1) + ['cbz w1,{FXo}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{FXo}', 'adrp x9,%#x' % GP, 'str xzr,[x9,#%#x]' % (REV & 0xfff)] + _phide('GHn') + \
      (['mov w9,#0x58', 'mov x10,x19', 'mov w11,w20', 'mov w12,#1', 'mov w13,#1', 'bl {LOG}'] if LOGON else []) + [('L', 'FXo')] + _E
# Only 0x6C9898 supplies the map unit and duration verified below. The shared
# fade also receives embedded objects (0x136506C passes object + 0x70).
# For a hidden holder keep the body hidden instead of scheduling a fade-in.
# Even after Attack is confirmed a Backstab holder stays hidden on the map.
SHWB = [('L', 'SHW')] + _P + ['mov x19,x0', 'cbz x19,{BGo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{BGshow}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{BGshow}'] + \
        _hdS(BSE_N, 1) + ['cbz w1,{BGshow}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{BGshow}'] + _phide('BGn') + \
        (['mov w9,#0x68', 'mov x10,#1', 'mov x11,x19', 'mov w12,#0', 'mov w13,#0', 'bl {LOG}'] if LOGON else []) + [
         'b {BGo}', ('L', 'BGshow'), 'mov x0,x19', 'fmov s0,s8', 'bl @0x820500', ('L', 'BGo')] + _E
# 2026-12-13 Soar flight (owner: rise on its own tile until out of view, come down at the end of the enemy phase).
#  SMV(x0 = parent proc or 0, x1 = unit, w2 = 1 up / 0 down) -> x0 = the ProcUnitTranslate made, or 0. It makes a vanilla
#  ProcUnitTranslate (creator 0x770170(proc, unit, fromX, fromY, toX, toY); from must differ from to, so from = the next column)
#  and then sets its start and end to the unit's own tile: start [+0xB0] = end [+0xC0] = the ground point, then y [+0xB4] (down)
#  or [+0xC4] (up) += SOAR_H, time [+0xAC] = SOAR_T frames. Up also sets [+0xCC] = 1 (end.w, never used by the tick; vanilla
#  always 0): the destructor hook DTH then skips the snap back to the tile and hides the unit instead. Down sets [+0xCC] = 2
#  and the start time [+0xA8] = SOAR_WD: DTH then snaps to the unit's tile at that moment (the vanilla snap would also write
#  the saved tile back into the unit, wrong if the unit moved meanwhile). Down with no proc:
#  the creator with proc 0 puts the unit straight back on its tile (its own teleport path).
SOAR_H = 0x41f00000   # 30.0 (a tile is 5.0; seen in Eden: about 10 units take a mid-screen unit off the top at the default zoom)
SOAR_TU = 0x42f00000  # 120.0 time units up (owner 12-13: faster; the tick adds 1 per frame here: 400 took 6.7 s in Eden, 300 left the screen in ~1.5 s)
SOAR_TD = 0x43340000  # 180.0 time units down
SOAR_WD = 0xc2700000  # -60.0: start time of the descent (a 1 s wait for the phase banner; the tick's curve u + u^2 - u^3 stays <= 0,
                      #  so above the start point, for u >= -0.6, and 60 / 180 = 0.33)
NEWF += [('L', 'SMV'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str x21,[sp,#0x20]',
         'mov x21,x0', 'mov x19,x1', 'mov w20,w2', 'cbz x19,{SMz}', 'ldrsb w4,[x19,#0x248]', 'ldrsb w5,[x19,#0x249]',
         'cmp w4,#0', 'b.lt {SMz}', 'cmp w5,#0', 'b.lt {SMz}', 'mov w3,w5', 'sub w2,w4,#1', 'cmp w4,#0', 'b.gt {SM1}', 'add w2,w4,#1',
         ('L', 'SM1'), 'mov x1,x19', 'mov x0,x21', 'cbnz x21,{SMc}', 'cbnz w20,{SMz}', 'bl @0x770170', 'b {SMz}',
         ('L', 'SMc'), 'bl @0x770170', 'cbz x0,{SMz}', 'ldp x8,x9,[x0,#0xc0]', 'stp x8,x9,[x0,#0xb0]',
         'movz w8,#%#x,lsl #16' % (SOAR_TD >> 16), 'movz w9,#%#x,lsl #16' % (SOAR_TU >> 16), 'cmp w20,#0', 'csel w8,w9,w8,ne', 'str w8,[x0,#0xac]', 'movz w8,#%#x,lsl #16' % (SOAR_H >> 16), 'fmov s1,w8',
         'cbz w20,{SMd}', 'ldr s0,[x0,#0xc4]', 'fadd s0,s0,s1', 'str s0,[x0,#0xc4]', 'mov w8,#1', 'str w8,[x0,#0xcc]', 'b {SMr}',
         ('L', 'SMd'), 'ldr s0,[x0,#0xb4]', 'fadd s0,s0,s1', 'str s0,[x0,#0xb4]', 'movz w8,#%#x,lsl #16' % (SOAR_WD >> 16), 'str w8,[x0,#0xa8]', 'mov w8,#2', 'str w8,[x0,#0xcc]', 'b {SMr}',
         ('L', 'SMz'), 'mov x0,#0', ('L', 'SMr'), 'ldp x19,x20,[sp,#0x10]', 'ldr x21,[sp,#0x20]', 'ldp x29,x30,[sp],#0x30', 'ret']
# DTH at 0x775E1C (ProcUnitTranslate destructor, replaces 'cbz x20, #0x775f28'; x19 = the proc, x20 = its unit).
NEWF += [('L', 'DTH'), 'cbnz x20,{DT1}', 'b @0x775f28', ('L', 'DT1')] + (['mov w9,#0x74', 'mov x10,x19', 'ldr w11,[x19,#0xa8]', 'ldr w12,[x19,#0xac]', 'ldr w13,[x19,#0xcc]', 'bl {LOG}'] if LOGON else []) + ['ldr w8,[x19,#0xcc]', 'cbz w8,{DT3}', 'cmp w8,#2', 'b.ne {DT2}', 'ldrsb w9,[x20,#0x248]', 'ldrsb w10,[x20,#0x249]', 'stp w9,w10,[x19,#0xa0]', ('L', 'DT3'), 'b @0x775e20', ('L', 'DT2'), 'mov x0,#0', 'mov x1,x20', 'mov x2,#0',
         'mov w3,#1', 'bl @0x76e9d0', 'b @0x775f00']
# SQA / SQD (2026-12-13): the Soar unit's descent waits for the start of its own phase, where the camera is back on the
#  player's side (FXP runs for every army back to back at the end of the enemy phase, about 5 s before PSS of the player's
#  phase; seen in Eden). SQA(x0 = unit) -> w0 1 when queued (or already queued) in TBL (5 unit words at 0x22B3F10 plus at
#  +0x28 the phase object [[0x216AED0]] they were queued under); the unit stays hidden in the air until then. SQD(x0 = the
#  phase proc), called by PSS: for each queued unit, shows it and lets it come down (SMV down), then empties the table. A table
#  left from another map (other phase object) is emptied without touching its units. 0x22B3F10..0x22B3F3F: unused by the other
#  scripts (see PHK).
TBL = 0x22b3f10; assert PHK + 0x10 <= TBL and TBL + 0x30 <= 0x22b3f40 and TBL & ~0xfff == GP
NEWF += [('L', 'SQA'), 'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % (TBL & 0xfff), 'adrp x8,0x216a000', 'ldr x8,[x8,#0xed0]', 'ldr x8,[x8]',
         'ldr x10,[x9,#0x28]', 'cmp x8,x10', 'b.eq {SAk}', 'stp xzr,xzr,[x9]', 'stp xzr,xzr,[x9,#0x10]', 'str xzr,[x9,#0x20]', 'str x8,[x9,#0x28]',
         ('L', 'SAk'), 'mov x11,#0', 'mov x12,#0',
         ('L', 'SAl'), 'add x13,x9,x12,lsl #3', 'ldr x10,[x13]', 'cmp x10,x0', 'b.eq {SAy}', 'cbnz x10,{SAn}', 'cbnz x11,{SAn}', 'mov x11,x13',
         ('L', 'SAn'), 'add x12,x12,#1', 'cmp x12,#5', 'b.lo {SAl}', 'cbz x11,{SAz}', 'str x0,[x11]',
         ('L', 'SAy'), 'mov w0,#1', 'ret', ('L', 'SAz'), 'mov w0,#0', 'ret']
NEWF += [('L', 'SQD')] + _P + ['mov x21,x0', 'adrp x22,%#x' % GP, 'add x22,x22,#%#x' % (TBL & 0xfff), 'adrp x8,0x216a000', 'ldr x8,[x8,#0xed0]',
         'ldr x8,[x8]', 'ldr x9,[x22,#0x28]', 'cmp x8,x9', 'cset w23,eq', 'mov x20,#0',
         ('L', 'SQl'), 'add x10,x22,x20,lsl #3', 'ldr x19,[x10]', 'str xzr,[x10]', 'cbz x19,{SQn}', 'cbz w23,{SQn}',
         'mov x0,#0', 'mov x1,x19', 'mov x2,#0', 'mov w3,#0', 'bl @0x76e9d0', 'mov x0,x21', 'mov x1,x19', 'mov w2,#0', 'bl {SMV}'] + \
        (['mov w9,#0x71', 'mov x10,x19', 'mov x11,x0', 'mov w12,w20', 'mov w13,#0', 'bl {LOG}'] if LOGON else []) + [
         ('L', 'SQn'), 'add x20,x20,#1', 'cmp x20,#5', 'b.lo {SQl}'] + _E
# DWD / DWI (2026-12-13, Dual Wield: "attack with the weapon first, then follow up with magic"). Traced in the combat
#  simulation 0x7962C0: each strike's damage is 0x7A6970(attacker battle unit) at 0x79770C, read from the attacker's top stat
#  snapshot (deque [BU+0x88], index [BU+0xA0] + [BU+0xA8] - 1, 0xF4 bytes). The snapshot is filled once per combat by
#  0x79EE00(BU) (Atk +0x50 = 0x6E0410(unit, IsMagic(BU), might...): Str or Mag, the weapon's might from the item [BU+0x2C])
#  and 0x79F290(BU) (damage +0: Atk against the foe's Def or Res, Res when 0x7A4280(BU): weapon row [BU+0x38] kind +0x68 == 5
#  and +0xFA == 8, the same test as IsMagic 0x7A3FA0). Both only write the snapshot. The strike's battle-log entry (0x7AB860
#  at 0x797964; +2 side, +4 type 3 / 4 = strike, +8 item index) takes its item from [BU+0x38] at 0x797970.
#  Magic = IsMagic 0x7A3FA0 / Res = 0x7A4280: besides the skill cases, the item at [BU+0x2C] (else the equipped slot) has item
#  row +0x48 (weapon type) 5 or 6 (traced; IID_ファイアー's row has +0x68 1, +0xFA 0x10, so the +0x68 == 5 / +0xFA == 8 test is
#  another case).
#  DWD at 0x79770C: only side 0 (the unit that started the combat, so its own attack; a counter in the foe's phase keeps the
#  plain weapon strikes and does not use the status up), the attacker's map unit has SID_[e]FW_双持[効果] and its side already has an odd number of strikes in this
#  combat (its 2nd, 4th strike), DPI supplies the saved secondary entry.
#  Substitute BU+0x2C/+0x38, recompute Atk with 0x79EE00 and adjust for
#  the change in Res versus Def from 0x7A4280. Restore the original BU
#  and snapshot after 0x7A6970. DWI names the secondary in the strike log.
DWE_N = 'SID_[e]FW_双持[効果]'
# DWF (2026-12-14): 1 = the side-0 unit of the last combat simulation holds the Dual Wield status (DWD writes it on each side-0
#  strike, so the real fight, simulated right before its battle scene, leaves it for DWC). 0x22B3D10: free (grep of p1rec/*.py;
#  shield_scene_code.py HGC is 0x22B3D20, SMK 0x22B3D30).
DWF = 0x22b3d10; assert 0x22b3d08 <= DWF and DWF < 0x22b3d20 and DWF & ~0xfff == GP
DWT = 0x22b3f48; assert 0x22b3f44 <= DWT and DWT + 0x10 <= 0x22b3f60 and DWT & ~0xfff == GP   # free: after ARCG
# PID_D packs both picks (layout at DWT). DPI returns slot 30 on a stale
# choice. Never substitute the next spell or reorder the inventory.
DWX = 0x22b3ff0; assert DWX + 16 <= 0x22b4000 and DWX & ~0xfff == GP
_STATE = [('L','STATE'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp',
          'str w1,[sp,#0x20]', 'cbz x0,{STnil}', 'ldr x0,[x0,#0x188]', 'cbz x0,{STnil}',
          'ldr x0,[x0,#8]', 'cbz x0,{STnil}', 'bl @0x7ac700',
          'movz x8,#0x1b3', 'movk x8,#0x100,lsl #32', 'mul x0,x0,x8', 'mov x9,#95',
          'eor x0,x0,x9', 'mul x0,x0,x8', 'ldr w9,[sp,#0x20]', 'eor x0,x0,x9',
          'stp x0,xzr,[sp,#0x10]', 'adrp x8,0x220a000', 'ldr x8,[x8,#0xb10]',
          'cbz x8,{STnil}', 'ldr x0,[x8,#0x30]', 'cbz x0,{STnil}',
          'add x1,sp,#0x10', 'bl @0x65cd00', 'ldr w1,[sp,#0x10]', 'b {STret}',
          ('L','STnil'), 'mov x0,xzr', ('L','STret'), 'ldp x29,x30,[sp],#0x30', 'ret']
def attack_item(row, tmp, skip):
    # Item kind 0..7 and purpose 1, from Item.bin.
    return [f'ldrh {tmp},[{row},#0x48]', f'sub {tmp},{tmp},#0x100',
            f'cmp {tmp},#7', 'b.hi {' + skip + '}']
# A snapshot can retain the native consecutive-hit status without PID_D.
# Mirror four recent confirmations by PID_D hash in the page tail between
# repair and G. Never keep a unit pointer. Prefer complete native history.
assert G == 0x22b3e40
_PAIR = [('L','PairRead'),'stp x29,x30,[sp,#-16]!','mov w1,#68','bl {STATE}',
         'ldp x29,x30,[sp],#16','cbz x0,{PairMiss}','ldr w8,[x0,#0x20]',
         'lsr w10,w8,#17','cbz w10,{PairFind}','lsl w10,w8,#20','cbnz w10,{PairOk}',
         ('L','PairFind'),'adrp x10,0x22b3000','add x10,x10,#0xe20','mov w11,#4',
         ('L','PairLoop'),'ldp w12,w8,[x10],#8','cmp w12,w1','b.eq {PairOk}',
         'subs w11,w11,#1','b.ne {PairLoop}',('L','PairMiss'),'mov w8,wzr',
         ('L','PairOk'),'mov w0,w8','ret',
         ('L','PairSave'),'str w19,[x0,#0x20]','lsr w8,w19,#17','cbz w8,{PairEnd}',
         'adrp x10,0x22b3000','add x10,x10,#0xe20','mov w11,#4','mov w8,w19',
         ('L','PairPush'),'ldp w12,w13,[x10]','stp w1,w8,[x10],#8','cmp w12,w1','b.eq {PairEnd}',
         'mov w1,w12','mov w8,w13','subs w11,w11,#1','b.ne {PairPush}',('L','PairEnd'),'ret']
_DPI = [('L','DPI'), 'stp x9,x30,[sp,#-0x10]!', 'mov x0,x21', 'mov w1,#68',
        'bl {PairRead}', 'ldp x9,x30,[sp],#0x10', 'mov w10,#30', 'cbz x0,{QPr}',
        'mov w15,w0', 'lsr w11,w15,#17','cbz w11,{QPr}',
        'ubfx w15,w15,#0,#12', 'cbz w15,{QPr}', 'add x13,x21,#0x33c', 'mov w12,#0',
        ('L','QPs'), 'ldrh w11,[x13]', 'cmp w11,w15', 'b.ne {QPn}', 'ldr x14,[x9,x11,lsl #3]', 'cbz x14,{QPn}',
        *attack_item('x14','w17','QPn'), *_LEFT('x13','x14','QPn'), 'mov w10,w12','ret',
        ('L','QPn'),'add x13,x13,#8','add w12,w12,#1','cmp w12,#30','b.lo {QPs}',('L','QPr'),'ret']
def second_item(miss):
    return ['adrp x9,0x2209000','ldr x9,[x9,#0x9f8]','cbz x9,{%s}' % miss,
            'ldr x9,[x9,#0x40]','cbz x9,{%s}' % miss,'bl {DPI}','cmp w10,#30','b.hs {%s}' % miss]
# Strike and preview both use the selected item, including a physical follow-up.
_SECOND_HIT = second_item('DDv') + ['mov x20,x14',
         ('L', 'DDf')] + (['mov w9,#0x78', 'mov x10,x20', 'ldr x11,[x19,#0xa8]', 'ldr x12,[x19,#0xa0]', 'ldr x13,[x19,#0x88]', 'bl {LOG}'] if LOGON else []) + ['ldr x8,[x19,#0xa8]', 'cbz x8,{DDv}', 'ldr x9,[x19,#0xa0]', 'add x8,x8,x9', 'ldr x9,[x19,#0x88]', 'cbz x9,{DDv}', 'sub x8,x8,#1',
         'lsr x10,x8,#4', 'and x8,x8,#0xf', 'ldr x9,[x9,x10,lsl #3]', 'cbz x9,{DDv}', 'mov w10,#0xf4', 'umaddl x22,w8,w10,x9',
         'mov x10,#0', 'add x12,sp,#0x60', ('L', 'DDc1'), 'ldr w11,[x22,x10]', 'str w11,[x12,x10]', 'add x10,x10,#4', 'cmp x10,#0xf4', 'b.lo {DDc1}',
         'ldrb w9,[x19,#0x10]', 'cmp w9,#1', 'b.hi {DDv}', 'ldr x8,[x19,#8]', 'cbz x8,{DDv}', 'eor w9,w9,#1', 'mov w10,#0x2f8', 'umaddl x8,w9,w10,x8',
         'add x8,x8,#0x10', 'ldr x9,[x8,#0xa8]', 'cbz x9,{DDv}', 'ldr x10,[x8,#0xa0]', 'add x9,x9,x10', 'ldr x10,[x8,#0x88]', 'cbz x10,{DDv}',
         'sub x9,x9,#1', 'lsr x11,x9,#4', 'and x9,x9,#0xf', 'ldr x10,[x10,x11,lsl #3]', 'cbz x10,{DDv}', 'mov w11,#0xf4', 'umaddl x9,w9,w11,x10',
         'ldrh w10,[x9,#0xc0]', 'ldrh w11,[x9,#0xb0]', 'sub w10,w10,w11', 'str w10,[sp,#0x58]',
         # 79F5E8 uses 7A4280 to choose Res vs Def. Apply only the difference.
         'mov x0,x19','bl @0x7a4280','and w8,w0,#1','str w8,[sp,#0x5c]',
         'ldur x23,[x19,#0x2c]', 'ldr x24,[x19,#0x38]', 'ldrh w8,[x20,#0x10]', 'ubfx w8,w8,#0,#12', 'strh w8,[x19,#0x2c]', 'str x20,[x19,#0x38]',
         'ldrh w8,[x22,#0x50]', 'ldrh w9,[x22]', 'orr w8,w9,w8,lsl #16', 'str w8,[sp,#0x50]',
         'mov x0,x19', 'bl @0x79ee00','mov x0,x19','bl @0x7a4280','and w8,w0,#1',
         'ldr w9,[sp,#0x5c]','sub w8,w8,w9','ldr w9,[sp,#0x58]','mul w9,w8,w9','str w9,[sp,#0x58]', 'ldrh w8,[x22,#0x50]', 'ldrh w9,[sp,#0xb0]', 'sub w8,w8,w9', 'ldrsh w9,[sp,#0x60]', 'add w8,w9,w8',
         'ldr w9,[sp,#0x58]', 'sub w8,w8,w9', 'cmp w8,#0', 'csel w8,wzr,w8,lt', 'strh w8,[x22]', 'mov x0,x19', 'bl @0x7a6970', 'mov w21,w0',
         'ldrh w8,[x22,#0x50]', 'ldrh w9,[x22]', 'orr w8,w9,w8,lsl #16', 'str w8,[sp,#0x54]',
         'stur x23,[x19,#0x2c]', 'str x24,[x19,#0x38]',
         'mov x10,#0', 'add x12,sp,#0x60', ('L', 'DDc2'), 'ldr w11,[x12,x10]', 'str w11,[x22,x10]', 'add x10,x10,#4', 'cmp x10,#0xf4', 'b.lo {DDc2}']
NEWD = [('L', 'DWD'), 'stp x29,x30,[sp,#-0x160]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
         'mov x19,x0', 'adrp x9,%#x' % GP, 'str xzr,[x9,#%#x]' % (DWT & 0xfff), 'cbz x19,{DDv}', 'ldr x21,[x19,#0x18]', 'cbz x21,{DDv}',
         'ldr x8,[x21,#0x188]', 'cbz x8,{DDv}', 'ldrb w8,[x19,#0x10]', 'cbnz w8,{DDv}'] + _hdS(DWE_N, 1) + ['mov w22,w1', 'cbz w1,{DDv}', 'mov x0,x21', 'bl {HSN}', 'mov w23,w0',
         'adrp x9,%#x' % GP, 'bl {DFH}'] + \
        (['mov w9,#0x75', 'mov x10,x21', 'mov w11,w22', 'mov w12,w23', 'ldrb w13,[x19,#0x10]', 'bl {LOG}'] if LOGON else []) + ['cbz w23,{DDv}',
         'ldr x9,[x19,#8]', 'cbz x9,{DDv}', 'add x9,x9,#0xbf0', 'mov x10,#0x2008', 'ldrsw x10,[x9,x10]', 'ldrb w11,[x19,#0x10]', 'mov w12,#0',
         'add x13,x9,#8', 'cmp x10,#0x80', 'b.hi {DDv}',
         ('L', 'DDl'), 'cbz x10,{DDd}', 'ldrb w14,[x13,#4]', 'sub w14,w14,#3', 'cmp w14,#1', 'b.hi {DDn}', 'ldrb w14,[x13,#2]', 'cmp w14,w11',
         'cinc w12,w12,eq', ('L', 'DDn'), 'add x13,x13,#0x40', 'sub x10,x10,#1', 'b {DDl}',
         ('L', 'DDd')] + (['mov w22,w12', 'mov w9,#0x76', 'ldr x10,[x19,#0x18]', 'mov w11,w12', 'ldrb w12,[x19,#0x10]', 'mov x13,x19', 'bl {LOG}', 'mov w12,w22'] if LOGON else []) + [
         'and w12,w12,#1', 'cbz w12,{DDv}',
         ] + _SECOND_HIT + [
         'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % (DWT & 0xfff), 'stp x19,x20,[x9]'] + \
        (['ldr x8,[x19,#8]', 'ldrb w9,[x19,#0x10]', 'eor w9,w9,#1', 'mov w10,#0x2f8', 'umaddl x8,w9,w10,x8', 'add x8,x8,#0x10',
          'ldr x9,[x8,#0xa8]', 'mov w13,#0', 'cbz x9,{DDq}', 'ldr x10,[x8,#0xa0]', 'add x9,x9,x10', 'ldr x10,[x8,#0x88]', 'sub x9,x9,#1',
          'lsr x11,x9,#4', 'and x9,x9,#0xf', 'ldr x10,[x10,x11,lsl #3]', 'mov w11,#0xf4', 'umaddl x9,w9,w11,x10', 'ldrh w13,[x9,#0xb0]',
          'ldrh w10,[x9,#0xc0]', 'orr w13,w10,w13,lsl #16', ('L', 'DDq'),
          'mov w9,#0x77', 'ldr w10,[sp,#0x50]', 'ldr w11,[sp,#0x54]', 'mov w12,w21', 'bl {LOG}'] if LOGON else []) + [
         'mov w0,w21', 'b {DDo}',
         ('L', 'DDv'), 'mov x0,x19', 'bl @0x7a6970',
         ('L', 'DDo'), 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x160', 'ret']
NEWD += [('L', 'DWI'), 'adrp x16,%#x' % GP, 'add x16,x16,#%#x' % (DWT & 0xfff), 'ldr x17,[x16]', 'cmp x17,x27', 'b.ne {DIv}', 'ldr x8,[x16,#8]',
         'str xzr,[x16]', 'ret', ('L', 'DIv'), 'ldr x8,[x27,#0x38]', 'ret']
# DWS at 0x797928 (bl 0x7A06A0(BU, n), the strike's use spend): the tome strike DWD just made does not spend the weapon (DWT's BU
#  and a tome row other than the equipped item); else the original call.
NEWE = [('L', 'DWS'), 'adrp x16,%#x' % GP, 'add x16,x16,#%#x' % (DWT & 0xfff), 'ldr x17,[x16]', 'cmp x17,x0', 'b.ne {DSv}', 'ldr x17,[x16,#8]',
         'ldr x9,[x0,#0x38]', 'cmp x17,x9', 'b.eq {DSv}', 'ret', ('L', 'DSv'), 'b @0x7a06a0']
# DWC (2026-12-14, owner: "I want the unit to be able to equip both, or when the unit attacks with a weapon, make them follow up
#  with the last used magic"): the battle scene played the Dual Wield magic strike with the weapon swing. Measured in Eden (log
#  build, Kai): ActionAttack's start 0x107ECC0 (x0 = action, [action+0x18] = the strike's data SD) starts the clip whose hash is
#  SD+0x40 (Attack1 / 2 / 3 / AttackR; 0x107EFCC -> 0x1097FC0); SD+8 = the attacking side (0 = the unit that started the fight),
#  SD+0x30 = the previous strike's SD (a list of the fight's strikes; first = 0). Seen: strike data in order 0,0,1,0,0 with damage
#  30, 34 (the magic strike), 0, 30, 34. DWC at 0x107ECE4 ('ldr x20, [x0, #0x18]', redone): when DWF is set, SD+8 is 0, the hash
#  is Attack1 / 2 / 3 / R (not C, see DWC crit below) and an odd number of earlier side-0 strikes are in the list (the strikes DWD makes magic: its 2nd,
#  4th), SD+0x40 = AttackM2. dw_cast.py fills AttackM2 of the Dual Wield classes' weapon sets with their tome cast. Uses x14-x17
#  (not yet set at that point of the function).
def H31(t):
    h = 0
    for ch in t.encode(): h = (h * 31 + ch) & 0xffffffff
    return h
assert H31('Attack1') == 0x3af772c9 and H31('AttackM2') == 0x23f6e9ed and H31('AttackMC') == H31('AttackM1') + 0x12 == 0x23f6e9fe and H31('AttackC') == 0x3af772db
_AH = lambda r, n: ['movz %s,#%#x' % (r, H31(n) & 0xffff), 'movk %s,#%#x,lsl #16' % (r, H31(n) >> 16)]
# 10B7F0C / 10B7F48 / 10B7F50 choose AttackC / SC / MC. Route all
# three through effect selection. Never substitute a noncritical clip
# (prior AttackM2 stall). dw_critical.py fills missing weapon-set MCs.
chk(0x10b7f0c,'add w20, w20, #0x12')
chk(0x10b7f48,'add w20, w8, #0xcc')
chk(0x10b7f54,'orr w20, w8, w9')
# DWC magic mode (2026-12-15, owner: "I selected the shining spear + thoron, but cai attacked with fire instead? ... it also was just
#  waving the spear instead of attacking with it for the first attack"). Measured in Eden (log build, Kai, Sorel's lance+5 + Thoron,
#  adjacent axe enemy): the fight's side-0 strikes came as AttackM1 (weapon strike, 30) / AttackM2 (tome strike, 34) / enemy Attack1 /
#  AttackM1 / AttackM2, so the hash test above never matched. Read in main.mem: the scene picks a strike's clip family from the unit's
#  attack mode (+0x38: 3 -> AttackM1..3, 4 -> AttackS1..3, else Attack1..3 / R; 0x10B7D94, 0x10B7E80), and the mode is 3 when the
#  look has a spell (+0x2D60) and the weapon set has an AttackM1 clip (0x1088590, 0x10AF4B4). dw_spell_code.py's look key gives the
#  Dual Wield unit the tome's spell for the whole fight, so the weapon strikes played the weapon set's magic clip (AB_999MC_W2
#  AttackM1 = W1&, a raised weapon and a spell shot). Now, for a Dual Wield side-0 strike: AttackM1 / M2 / M3 on a weapon strike (even
#  count) -> Attack1, AttackMC -> AttackC; on the tome strike (odd) AttackM1 / M3 -> AttackM2 (the cast), AttackMC left as it is.
#  Attack1 / 2 / 3 / R are handled as before. A tome set has no Attack* clip and falls back to AttackM1 (0x10906B8), so ranged
#  tome strikes keep their cast.
# 2026-12-15: DWC is its own block DCB, placed in the zero padding below 0x600000 as GM (in NEWE its growth pushed C2's cbz out of
#  range, and the 0x600000.. windows are full).
# DWC spell (2026-12-15 evening, owner: "IT IS GIVING MAGIC EFFECTS ON WEAPON STRIKES"). Seen in Eden (final build, Kai, lance +
#  Thoron, adjacent axe enemy): the lance strike played its thrust but with the Thoron circle on the hit. The scene reads the look's
#  spell at look+0x2D60 while effects play (readers 0x108BD70, 0x10AF4B4, 0x1124404 among others; written at 0x1091684 when the look
#  is built), and the Dual Wield look key gives the whole fight the tome's spell. DWC now, on a Dual Wield weapon strike (DWF bit 1
#  clear), saves {look, spell} in DWX and clears the look's spell; on the tome strike (DXR) it puts the spell back if the saved look is
#  this action's look. Any strike of a fight without Dual Wield clears DWX without writing (DCz). The look is reached as ActionAttack
#  does: [[[action+8]+0x328]+0x58]+0x188 (0x107ED44, 0x10B7C90). Uses x12-x15 (free at 0x107ECE4).
_LOOK = lambda F: [x.replace('@F', F) for x in ['ldr x12,[x0,#8]', 'cbz x12,{@F}', 'ldr x12,[x12,#0x328]', 'cbz x12,{@F}', 'ldr x12,[x12,#0x58]', 'cbz x12,{@F}', 'ldr x12,[x12,#0x188]', 'cbz x12,{@F}']]
DCB = [('L', 'DWC')] + (['stp x29,x30,[sp,#-0x40]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x30]', 'mov w9,#0x43', 'mov x10,#0', 'mov x11,#0', 'ldr x13,[x0,#0x18]', 'adrp x12,%#x' % GP, 'ldrb w12,[x12,#%#x]' % (DWF & 0xfff), 'cbz x13,{DLq1}', 'ldr w10,[x13,#8]', 'ldr w11,[x13,#0x40]', ('L', 'DLq1'), 'bl {LOG}', 'ldr x13,[sp,#0x30]', 'ldp x11,x12,[sp,#0x20]', 'ldp x9,x10,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40'] if DWLOG else []) + ['ldr x20,[x0,#0x18]', 'adrp x16,%#x' % GP, 'ldrb w17,[x16,#%#x]' % (DWF & 0xfff), 'cbz w17,{DCz}', 'cbz x20,{DCo}',
         'ldr w17,[x20,#8]', 'cbnz w17,{DCo}', 'ldr w17,[x20,#0x40]'] + _AH('w16', 'AttackM1') + ['sub w16,w17,w16', 'cmp w16,#2', 'b.ls {DCm}',
         'cmp w16,#0x12','b.eq {DCm}','cmp w16,#0xcc','b.eq {DCm}'] + _AH('w16','Attack1') + [
         'sub w17,w17,w16','cmp w17,#2','b.ls {DCm}','cmp w17,#0x12','b.eq {DCm}','cmp w17,#0x21','b.ne {DCo}',
         ('L', 'DCm'), 'mov x16,x20', 'mov w15,#0', 'mov w14,#64',
         ('L', 'DCl'), 'ldr x16,[x16,#0x30]', 'cbz x16,{DCd}', 'subs w14,w14,#1', 'b.eq {DCo}', 'ldr w17,[x16,#8]', 'cbnz w17,{DCl}', 'add w15,w15,#1', 'b {DCl}',
         ('L','DCd'),'and w15,w15,#1','stp x15,x30,[sp,#-0x10]!','bl {DWEFFECT}','ldp x15,x30,[sp],#0x10',
         'ldr w17,[x20,#0x40]'] + _AH('w16','AttackM1') + [
         'sub w16,w17,w16','cmp w16,#0x12','b.eq {DCcrit}','cmp w16,#0xcc','b.eq {DCcrit}'] + _AH('w14','AttackC') + [
         'cmp w17,w14','b.eq {DCcrit}','adrp x17,%#x' % GP,'ldrb w17,[x17,#0xd10]',
         'cmp w17,#3','b.eq {DCo}','cmp w17,#7','cinc w15,w15,eq','and w15,w15,#1',
         'cbz w15,{DCweapon}'] + _AH('w17','AttackM2') + [
         'b {DCwrite}',('L','DCweapon'),'cmp w16,#2','b.hi {DCo}'] + _AH('w17','Attack1') + [
         'b {DCwrite}',('L','DCcrit'),'adrp x14,%#x' % GP,'ldrb w16,[x14,#0xd10]',
         'cmp w16,#3','b.eq {DCmagic}','cmp w16,#7','cinc w15,w15,eq','and w15,w15,#1',
         'cbnz w15,{DCmagic}'] + _AH('w16','AttackSC') + [
         'cmp w17,w16','b.eq {DCo}','ldrb w17,[x14,#0xd11]','cmp w17,#3','b.eq {DCbow}'] + _AH('w17','AttackC') + [
         'b {DCwrite}',('L','DCbow'),'mov w17,w16','b {DCwrite}',('L','DCmagic')] + _AH('w17','AttackMC') + [
         ('L','DCwrite'),'str w17,[x20,#0x40]','b {DCo}',
         ('L','DCz'),'adrp x14,%#x' % GP,'add x14,x14,#0xff0','stp xzr,xzr,[x14]',
         ('L', 'DCo')] + (['stp x29,x30,[sp,#-0x40]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x30]', 'mov w9,#0x63', 'mov x10,#0', 'mov x11,#0', 'ldr x13,[x0,#0x18]', 'adrp x12,%#x' % GP, 'ldrb w12,[x12,#%#x]' % (DWF & 0xfff), 'cbz x13,{DLq2}', 'ldr w10,[x13,#8]', 'ldr w11,[x13,#0x40]', ('L', 'DLq2'), 'bl {LOG}', 'ldr x13,[sp,#0x30]', 'ldp x11,x12,[sp,#0x20]', 'ldp x9,x10,[sp,#0x10]', 'ldp x29,x30,[sp],#0x40'] if DWLOG else []) + ['b @0x107ece8']
# DWC tome fight (2026-12-15 evening): when the fight's weapon is itself the tome (DWF bit 1; at range the game equips the tome, as the
#  dwlog build showed: DWF 3 for Kai's lance + Thoron against an archer 2 spaces away), the tome strike keeps the clip the game picked.
#  Log: strike 1 AttackM2, strike 2 AttackM1 (the tome set alternates its casts); DWC turned the second into AttackM2 again and Eden
#  showed the second cast start and the scene cut back to the map. Now an odd strike with DWF bit 1 goes straight to DCo.
# DWM (2026-12-15 evening): the strike's prepare 0x107E080 caches the look's spell and the attack mode in the actor (+0x38 mode,
#  +0x40 spell; 'bl 0x10AF320' at 0x107E0BC, mode from 0x1088590(spell)), so clearing the look's spell in DWC alone left the cached
#  spell on the weapon strike (seen in Eden: the lance thrust with Thoron lightning). DWM replaces that call: for a Dual Wield
#  side-0 strike it clears (weapon strike, DWF bit 1 clear) or puts back (tome strike) the look's spell the same way as DWC, then
#  calls 0x10AF320, so the cache and the mode follow. x19 = the action there (0x107E0B0); uses x12-x17.
DCB += [('L', 'DWM'), 'stp x29,x30,[sp,#-0x20]!', 'stp x0,x1,[sp,#0x10]', 'mov x0,x19', 'adrp x16,%#x' % GP, 'ldrb w17,[x16,#%#x]' % (DWF & 0xfff),
        'cbz w17,{DMc}', 'cbz x1,{DMc}', 'ldr w17,[x1,#8]', 'cbnz w17,{DMc}', 'mov x16,x1', 'mov w15,#0', 'mov w14,#64',
        ('L', 'DMl'), 'ldr x16,[x16,#0x30]', 'cbz x16,{DMd}', 'subs w14,w14,#1', 'b.eq {DMc}', 'ldr w17,[x16,#8]', 'cbnz w17,{DMl}', 'add w15,w15,#1', 'b {DMl}',
        ('L','DMd'),'and w15,w15,#1','bl {DWEFFECT}',
        ('L','DMc'),'ldp x0,x1,[sp,#0x10]','ldp x29,x30,[sp],#0x20','b @0x10af320',
        # w15 = strike parity. A spell then weapon reverses which strike
        # restores the original look. Two spells swap only the effect name.
        ('L','DWEFFECT')] + _LOOK('DEout') + [
        'adrp x14,%#x' % GP,'ldrb w17,[x14,#0xd10]','cmp w17,#7','cinc w15,w15,eq',
        'add x14,x14,#0xff0','and w15,w15,#1','cbnz w15,{DErestore}',
        'ldr x13,[x12,#0x2d60]','cbz x13,{DEout}','mov x16,xzr','cmp w17,#3','b.ne {DEsave}',
        'adrp x16,%#x' % GP,'ldr x16,[x16,#0xd38]','cbz x16,{DEout}','cmp x16,x13','b.eq {DEout}',
        ('L','DEsave'),'stp x12,x13,[x14]','str x16,[x12,#0x2d60]','ret',
        ('L','DErestore'),'ldp x15,x13,[x14]','cmp x12,x15','b.ne {DEout}',
        'str x13,[x12,#0x2d60]','stp xzr,xzr,[x14]',('L','DEout'),'ret']
# DVS (2026-12-14 morning, owner: "duel - there is a sound effect but no voiceline STILL"). Eden measuring builds (never shipped;
#  /tmp/vlog voice_log*.py, Kai with a test Job.bin giving Caladrius Duel and War Cry, owner's Auto save, nothing saved):
#  - War Cry's shout is not read from 演出ボイス by code: its map gesture '計略' (0x7BAE60 -> 0x76F150, hash 0x9BDE772B) carries an
#    animation signal "Signal_Voice" (0xD17AC0, string at 0x1B331CA) with the category "Strategy"; the listener 0x10EF770 /
#    0x10EF7B0 plays it through 0x10B4190 ('V_AV_<VoiceID>_<Arg>'). Log: FXS / FXQ (payload "Strategy"), then FXV V_AV + Strategy.
#  - Duel: the same signal with "Strategy" reached the listener and passed its first checks (FXS / FXQ), but 0x10EF7FC found
#    [[0x222C860]+8]+0x71 bit 7 set (FXF 0x80) and dropped it. That byte is the current combat context: 0x11095C0 sets +0x70 bit 15
#    from the combat data's flag word +0x2C0C bit 23 (0x11097A8). War Cry builds no combat (context null, check skipped). The same
#    bit also gates the map-unit voice 0x820BC4 and the battle-scene voice 0x10B0500. What sets +0x2C0C bit 23 was NOT traced.
#  DVS at 0x10EF800 ('tbnz w8, #7, #0x10EF850'): when that bit is set, the signal still plays if its category (x20, set at
#  0x10EF7EC) is exactly "Strategy" (the command shout); any other category is dropped as before. Nothing unit-, class- or
#  map-specific. GVC (above) did not run in the Duel test (no FXU line) and is left as it was. Assembled last (after GA2, NEWV /
#  GAV) so the other lists keep their gaps.
NEWV = [('L', 'DVS'), 'and w16,w8,#0x80', 'cbz w16,{DVk}', 'cbz x20,{DVd}', 'ldr x16,[x20]', 'movz x17,#0x7453', 'movk x17,#0x6172,lsl #16',
         'movk x17,#0x6574,lsl #32', 'movk x17,#0x7967,lsl #48', 'cmp x16,x17', 'b.ne {DVd}', 'ldrb w16,[x20,#8]', 'cbnz w16,{DVd}',
         ('L', 'DVk'), 'b @0x10ef804', ('L', 'DVd'), 'b @0x10ef850']
# DWU accounts for the chosen secondary item when results are applied.
# Count this side's type 3/4 log entries by item ID and respect max uses.
# DUB (2026-12-13): seen in the owner's Eden log, DWU ran 10 times in one fight and took 1 use each time (tome 10 -> 0). It now
#  spends once per (battle, unit, battle-log count): 3 words at 0x22B3FB0 (page tail, after SQP).
DUB = 0x22b3fb0; assert DUB + 0x18 <= REV and DUB & ~0xfff == GP
NEWE += [('L', 'DWU'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
         'stp x0,x1,[sp,#0x50]', 'mov x19,x0', 'cbz x19,{DUo}', 'ldrb w8,[x19,#0x10]', 'cmp w8,#1', 'b.hi {DUo}', 'ldr x21,[x19,#0x18]', 'cbz x21,{DUo}',
         'ldr x8,[x21,#0x188]', 'cbz x8,{DUo}'] + _hdS(DWE_N, 1) + ['cbz w1,{DUo}', 'mov x0,x21', 'bl {HSN}', 'cbz w0,{DUo}',
         *second_item('DUo'), 'mov x22,x13',
         ('L', 'DUf'), 'ldrb w24,[x14,#0x57]', 'ldr w17,[x22,#4]', 'and w17,w17,#0xf', 'mul w24,w24,w17', 'ldrh w23,[x14,#0x10]', 'ubfx w23,w23,#0,#12', 'ldr x8,[x19,#0x38]', 'cbz x8,{DUe}', 'ldrh w8,[x8,#0x10]', 'ubfx w8,w8,#0,#12',
         'cmp w8,w23', 'b.eq {DUo}',
         ('L', 'DUe'), 'ldr x9,[x19,#8]', 'cbz x9,{DUo}', 'add x9,x9,#0xbf0', 'mov x10,#0x2008', 'ldrsw x10,[x9,x10]', 'ldrb w11,[x19,#0x10]', 'mov w12,#0',
         'add x13,x9,#8', 'cmp x10,#0x80', 'b.hi {DUo}',
         ('L', 'DUl'), 'cbz x10,{DUd}', 'ldrb w14,[x13,#4]', 'sub w14,w14,#3', 'cmp w14,#1', 'b.hi {DUn}', 'ldrb w14,[x13,#2]', 'cmp w14,w11', 'b.ne {DUn}',
         'ldr w14,[x13,#8]', 'cmp w14,w23', 'cinc w12,w12,eq', ('L', 'DUn'), 'add x13,x13,#0x40', 'sub x10,x10,#1', 'b {DUl}',
         ('L', 'DUd'), 'cbz w12,{DUo}', 'ldr x9,[x19,#8]', 'mov x10,#0x2008', 'add x10,x10,#0xbf0', 'ldrsw x10,[x9,x10]', 'adrp x16,%#x' % GP, 'add x16,x16,#%#x' % (DUB & 0xfff),
         'ldp x14,x15,[x16]', 'ldr x17,[x16,#0x10]', 'cmp x14,x9', 'ccmp x15,x21,#0,eq', 'ccmp x17,x10,#0,eq', 'b.eq {DUo}', 'stp x9,x21,[x16]', 'str x10,[x16,#0x10]',
         'ldrb w8,[x22,#2]', 'add w8,w8,w12', 'cmp w8,w24', 'csel w8,w24,w8,hi', 'strb w8,[x22,#2]',   # +2 = uses spent: add, capped at max (w24)
          'ldrb w9,[x22,#3]',
         'and w9,w9,#0xfffffff7', 'strb w9,[x22,#3]'] + \
        (['mov w24,w8', 'mov w9,#0x7a', 'mov x10,x21', 'mov w11,w23', 'mov w13,w24', 'bl {LOG}'] if LOGON else []) + [
         ('L', 'DUo'), 'ldp x0,x1,[sp,#0x50]', 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60',
         'b @0x7a2950']
NEWF += [('L', 'PSS'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x23,x24,[sp,#0x30]',
       'str x0,[sp,#0x58]', 'str x9,[sp,#0x50]', 'mov x23,x0', 'cbz x23,{PSo}', 'adrp x9,%#x' % GP, 'str x23,[x9,#%#x]' % (PHP & 0xfff), 'ldr x10,[x23]', 'str x10,[x9,#%#x]' % ((PHK + 8) & 0xfff), 'adrp x8,0x216a000', 'ldr x8,[x8,#0xed0]', 'ldr x8,[x8]', 'str x8,[x9,#%#x]' % (PHK & 0xfff), 'mov x0,x23', 'bl {SQD}',
       'adrp x8,0x216a000', 'ldr x8,[x8,#0xed0]', 'ldr x8,[x8]', 'cbz x8,{PSo}', 'ldrb w24,[x8,#0x18]'] + \
      (['mov w9,#0x50', 'mov x10,x23', 'mov w11,w24', 'mov w12,#0', 'mov w13,#0', 'bl {LOG}'] if LOGON else []) + \
      ['adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{PSo}', 'ldr x8,[x8,#0x38]', 'cbz x8,{PSo}', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16',
       'add x21,x8,x9', 'mov w22,#0',
       ('L', 'PSa'), 'ldr x19,[x21]',
       ('L', 'PSl'), 'cbz x19,{PSna}', 'ldr x8,[x19,#0x188]', 'cbz x8,{PSna}', 'ldrb w8,[x19,#0x828]', 'cbz w8,{PSnx}'] + army(20, 19) + [
       'cmp w20,w24', 'b.ne {PSnx}'] + _hdS(SOE_N, 1) + ['cbz w1,{PSnx}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{PSnx}'] + _fade('x23', 19, None, 0) + \
      (['mov w9,#0x51', 'mov x10,x23', 'mov x11,x19', 'mov w12,w24', 'mov w13,#0', 'bl {LOG}'] if LOGON else []) + [
       ('L', 'PSnx'), 'ldr x19,[x19,#0x1b0]', 'b {PSl}',
       ('L', 'PSna'), 'add x21,x21,#0x18', 'add w22,w22,#1', 'cmp w22,#4', 'b.lo {PSa}',
       ('L', 'PSo'), 'ldr x0,[sp,#0x58]', 'ldr x9,[sp,#0x50]', 'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60',
       'cmp w9,#1', 'b @0x729214']
_INV = {'eq': 'ne', 'ne': 'eq', 'hs': 'lo', 'lo': 'hs', 'mi': 'pl', 'pl': 'mi', 'hi': 'ls', 'ls': 'hi', 'ge': 'lt', 'lt': 'ge', 'gt': 'le', 'le': 'gt'}
def far(items):   # conditional branches -> inverted skip + b (the gaps of 0x1600000.. can be more than 1 MB apart)
    import re as _rf
    o = []
    for n, it in enumerate(items):
        m = isinstance(it, str) and (_rf.match(r'b\.(\w+) (\{\w+\})$', it) or _rf.match(r'(cbz|cbnz) (\w+),(\{\w+\})$', it))
        if not m: o.append(it); continue
        sk = '_fx%d' % n
        if m.group(1) in ('cbz', 'cbnz'): o += ['%s %s,{%s}' % ('cbnz' if m.group(1) == 'cbz' else 'cbz', m.group(2), sk), 'b ' + m.group(3), ('L', sk)]
        else: o += ['b.%s {%s}' % (_INV[m.group(1)], sk), 'b ' + m.group(2), ('L', sk)]
    return o
NEWF += [('L', 'HSN'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'str w1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'add x1,sp,#0x10',
         'bl @0x8534f0', 'and w0,w0,#1', 'ldp x29,x30,[sp],#0x20', 'ret']
import re as _re0
code0 = {}
if LOGON or SLOG or DVLOG or DWLOG:
    GA0 = fwsw.make_gaps2(gapasm)(0x1400000, 0x1600000)
    if DVLOG or DWLOG:   # TEMPORARY Eden-only log build: LOG in the zero page padding after the NSO text segment (0x1A452F0..0x1A46000, outside the
        #  text segment's file size; Eden maps the whole page as code). Never ship code there (ObeliskChamber not checked).
        GA0.G = list(range(0x1a45300, 0x1a45f00, 0x20)); GA0.cap = {a_: 8 for a_ in GA0.G}; GA0.i = 0; labels0, code0 = GA0.assemble(C0)
    _f = lambda L: [x if not isinstance(x, str) else x.replace('{LOG}', '@%#x' % labels0['LOG']) for x in L]
    C = _f(C); C2 = _f(C2)
if LOGON: CF = _f(CF)
NEWF = far(NEWF)
if LOGON: NEWF = _f(NEWF)
GAN = fwsw.make_gaps2(gapasm)(0x600000, 0x800000); labelsN, codeN = GAN.assemble(NEWF); assert not set(codeN) & set(code0); code0.update(codeN)
CF = [x if not isinstance(x, str) else x.replace('{BSV}', '@%#x' % labelsN['BSV']) for x in CF]
# DFH bit 1 (2026-12-15 evening, owner: "FIRST STRIKE - WEAPON STRIKE WITH PROPER MELEE OR RANGED WEAPON (SPEAR, SWORD, AXE,
#  GAUNTLET, OR BOW ETC) ANIMATION / SECOND STRIKE - TOME MAGIC"): bit 1 is now set only when the fight's weapon is attack magic (種類 5 or 6, 用途 1, row
#  +0x48), not for any weapon reaching 2 spaces (that took in bows and the Levin Sword, whose strikes then kept the magic clips).
# DPI / DFH (2026-12-15) in the zero padding below 0x600000, placed before NEWD (same scan as the DW pieces further down)
import numpy as _np
_U0 = gapasm.used(); _w0 = _np.frombuffer(bytes(mem[:0x600000]), dtype='<u4'); _z0 = _np.diff(_np.concatenate([[0], (_w0 == 0).astype(_np.int8), [0]]))
_ZCAP0 = {}
for _s0, _e0 in zip(_np.nonzero(_z0 == 1)[0], _np.nonzero(_z0 == -1)[0]):
    _a0, _l0 = int(_s0) * 4, int(_e0 - _s0)
    if _a0 < 0x100000 or _l0 < 5: continue
    _pv = next(md.disasm(bytes(mem[_a0 - 4:_a0]), _a0 - 4), None)
    if _pv is None or _pv.mnemonic not in ('ret', 'retab', 'b', 'br') or any((_a0 + k_) in _U0 for k_ in range(4 * _l0)): continue
    _ZCAP0[_a0] = _l0
_ZC0 = [[]]
for g in sorted(_ZCAP0):
    if _ZC0[-1] and g - _ZC0[-1][-1] >= 0xf0000: _ZC0.append([])
    _ZC0[-1].append(g)
# DFR reads the actual first item from BU+0x2C or its inventory slot
# at +0x28 as 0x79EE28 does. Real strikes may leave BU+0x38 empty.
# main.mem 76BED0 reads count, 75454C..7545AC walks the byte route
# with signed direction tables at 220A548. Cache only a completed route
# description. The game may cancel a move or change its destination.
chk(0x76bed0, 'ldr w8, [x2, #0x88]')
chk(0x75454c, 'ldp w11, w13, [x19, #0x94]')
assert struct.unpack_from('<Q',mem,0x216af90)[0] == 0x220a548
assert struct.unpack_from('<Q',mem,0x216b018)[0] == 0x220d140
_ROUTE = [
    ('L','RVPATH'), 'ldr w8,[x2,#0x88]', 'sub w9,w8,#1', 'cmp w9,#127', 'b.hi {RVexit}',
    'mov x9,x2','mov x15,x30','bl {RVEND}','mov x30,x15',
    'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % (RVT & 4095), 'str x1,[x9]',
    'str w8,[x9,#8]', 'stp w10,w11,[x9,#12]', 'stp w12,w13,[x9,#20]',
    ('L','RVexit'), 'b @0x76bed4',
    # x9 route, w8 count. Preserve x0..x8, x15. Return start and end.
    ('L','RVEND'), 'ldp w10,w11,[x9,#0x94]', 'mov w12,w10', 'mov w13,w11',
    'add x9,x9,#8','mov w14,w8','adrp x16,0x220a000','add x16,x16,#0x548',
    ('L','RVstep'), 'ldrb w17,[x9],#1','add x17,x16,x17',
    'ldrsb w16,[x17]', 'add w12,w12,w16', 'ldrsb w16,[x17,#0x100]', 'add w13,w13,w16',
    'adrp x16,0x220a000','add x16,x16,#0x548','subs w14,w14,#1','b.ne {RVstep}', 'ret',
    ('L','RVCOUNT'), 'stp x19,x30,[sp,#-0x10]!', 'mov x19,x0','mov w1,#82','bl {STATE}',
    'cbz x0,{RVzero}', 'ldr w0,[x0,#0x20]', 'cbz w0,{RVzero}', 'sub w0,w0,#1',
    'and w1,w0,#255', 'lsr w2,w0,#8', 'ldrsb w3,[x19,#0x248]','ldrsb w4,[x19,#0x249]',
    # Current player course from 73C8B8. Accept only matching origin and endpoint.
    'adrp x9,0x220d000','ldr x9,[x9,#0x140]','cbz x9,{RVcache}',
    'add x9,x9,#0x18','ldr w8,[x9,#0x88]','sub w10,w8,#1','cmp w10,#127','b.hi {RVcache}',
    'bl {RVEND}', 'bl {RVmatch}', 'b.eq {RVgot}',
    ('L','RVcache'), 'adrp x9,%#x' % GP, 'add x9,x9,#%#x' % (RVT & 4095),
    'ldr x10,[x9]', 'cmp x10,x19','b.ne {RVfallback}', 'ldr w8,[x9,#8]',
    'ldp w10,w11,[x9,#12]','ldp w12,w13,[x9,#20]','bl {RVmatch}', 'b.eq {RVgot}',
    # Other movement systems without a course retain the old displacement rule.
    ('L','RVfallback'), 'subs w8,w3,w1','cneg w8,w8,mi','subs w9,w4,w2','cneg w9,w9,mi','add w8,w8,w9',
    ('L','RVgot'), 'cmp w8,#30','mov w0,#30','csel w0,w8,w0,ls','b {RVret}',
    ('L','RVzero'), 'mov w0,wzr', ('L','RVret'), 'ldp x19,x30,[sp],#0x10','ret',
    ('L','RVmatch'), 'cmp w10,w1','ccmp w11,w2,#0,eq','ccmp w12,w3,#0,eq','ccmp w13,w4,#0,eq','ret']
# BattleInfoWindow and CmdBtlCombatWindow share 18680C0. At 1868330
# x0 is the side and w20 the displayed count. Return the ordinary number
# via 1868334, or a formatted pair via the T_Num path at 18685C4.
chk(0x1868330, 'bl #0x7a6970')
chk(0x1868334, 'mov w21, w0')
chk(0x18683d0, 'bl #0x7abde0')
chk(0x18685c4, 'adrp x1, #0x1b0b000')
def pair_format(fmt):
    buf = (fmt.encode()+bytes(16))[:16]
    return mov64(8,int.from_bytes(buf[:8],'little')) + mov64(9,int.from_bytes(buf[8:],'little')) + ['stp x8,x9,[sp,#0x40]']
_FREST = ['ldp x23,x24,[sp,#0x30]','ldp x21,x22,[sp,#0x20]','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x160']
_FORECAST = [('L','PREVIEW'), 'stp x29,x30,[sp,#-0x160]!', 'mov x29,sp',
    'stp x19,x20,[sp,#0x10]','stp x21,x22,[sp,#0x20]','stp x23,x24,[sp,#0x30]',
    'mov x19,x0','str w20,[sp,#0x158]', 'bl @0x7a6970','str w0,[sp,#0x15c]',
    'ldrb w8,[x19,#0x10]', 'cbnz w8,{DDv}', 'ldr x21,[x19,#0x18]', 'cbz x21,{DDv}',
    'ldr x8,[x21,#0x188]', 'cbz x8,{DDv}', 'ldr x8,[x19,#8]', 'cbz x8,{DDv}',
    'ldr w8,[x8,#0x2c0c]', 'tst w8,#1', 'b.eq {DDv}'] + _hdS('SID_[e]FW_疾走[効果]',1) + [
    'cbz w1,{FPdual}', 'mov x0,x21','bl @%#x' % labelsN['HSN'], 'cbz w0,{FPdual}',
    'mov x0,x21','bl {RVCOUNT}','cbz w0,{DDv}',
    # Re-evaluate base damage before the game's damage multipliers. Do not
    # grant any skills, write the battle log or commit the temporary base.
    'ldr x8,[x19,#0xa8]', 'cbz x8,{DDv}', 'ldr x9,[x19,#0xa0]', 'add x8,x8,x9',
    'ldr x9,[x19,#0x88]', 'cbz x9,{DDv}', 'sub x8,x8,#1','lsr x10,x8,#4','and x8,x8,#0xf',
    'ldr x9,[x9,x10,lsl #3]','cbz x9,{DDv}', 'mov w10,#0xf4','umaddl x22,w8,w10,x9',
    'ldrsh w23,[x22]', 'cmp w23,#0','b.lt {DDv}','add w8,w23,w0','strh w8,[x22]',
    'mov x0,x19','bl @0x7a6970','strh w23,[x22]','str w0,[sp,#0x15c]','b {DDv}',
    ('L','FPdual'),'cmp w20,#2','b.eq {FPread}','cmp w20,#4','b.ne {DDv}',
    ('L','FPread')] + _hdS(DWE_N,1) + [
    'cbz w1,{DDv}', 'mov x0,x21','bl @%#x' % labelsN['HSN'], 'cbz w0,{DDv}'] + _SECOND_HIT + [
    'ldr w1,[sp,#0x15c]', 'cmp w1,w21','b.eq {DDv}', 'mov w2,w21','ldr w8,[sp,#0x158]',
    'cmp w8,#4','b.eq {FPfour}'] + pair_format('%d+%d') + ['b {FPwrite}',('L','FPfour')] + pair_format('(%d+%d)×2') + [
    ('L','FPwrite'), 'add x0,sp,#0x40','bl @0x7abde0'] + _FREST + ['b @0x18685c4',
    ('L','DDv'),'ldr w0,[sp,#0x15c]'] + _FREST + ['b @0x1868334']
# DWF bit 1 = primary spell, bit 2 = secondary weapon. The battle
# look contains the follow-up spell. Preserve the primary effect separately.
DPB = far(_DPI + _PAIR + _STATE + _ROUTE + _FORECAST + [
           ('L','DFH'),'stp x9,x30,[sp,#-0x10]!','cbz w23,{DFnone}',
           *second_item('DFnone'),'mov w11,#1',*attack_magic('x14','w12','DFweapon'),'b {DFbase}',
           ('L','DFweapon'),'ldrb w8,[x14,#0x48]','adrp x9,%#x' % GP,'strb w8,[x9,#0xd11]','mov w11,#5',('L','DFbase'),'bl {DFR}','cbz x10,{DFnone}',
           *attack_magic('x10','w12','DFphysical'),'orr w11,w11,#2','cmp w11,#3','b.ne {DFs}',
           'ldr x0,[x10,#0x1b8]','cbz x0,{DFnone}','bl @0x7ac700',
           ('L','DFresolve'),'nop','adrp x9,%#x' % GP,'str x0,[x9,#0xd38]','mov w11,#3','b {DFs}',
           ('L','DFphysical'),'ldrb w8,[x10,#0x48]','adrp x9,%#x' % GP,'strb w8,[x9,#0xd11]','cmp w11,#1','b.eq {DFs}',('L','DFnone'),'mov w11,wzr',
           ('L','DFs'),'ldp x9,x30,[sp],#0x10','strb w11,[x9,#%#x]' % (DWF & 0xfff)] +
          (['stp x29,x30,[sp,#-0x10]!', 'mov x16,x9', 'mov w17,w11', 'mov w9,#0x44', 'bl {DFR}', 'mov w11,w17', 'mov x12,#0',
            'cbz x10,{DFq}', 'ldrb w12,[x10,#0x5d]', 'ldrh w13,[x10,#0x10]', 'orr w12,w12,w13,lsl #16', ('L', 'DFq'), 'ldrb w13,[x19,#0x10]',
            'bl @%#x' % labels0['LOG'], 'mov x9,x16', 'ldp x29,x30,[sp],#0x10'] if DWLOG else []) + ['ret',
           ('L', 'DFR'), 'ldrh w10,[x19,#0x2c]', 'cbnz w10,{DRt}', 'ldr w10,[x19,#0x28]', 'tst w10,#0x80000000', 'b.ne {DRz}', 'ldr x12,[x19,#0x18]',
           'cbz x12,{DRz}', 'add x12,x12,x10,lsl #3', 'ldrh w10,[x12,#0x33c]', ('L', 'DRt'), 'cbz w10,{DRz}', 'adrp x12,0x2209000', 'ldr x12,[x12,#0x9f8]', 'cbz x12,{DRz}',
           'ldr x12,[x12,#0x40]', 'cbz x12,{DRz}', 'ldr x10,[x12,x10,lsl #3]', 'ret', ('L', 'DRz'), 'mov x10,#0', 'ret']); _ok = None
for _c in _ZC0:
    GAH = fwsw.make_gaps2(gapasm)(0, 0); GAH.G = [g for g in _c if not any(g <= x < g + 4 * _ZCAP0[g] for x in code0)]; GAH.cap = _ZCAP0; GAH.i = 0
    try: _ok = GAH.assemble(DPB); break
    except (IndexError, AssertionError): continue
assert _ok is not None, len(DPB)
labelsH, codeH = _ok; assert not set(codeH) & set(code0); code0.update(codeH); labelsN['DPI'] = labelsH['DPI']; labelsN['DFH'] = labelsH['DFH']; print('DPI', hex(labelsN['DPI']), 'DFH', hex(labelsN['DFH']), file=sys.stderr)
CF = ['bl @%#x' % labelsH[x[4:-1]] if x in ('bl {RVCOUNT}','bl {STATE}') else x for x in CF]
assert cover(0x1868330) is None
code0[0x1868330] = b(0x1868330, labelsH['PREVIEW'], False)
assert cover(0x76bed0) is None
code0[0x76bed0] = b(0x76bed0, labelsH['RVPATH'], False)
dpi_metadata = {'DPI': labelsN['DPI']}   # for dw_spell_code.py's DWL
NEWD = far([x if not isinstance(x, str) else x.replace('{HSN}', '@%#x' % labelsN['HSN']).replace('{DPI}', '@%#x' % labelsN['DPI']).replace('{DFH}', '@%#x' % labelsN['DFH']) for x in NEWD])
if LOGON: NEWD = _f(NEWD)
GAD = fwsw.make_gaps2(gapasm)(0x900000, 0xb00000); labelsD, codeD = GAD.assemble(NEWD); assert not set(codeD) & set(code0); code0.update(codeD); labelsN.update(labelsD)
NEWE = far([x if not isinstance(x, str) else x.replace('{HSN}', '@%#x' % labelsN['HSN']).replace('{DPI}', '@%#x' % labelsN['DPI']) for x in NEWE])   # DWS / DWU (0x900000.. is full)
if LOGON: NEWE = _f(NEWE)
# NEWE: 2026-12-13 moved to 0x1700000.. (0x1000000.. had 199 words and a 3 MB hole); GAF / GA2 skip its gaps
GAE = fwsw.make_gaps2(gapasm)(0x1700000, 0x1800000); labelsE, codeE = GAE.assemble(NEWE); assert not set(codeE) & set(code0); code0.update(codeE); labelsN.update(labelsE)
# ---- PHX(x0 unit, x1 &phase army) (SHWB window; called by PH), after the game's status tick at the unit's own phase start: Shield Ally markers (印, 盾1..8,
# 護1..8; 周期 03 寿命 1) still held are removed. Eden 2026-12-13 (log build, Tobias guards Sophia on turns 1 and 2): at turn 2 Tobias
# held no 盾 marker but Sophia still held 護1 (FWS SM 8) and the command's 印 grant never reached GR, so GS paired nobody and the
# enemy hit Sophia for 32. Why the tick left Sophia's markers is NOT traced.
# Handles from HC's cache (G + 0x44: 盾1..8, 護1..8; valid once +0x84 is set, which any grant through GR does first).
# ---- Shield Ally pair table PAIR (2026-12-13 pm, owner: "make the guard link to look at the unit so regardless of level up or not the
# link will not drop"): 8 entries of 16 bytes, +0 the guarded ally, +8 the shielder, entry k = marker pair k. In the page tail after
# the bss end 0x22B3D08 and below repair_hammer_code's 0x22B3E00 (no script uses 0x22B3D08..0x22B3E00; checked by grep 2026-12-13).
# GS writes it (GST); SB asks SBF first; PHX clears every entry of a unit at its own phase start.
PAIR = 0x22b3d40; assert 0x22b3d08 <= PAIR and PAIR + 8 * 16 <= 0x22b3e00 and PAIR & ~0xfff == GP
PHB = [('L', 'PHX')] + _P + ['mov x19,x0', 'cbz x19,{PXo}', 'ldrb w20,[x1]', 'ldr x8,[x19,#0x188]', 'cbz x8,{PXo}'] + army(21, 19) + [
         'cmp w20,w21', 'b.ne {PXo}', 'adrp x8,%#x' % GP, 'add x8,x8,#%#x' % (PAIR & 0xfff), 'mov w9,#0',
         ('L', 'PXt'), 'ldr x10,[x8]', 'cmp x10,x19', 'b.eq {PXz}', 'ldr x10,[x8,#8]', 'cmp x10,x19', 'b.ne {PXu}', ('L', 'PXz'), 'stp xzr,xzr,[x8]',
         ('L', 'PXu'), 'add x8,x8,#16', 'add w9,w9,#1', 'cmp w9,#8', 'b.lo {PXt}', 'str wzr,[sp,#0x50]', 'adrp x22,%#x' % GP, 'add x22,x22,#%#x' % O, 'ldr w8,[x22,#0x84]', 'cbz w8,{PXo}',
         'add x22,x22,#0x44', 'mov w21,#0',
         ('L', 'PXl'), 'ldr w8,[x22,w21,uxtw #2]', 'cbz w8,{PXn}', 'str w8,[sp,#0x58]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x58', 'bl @0x8534f0',
         'and w0,w0,#1', 'cbz w0,{PXn}', 'ldr w8,[x22,w21,uxtw #2]', 'str w8,[sp,#0x58]', 'mov x0,x19', 'add x1,sp,#0x58', 'bl @0x6ccb40',
         'ldr w8,[sp,#0x50]', 'mov w9,#1', 'lsl w9,w9,w21', 'orr w8,w8,w9', 'str w8,[sp,#0x50]',
         ('L', 'PXn'), 'add w21,w21,#1', 'cmp w21,#16', 'b.lo {PXl}'] + _hdS('SID_[e]FW_盾の守り[印]', 22) + [
         'cbz w22,{PXg}', 'str w22,[sp,#0x58]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x58', 'bl @0x8534f0', 'and w0,w0,#1', 'cbz w0,{PXg}',
         'str w22,[sp,#0x58]', 'mov x0,x19', 'add x1,sp,#0x58', 'bl @0x6ccb40', 'ldr w8,[sp,#0x50]', 'orr w8,w8,#0x10000', 'str w8,[sp,#0x50]',
         ('L', 'PXg')] + (['ldr w11,[sp,#0x50]', 'cbz w11,{PXo}', 'mov x10,x19', 'mov w12,w20', 'ldrsh w13,[x19,#0x1ec]', 'mov w9,#0x72', 'bl {LOG}'] if (SLOG and LOGON) else []) + [
         ('L', 'PXo')] + _E
# SHWB (2026-12-13): own window 0x1500000.. (0x600000.. NEWF and 0x1600000.. C2 are full); with --log, C0's words there are skipped
SHWB = far([x if not isinstance(x, str) else x.replace('{HSN}', '@%#x' % labelsN['HSN']).replace('{PHG}', '@%#x' % labelsN['PHG']) for x in SHWB])
if LOGON: SHWB = _f(SHWB)
GAS = fwsw.make_gaps2(gapasm)(0x1500000, 0x1600000); GAS.G = [g for g in GAS.G if not any(g <= x < g + 4 * GAS.cap[g] for x in code0)]
labelsS, codeS = GAS.assemble(SHWB); assert not set(codeS) & set(code0); code0.update(codeS); labelsN.update(labelsS)
# PHB (2026-12-13, PHX): first of these 1 MB windows with room (outside C and SHWB, which are full)
# ---- Shield Ally pair table (2026-12-13, owner: "Have you tested guarding on turn 2 ?"). Eden, log build, only Tobias and Sophia,
# turn 2: Tobias guards Sophia, an enemy attacks Tobias, he kills it and reaches Lv 100; afterwards he no longer holds his 盾 marker
# (SB: Sophia holds 護1, FINDA finds no guard) and the next attack hits Sophia for 32. The removal is NOT in the combat-log REM
# (0x79A85C: a test hook there logged no removal) and was NOT traced further. So GS records the shielder of pair k (k < 6) in TBL, and when FINDA
# finds no 盾k holder, SB asks SBF: the recorded shielder still guards if he is alive on the map, not hostile to the defender and
# next to it; he gets his 盾k marker back (for GH / CM / CG).
# STB: GST(w0 k, x1 shielder, x2 ally) records pair k. SBF(x0 defender) -> the shielder of the first entry whose ally is the
# defender and whose shielder is alive on the map, not hostile to it and next to it, while the pair still holds either of its
# markers (ally 護k or shielder 盾k; a Fortuna rewind before the command takes both away, the shielder's kill / level-up only 盾k).
# A missing 盾k is given back (GH / CM / CG read it). 0 when there is none.
STB = [('L', 'GST'), 'cmp w0,#8', 'b.hs {GTo}', 'adrp x8,%#x' % GP, 'add x8,x8,#%#x' % (PAIR & 0xfff), 'add x8,x8,w0,uxtw #4', 'stp x2,x1,[x8]', ('L', 'GTo'), 'ret']
STB += [('L', 'SBF')] + _P + ['mov x19,x0', 'mov x20,#0', 'cbz x19,{SFo}', 'adrp x22,%#x' % GP, 'add x22,x22,#%#x' % O, 'ldr w8,[x22,#0x84]',
        'cbz w8,{SFo}', 'adrp x23,%#x' % GP, 'add x23,x23,#%#x' % (PAIR & 0xfff), 'mov w21,#0',
        ('L', 'SFl'), 'add x8,x23,w21,uxtw #4', 'ldr x9,[x8]', 'cmp x9,x19', 'b.ne {SFn}', 'ldr x20,[x8,#8]', 'cbz x20,{SFn}', 'cmp x20,x19', 'b.eq {SFn}',
        'ldr x8,[x20,#0x188]', 'cbz x8,{SFn}', 'ldrb w8,[x20,#0x828]', 'cbz w8,{SFn}', 'ldrsh w8,[x20,#0x1ec]', 'cmp w8,#0', 'b.le {SFn}'] + \
       army(12, 19) + army(24, 20) + hostile(12, 24, 'SFa') + ['b {SFn}', ('L', 'SFa'),
        'ldrsb w9,[x19,#0x248]', 'ldrsb w10,[x20,#0x248]', 'subs w9,w9,w10', 'cneg w9,w9,mi', 'ldrsb w10,[x19,#0x249]', 'ldrsb w11,[x20,#0x249]',
        'subs w10,w10,w11', 'cneg w10,w10,mi', 'add w9,w9,w10', 'cmp w9,#1', 'b.hi {SFn}',
        'mov w24,#0', 'add w8,w21,#25', 'ldr w8,[x22,w8,uxtw #2]', 'cbz w8,{SFs}', 'str w8,[sp,#0x58]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x58', 'bl @0x8534f0',
        'and w24,w0,#1',
        ('L', 'SFs'), 'add w8,w21,#17', 'ldr w8,[x22,w8,uxtw #2]', 'cbz w8,{SFn}', 'str w8,[sp,#0x58]', 'add x0,x20,#0x6d0', 'add x1,sp,#0x58', 'bl @0x8534f0',
        'and w0,w0,#1', 'cbnz w0,{SFy}', 'cbz w24,{SFn}',
        'add w8,w21,#17', 'ldr w8,[x22,w8,uxtw #2]', 'str w8,[sp,#0x58]', 'mov x0,x20', 'add x1,sp,#0x58', 'bl @0x6cc220'] + \
       (['mov x10,x19', 'mov x11,x20', 'mov w12,w21', 'mov w13,#0', 'mov w9,#0x66', 'bl {LOG}'] if (SLOG and LOGON) else []) + [
        ('L', 'SFy'), 'b {SFo}',
        ('L', 'SFn'), 'mov x20,#0', 'add w21,w21,#1', 'cmp w21,#8', 'b.lo {SFl}',
        ('L', 'SFo'), 'mov x0,x20'] + _E
# HPR (2026-12-14, owner: "restore the vfx and invisibility, but show the portrait and hp bar still"): MapDrawHpModel::update
#  (0xF9D000, vtable 0x20354C0) draws each unit's map HP model with alpha s9, taken from the unit's fader alpha ([unit+0x98] vtable +0x10,
#  0xF9D98C..0xF9D9D8), so a hidden Backstab holder's ring is not drawn. At 0xF9D9E0 (mov w0,#0xc, the join after that choice) HPR sets
#  s9 = 1.0 for a unit ([x20+8]) of the player's army (0) on the map (+0x188, (+0x1A1 & 0x1C) == 0 as the original test) that holds
#  SID_[e]FW_隠密[効果]. The later tests (0xF9DA0C display setting, 0xF9DA24) still apply. x0..x17 and s0..s7 are dead there (the next
#  instruction is a bl); x19 / x20 are saved.
HPB = [('L', 'HPR'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'ldr x19,[x20,#8]', 'cbz x19,{HRo}', 'ldr x8,[x19,#0x188]',
       'cbz x8,{HRo}', 'ldrb w8,[x19,#0x1a1]', 'tst w8,#0x1c', 'b.ne {HRo}'] + army(10, 19) + ['cbnz w10,{HRo}'] + \
      _hdS(BSE_N, 1) + ['cbz w1,{HRo}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{HRo}', 'fmov s9,#1.0',
       ('L', 'HRo'), 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'mov w0,#0xc', 'b @0xf9d9e4']
# SHD (2026-12-14): in 0x80DAE0 (the per-unit ground shadow pass, 'Bmap_UnitShadow'), at 0x80DB88 after its alpha > 0 test: a unit (x20)
#  of the player's army that holds SID_[e]FW_隠密[効果] is skipped (0x80DBAC), since its fader is now 1.0 while its body is hidden.
#  s0 (the alpha the original stores next) is kept in the frame.
SDB = [('L', 'SHD'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'str s0,[sp,#0x20]', 'mov x19,x20'] + army(10, 19) + \
       ['cbnz w10,{SDo}'] + _hdS(BSE_N, 1) + ['cbz w1,{SDo}', 'mov x0,x19', 'bl {HSN}', 'cbz w0,{SDo}',
        'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'b @0x80dbac',
        ('L', 'SDo'), 'ldr s0,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'ldr x0,[x19,#0x20]', 'b @0x80db8c']
# AEH clears the reveal even on skipped combat. No post-combat map effect.
AEB = [('L','AEH'),'stp x29,x30,[sp,#-0x20]!','stp x0,x1,[sp,#0x10]',
       'adrp x8,0x220d000','ldr x0,[x8,#0x168]','cbz x0,{AEo}','add x0,x0,#8',
       'ldrb w9,[x0]','cbz w9,{AEo}','bl @0x6ec380','adrp x9,%#x' % GP,
       'ldr x8,[x9,#%#x]' % (REV & 4095),'cmp x8,x0','b.ne {AEo}',
       'str xzr,[x9,#%#x]' % (REV & 4095),'strb wzr,[x9,#%#x]' % (SMK & 4095),
       ('L','AEo'),'ldp x0,x1,[sp,#0x10]','ldp x29,x30,[sp],#0x20','pacibsp','b @0x7641a4']
# Slot 0 only. Keep it hidden until Approach or Attack, then ramp the
# model alpha over 16 character updates. 1087000 checks the weak handle
# and 1087124 sets alpha on this same model. Never call the map fader here.
chk(0x1086afc,'bl #0x1089530')
chk(0x1087124,'bl #0x10a3380')
BCB = [('L','BCS'),'adrp x9,%#x' % GP,'ldr x10,[x9,#%#x]' % (REV & 4095),'cbz x10,{BCo}',
       'ldrb w10,[x9,#%#x]' % (SMK & 4095),'cbnz w10,{BCo}',
       'ldr x11,[x0,#8]','cbz x11,{BCo}','ldr w12,[x11,#0x60]','cbnz w12,{BCo}',
       'mov w10,#1','strb w10,[x9,#%#x]' % (SMK & 4095),('L','BCo'),'ret',
       ('L','BCA'),'stp x29,x30,[sp,#-0x10]!','bl {BCS}','ldp x29,x30,[sp],#0x10','pacibsp','b @0x107e084',
       ('L','BCT'),'stp x29,x30,[sp,#-0x10]!','bl {BCS}','ldp x29,x30,[sp],#0x10','pacibsp','b @0x107ecc4']
BFB = [('L','BFRAME'),'adrp x9,%#x' % GP,'ldr x10,[x9,#%#x]' % (REV & 4095),'cbz x10,{BFout}',
       'ldr w10,[x19,#0x60]','cbnz w10,{BFout}','ldrb w10,[x9,#%#x]' % (SMK & 4095),
       'cmp w10,#17','b.hs {BFout}','ldr x11,[x19,#0x328]','cbz x11,{BFout}',
       'ldp x12,x13,[x11,#0x50]','cbz x12,{BFout}','cbz x13,{BFout}',
       'ldr x12,[x12,#8]','cmn x12,#1','b.eq {BFout}',
       'ucvtf s0,w10,#4','cbz w10,{BFapply}',
       'add w10,w10,#1','strb w10,[x9,#%#x]' % (SMK & 4095),
       ('L','BFapply'),'stp x0,x30,[sp,#-0x10]!','mov x0,x13','mov w1,wzr','bl @0x10a3380',
       'ldp x0,x30,[sp],#0x10',('L','BFout'),'b @0x1089530']
HPB, SDB = [[x if not isinstance(x, str) else x.replace('{HSN}', '@%#x' % labelsN['HSN']) for x in B_] for B_ in (HPB, SDB)]
# UAH (2026-12-14, owner: "using fortuna's blessing to rewind turns make the unit visible to the player again (the effect still
#  there)"). Read (main.mem): UnitActor::UpdateAlpha 0x821240 runs while bit 3 of [unit+0x14] is set and puts the fader's value on the
#  body model at 0x82130C (0x10A3380(model [unit+0x108], s0 = s8, w1 0)); s8 is the fader's end value [unit+0xB8] once the fade is
#  done, else the eased value from [unit+0xB4] toward it. _phide keeps the player's hidden unit visible to its markers by putting the
#  fader at 1.0 and the body at 0 directly, so any later fade toward a value above 0 (the rewind's unit refresh is one; which call it
#  is was NOT traced) drew the body again. UAH at 0x821304 'fmov s0, s8': when the fade's end value is above 0 and the unit is of the
#  player's army, holds SID_[e]FW_隠密[効果] even when the combat reveal is armed, s0 = 0 (body stays hidden); else s8 as
#  before. Markers still read the fader. Other armies unchanged (their fader itself is at 0).
UAB = [('L', 'UAH'), 'stp x29,x30,[sp,#-0x20]!', 'str x0,[sp,#0x10]', 'mov x0,x19', 'bl {UAC}', 'mov w9,w0', 'ldr x0,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20',
       'fmov s0,s8', 'cbz w9,{UAo}', 'movi d0,#0', ('L', 'UAo'), 'b @0x821308',
       ('L', 'UAC')] + _P + ['mov x19,x0', 'mov w20,#0', 'ldr s0,[x19,#0xb8]', 'fcmp s0,#0.0', 'b.le {UCo}', 'ldr x8,[x19,#0x188]', 'cbz x8,{UCo}',
       'ldrb w8,[x19,#0x828]', 'cbz w8,{UCo}'] + army(22, 19) + [
       'cbnz w22,{UCo}'] + _hdS(BSE_N, 1) + ['cbz w1,{UCo}', 'mov x0,x19', 'bl {HSN}', 'and w20,w0,#1', ('L', 'UCo'), 'mov w0,w20'] + _E
UAB = [x if not isinstance(x, str) else x.replace('{HSN}', '@%#x' % labelsN['HSN']) for x in UAB]

def place_small(block):
    for cluster in _ZC0:
        g = fwsw.make_gaps2(gapasm)(0, 0)
        g.G = [a for a in cluster if not any(a <= x < a+4*_ZCAP0[a] for x in code0)]
        g.cap, g.i = _ZCAP0, 0
        try:
            names, words = g.assemble(far(block))
        except IndexError:
            continue
        assert not words.keys() & code0.keys()
        code0.update(words)
        labelsN.update(names)
        return
    raise ValueError(block[0])
# The primary cast uses the same Magic/Rod name as its AssetTable row.
# Write immutable NUL-terminated names into unused aligned padding. Select
# by the complete AID hash, so no roster or runtime table index is assumed.
from pathcmd3_common import SK as _SK, G as _game_data
from dump import cell as _cell
_assets = _SK(_game_data+'AssetTable.bin')
assert _assets.F[10][0] == '魔法'
_spell_names = {}
for _r in range(_assets.i['count']):
    _off = _assets.i['rows'] + _assets.t['rs'] * _r
    _cond = _cell(_assets.K,_off,_assets.F[0])
    if _cond and _cond[0] and str(_cond[0][0]).startswith('FWDW_'):
        _spell_names[_cond[0][0][5:]] = _cell(_assets.K,_off,_assets.F[10])
assert _spell_names['AID_トロン'] == 'Magic_Tron' and _spell_names['AID_リザイア'] == 'Rod_Lizaia'
_lookup = [('L','DWNAME')]
for _idx, (_aid,_spell) in enumerate(sorted(_spell_names.items())):
    _buf = _spell.encode()+bytes(1)
    _buf += bytes(-len(_buf)%4)
    _a = next(a for a in sorted(_ZCAP0,reverse=True) if 4*_ZCAP0[a]>=len(_buf)
              and all(a+k not in code0 for k in range(0,4*_ZCAP0[a],4)))
    for _k in range(0,len(_buf),4):
        code0[_a+_k] = int.from_bytes(_buf[_k:_k+4],'little')
    _lookup += mov64(9,fnv(_aid)) + ['cmp x0,x9','b.ne {DN%d}' % _idx,
                'adrp x0,%#x' % (_a & ~4095),'add x0,x0,#%#x' % (_a & 4095),'ret',('L','DN%d' % _idx)]
place_small(_lookup + ['mov x0,xzr','ret'])
_resolve = labelsH['DFresolve']
code0[_resolve] = b(_resolve,labelsN['DWNAME'],True)
place_small(BCB)
place_small(BFB)
# Direct Duel is a one-tile mark. Build the same TargetData and invoke the
# same visitor as 780D6C, independently of equipment or counter range.
# Preserve native iteration for all other commands and multi-tile units.
# Enter before the selector-type dispatch. The late 778950 call only covers
# 7 of 29 dispatch entries. Native 776880 already saved x19..x24 and LR.
place_small([('L','DuelTiles'),
    'sub sp,sp,#0x60','mov x19,x0','mov x21,x1',
    'ldr w8,[x0,#0x14]','cmp w8,#1','b.hi {DTnative}',
    'ldrh w22,[x0,#0x28]','and w22,w22,#0x7fff','cbz w22,{DTnative}'] + _hdS('SID_FW_決闘',1) + [
    'cmp w1,w22','b.ne {DTnative}','add x0,x19,#8','bl @0x6ec380','mov x20,x0',
    'mov w22,wzr','mov w23,wzr','cbz x20,{DTexit}',
    ('L','DTloop'),'ldp w2,w3,[x19,#0xc]','cmp w23,#2','b.hs {DTvert}',
    'cbnz w23,{DTright}','sub w2,w2,#1','b {DTtile}',
    ('L','DTright'),'add w2,w2,#1','b {DTtile}',
    ('L','DTvert'),'b.ne {DTdown}','sub w3,w3,#1','b {DTtile}',
    ('L','DTdown'),'add w3,w3,#1',
    ('L','DTtile'),'cmp w2,#32','b.hs {DTnext}','cmp w3,#32','b.hs {DTnext}',
    'stp w2,w3,[sp,#0x50]','mov w0,w2','mov w1,w3','bl @0x756a10','cbz w0,{DTnext}',
    'ldp w2,w3,[sp,#0x50]','mov x1,x19','add x0,sp,#0x40','bl @0x77f5b0',
    'ldrb w8,[sp,#0x45]','cbz w8,{DTnext}','add x0,sp,#0x45','bl @0x6ec380',
    'cbz x0,{DTnext}','mov x24,x0','bl @0x756b40','cbz w0,{DTnext}',
    'ldr x8,[x20,#0x1b8]','cbz x8,{DTnext}','ldrb w11,[x8,#0x10]',
    'ldr x8,[x24,#0x1b8]','cbz x8,{DTnext}','ldrb w12,[x8,#0x10]'] + hostile(11,12,'DTnext') + [
    'mov x0,x20','mov x1,x24','bl @0x6cb7b0','cbz w0,{DTnext}',
    'ldr x0,[x21,#0x20]','cbz x0,{DTexit}','ldr x8,[x0]','ldr x8,[x8,#0x30]',
    'add x1,sp,#0x40','blr x8','mov w22,#1',
    ('L','DTnext'),'add w23,w23,#1','cmp w23,#4','b.lo {DTloop}',
    ('L','DTexit'),'mov w21,w22','add sp,sp,#0x60','b @0x777948',
    ('L','DTnative'),'mov x0,x19','mov x1,x21','add sp,sp,#0x60',
    'ldrb w8,[x0,#0x18]','b @0x7768b4'])

# Reuse the game's packed stat evaluator (7A6970) with a private one-element
# stat deque on the stack. No writes to any participant's live snapshot.
def guard_top(reg, dst):
    return [f'ldr x8,[{reg},#0xa8]','cbz x8,{GBfallback}',f'ldr x9,[{reg},#0xa0]',
            'add x8,x8,x9',f'ldr x9,[{reg},#0x88]','cbz x9,{GBfallback}',
            'sub x8,x8,#1','lsr x10,x8,#4','and x8,x8,#0xf','ldr x9,[x9,x10,lsl #3]',
            'cbz x9,{GBfallback}','mov w10,#0xf4',f'umaddl {dst},w8,w10,x9']

place_small([('L','GBdamage')] + _P + [
    'sub sp,sp,#0xd0','mov x21,sp','add x8,sp,#0xb0','str x8,[sp,#0x88]',
    'add x8,sp,#0xc0','str x8,[sp,#0xb0]','mov x8,#1','stp xzr,x8,[sp,#0xa0]'] +
    guard_top('x19','x22') + guard_top('x27','x23') + [
    # 79F444 normal damage path. Preserve scripted attacks and fixed damage.
    'mov x0,x27','bl @0x7a1180','and w0,w0,#1','cbz w0,{GBfallback}',
    'mov x0,x27','bl @0x7a5290','stp x0,x1,[sp,#0xc0]',
    'mov x0,x21','bl @0x7a6970','mov w24,w0',
    'mov x0,x27','bl @0x7a4280','and w0,w0,#1','cbz w0,{GBphys}',
    'add x8,x22,#0xc0','ldrh w9,[x22,#0xf2]','ldrh w10,[x22,#0xe0]','b {GBdef}',
    ('L','GBphys'),'add x8,x22,#0xb0','ldrh w9,[x22,#0xf0]','ldrh w10,[x22,#0xde]',
    # Apply additive defense terms before the guard's two multipliers (79F8C8).
    ('L','GBdef'),'ldp x11,x12,[x8]','stp x11,x12,[sp,#0xc0]',
    'ldrh w11,[x8,#2]','add w9,w9,w10','add w9,w9,w11','strh w9,[sp,#0xc2]',
    'mov x0,x21','bl @0x7a6970','subs w24,w24,w0','csel w24,w24,wzr,gt',
    'ldp x8,x9,[x23]','stp x8,x9,[sp,#0xc0]','strh w24,[sp,#0xc0]',
    'mov x0,x21','b {GBeval}',('L','GBfallback'),'mov x0,x27',
    ('L','GBeval'),'bl @0x7a6970','add sp,sp,#0xd0'] + _E)


# Rewinds restore the live status list separately from the merged skills.
place_small([('L','DStatus'),'add x8,x0,#0x550',
    'ldp x8,x9,[x8,#0x20]','mov w0,wzr','cbz w1,{DSret}',
    ('L','DSloop'),'cmp x8,x9','b.hs {DSret}','ldr w10,[x8],#4',
    'and w10,w10,#0x7fff','cmp w10,w1','b.ne {DSloop}','mov w0,#1',('L','DSret'),'ret'])
# MapUnitCommandAttackMenu constructs both physical and spell rows here.
# Narrow the native enabled flag only. Keep the selected copy if still in
# its original slot, otherwise accept a unique match after inventory moves.
place_small([('L','DWLOCK'),'cbz w8,{DLstore}'] + _P + [
    'mov x19,x0','ldr x20,[x19,#0x58]','cbz x20,{DLyes}'] + _hdS(DWE_N,1) + [
    'cbz w1,{DLyes}','mov x0,x20','bl @%#x' % labelsN['DStatus'],'cbz w0,{DLyes}',
    # Don't let native consecutive attacks duplicate an arbitrary item.
    'mov x0,x20','bl @%#x' % labelsH['PairRead'],'mov w9,w0',
    'lsr w10,w9,#17','cbz w10,{DLno}','lsl w11,w9,#20','cbz w11,{DLno}',
    'ldr w11,[x19,#0x28]','cmp w11,#30','b.hs {DLno}','add x12,x20,#0x33c',
    'add x13,x12,x11,lsl #3',
    'ldrh w13,[x13]','cmp w13,w10','b.ne {DLno}',
    'ubfx w9,w9,#12,#5','cmp w11,w9','b.eq {DLyes}',
    'mov w14,wzr',('L','DLscan'),'cmp w14,w11','b.eq {DLnext}',
    'add x13,x12,x14,lsl #3','ldrh w13,[x13]','cmp w13,w10','b.eq {DLno}',
    ('L','DLnext'),'add w14,w14,#1','cmp w14,#30','b.lo {DLscan}',
    ('L','DLyes'),'mov w8,#1','b {DLout}',('L','DLno'),'mov w8,wzr',
    ('L','DLout'),'mov x0,x19'] + _E[:-1] + [
    ('L','DLstore'),'strb w8,[x0,#0x52]','b @0x165204c'])
# The attacker's result event used to call BSV again, putting BFRAME
# back at alpha zero with no further attack to start it during EXP.
# Preserve the fallback for commands that didn't enter RVS. Restore the
# body that _phide hid directly, even if the marker fader is already 1.
place_small([('L','BFIN'),'stp x19,x30,[sp,#-0x10]!','mov x19,x0',
    'adrp x9,%#x' % GP,'ldr x8,[x9,#%#x]' % (REV & 4095),
    'cmp x8,x19','b.eq {BFvisible}','bl @%#x' % labelsN['BSV'],
    'adrp x9,%#x' % GP,'ldr x8,[x9,#%#x]' % (REV & 4095),
    'cmp x8,x19','b.ne {BFdone}',('L','BFvisible'),
    'mov w8,#16','strb w8,[x9,#%#x]' % (SMK & 4095),
    'ldrsh w8,[x19,#0x1ec]','cmp w8,#0','b.le {BFdone}',
    # Restore the map fader only at results, including skipped combat.
    ] + _fade('xzr',19,None,0) + [
    'ldr x0,[x19,#0x108]','cbz x0,{BFdone}','mov w1,#1','fmov s0,#1.0','bl @0x10a3380',
    ('L','BFdone'),'ldp x19,x30,[sp],#0x10','ret'])
CF = ['bl @%#x' % labelsN['BFIN'] if x == 'bl {BFIN}' else x for x in CF]
# Construction has x19 = menu and x0 = item, before item+8 is populated.
# Draw checks use item+8. Keep normal item menus on their native paths.
assert GP + 0xd30 == SMK
place_small([('L','DWROW'),'adrp x9,%#x' % GP,'ldr x9,[x9,#0xd18]','cmp x9,x19','b.eq {DWVALID}','b @0x15f5640',
    ('L','DWDRAW'),'adrp x9,%#x' % GP,'ldr x9,[x9,#0xd18]','cbz x9,{Dnative}','ldr x10,[x0,#8]',
    'cmp x9,x10','b.eq {DWVALID}',('L','Dnative'),'pacibsp','b @0x15f4ff4',
    ('L','DWVALID'),'ldr x1,[x0,#0x58]','cbz x1,{Dno}','ldr w8,[x0,#0x28]','cmp w8,#30','b.hs {Dno}',
    'add x13,x1,x8,lsl #3','add x13,x13,#0x33c','ldrh w12,[x13]','cbz w12,{Dno}',
    'adrp x9,0x2209000','ldr x9,[x9,#0x9f8]','cbz x9,{Dno}','ldr x9,[x9,#0x40]','cbz x9,{Dno}',
    'ldr x14,[x9,x12,lsl #3]','cbz x14,{Dno}',*attack_item('x14','w15','Dno'),*_LEFT('x13','x14','Dno'),
    'adrp x8,%#x' % GP,'ldrb w10,[x8,#0xd25]','cmp w10,#2','b.ne {DfirstFits}','lsr w11,w12,#12','cbnz w11,{Dno}',
    'ldrh w11,[x8,#0xd2c]','cbz w11,{Dno}','cmp w11,w12','b.eq {Dno}',
    'sub w15,w15,#5','cmp w15,#1','b.ls {Dusable}',
    'ldr x14,[x9,x11,lsl #3]','cbz x14,{Dno}',*attack_magic('x14','w15','Dno'),
    ('L','DfirstFits'),'lsr w11,w12,#15','cbnz w11,{Dno}',('L','Dusable'),'mov x0,x13','b @0x6ea680',('L','Dno'),'mov w0,wzr','ret'])

for _B in ((PHB, STB, HPB, SDB, AEB) if DVLOG else (PHB, STB, HPB, SDB, AEB, UAB)):   # --dvlog (TEMPORARY): no UAB, for gap room   # 2026-12-13: PHX / GST + SBF each in the first window with room (outside C's 0xa00000-0x1000000 and C2's 0x1600000..)
    _B = far(_B)
    if LOGON or DVLOG: _B = _f(_B)
    codeP = None
    for _lo in (0x1000000, 0x1300000, 0xf00000, 0x1100000, 0x1200000, 0x1400000, 0x1500000, 0x800000, 0x900000, 0x700000, 0x600000):
        GAP = fwsw.make_gaps2(gapasm)(_lo, _lo + 0xff000); GAP.G = [g for g in GAP.G if not any(g <= x < g + 4 * GAP.cap[g] for x in code0)]
        try: labelsP, codeP = GAP.assemble(_B); break
        except IndexError: continue
    if codeP is None and DVLOG:   # TEMPORARY Eden-only log build: the rest of the page padding (see GA0)
        labelsP, codeP = GA0.assemble(_B)
    assert codeP is not None and not set(codeP) & set(code0); code0.update(codeP); labelsN.update(labelsP)
# DOwner checks availability for pair allocation. DPartner additionally
# requires hostility to the requesting unit. No distance limit after marking.
place_small([('L','DOwner'),'mov x1,xzr',('L','DPartner')]+_P+[
    'mov w20,w0','mov x23,x1','adrp x8,0x220a000','ldr x8,[x8,#0x350]',
    'cbz x8,{DOmiss}','ldr x8,[x8,#0x38]','cbz x8,{DOmiss}',
    'movz x9,#0x7be0','movk x9,#8,lsl #16','add x21,x8,x9','mov w22,#4',
    ('L','DOarmy'),'ldr x19,[x21]','add x21,x21,#0x18',
    ('L','DOunit'),'cbz x19,{DOnext}','ldr x8,[x19,#0x188]','cbz x8,{DOnext}',
    'ldrb w8,[x19,#0x828]','cbz w8,{DOskip}','ldrsh w8,[x19,#0x1ec]',
    'cmp w8,#0','b.le {DOskip}','mov x0,x19','mov w1,w20',
    'bl @%#x'%labelsN['DStatus'],'cbz w0,{DOskip}','cbz x23,{DOhit}',
    'ldr x8,[x19,#0x1b8]','cbz x8,{DOskip}','ldrb w11,[x8,#0x10]',
    'ldr x8,[x23,#0x1b8]','cbz x8,{DOskip}','ldrb w12,[x8,#0x10]']+hostile(11,12,'DOskip')+[
    ('L','DOhit'),'mov x0,x19','b {DOret}',('L','DOskip'),'ldr x19,[x19,#0x1b0]','b {DOunit}',
    ('L','DOnext'),'subs w22,w22,#1','b.ne {DOarmy}',('L','DOmiss'),'mov x0,xzr',('L','DOret')]+_E)
# Keep raw MINE for phase cleanup if a marker has lost its partner. All
# menu, targeting and grant paths skip orphan slots, including earlier ones.
place_small([('L','ActiveDuel')]+_P+['mov x19,x0',('L','RawCall'),'bl @0x8534f0',
    'mov w20,w0','mov w23,w0','mov x21,x1','mov x2,xzr','b {ADcheck}',
    ('L','ADnext'),'add w20,w20,#1','cmp w20,#16','b.hs {ADout}',
    'ldr w1,[x21,w20,uxtw #2]','mov x0,x19','bl @%#x'%labelsN['DStatus'],'cbz w0,{ADnext}',
    ('L','ADcheck'),'cmp w20,#16','b.hs {ADout}','eor w8,w20,#8',
    'ldr w0,[x21,w8,uxtw #2]','mov x1,x19','bl @%#x'%labelsN['DPartner'],'cbz x0,{ADnext}','mov x2,x0',
    ('L','ADout'),'mov w0,w20','mov x1,x21','mov w3,w23']+_E)
# x2 is the live partner or zero. Only phase cleanup needs the first
# orphan (w3) when there is no active slot left.
place_small([('L','PhaseDuel'),'stp x29,x30,[sp,#-0x10]!',
    'bl @%#x'%labelsN['ActiveDuel'],'cmp w0,#16','csel w0,w0,w3,lo',
    'ldp x29,x30,[sp],#0x10','ret'])
for _block in (C,C2):
    for _idx,_op in enumerate(_block):
        if _op=='bl {MINE}':
            _block[_idx]='bl @%#x'%labelsN['ActiveDuel']
        elif _op in ('bl {DStatus}','bl {DOwner}','bl {PhaseDuel}'):
            _block[_idx]='bl @%#x'%labelsN[_op[4:-1]]
print({k:hex(labelsN[k]) for k in ('DStatus','DOwner','ActiveDuel')})

# 22B3FD0..FEF used by an obsolete Dual Wield cache, now PID_D.
# Invalidate on each commit. Only consume for the matching proc and
# attacker at its actual item presentation step, after death processing.
assert REV+8 == 0x22b3fd0 and DWX == 0x22b3ff0
chk(0x7b97b0,'ldr x8, [x0, #0x5a40]')
chk(0x7b98a0,'bl #0x8b7e20')
chk(0x7b0a14,'str x21, [x8, #0x820]')
assert cover(0x7b97b0) is None
# Return handled before both the notice and direct transfer for non-player gear.
# Titanus swords and Golem axes carry Item.flags bit 2. Enemy Worm and
# Banshee are unflagged copies, unlike normal player attack magic.
place_small([('L','LootQueue'),'mov w0,#1',
    'ldrh w9,[x24,#0x48]','sub w9,w9,#0x100','cmp w9,#6','b.hi {LootReturn}',
    'ldrb w9,[x24,#0x150]','and w9,w9,#4','cbnz w9,{LootReturn}',
    'cmp w21,#505','b.eq {LootReturn}','cmp w21,#507','b.eq {LootReturn}',
    'mov w0,#0','adrp x9,0x2218000',
    'ldr x9,[x9,#0x820]','cbz x9,{LootReturn}',
    'ldr x10,[x9,#0xd8]','cmp x10,x19','b.ne {LootReturn}',
    'ldr x10,[x9,#0x3d0]','cmp x10,x22','b.ne {LootReturn}',
    'ldr x10,[x19,#0x1b8]','cbz x10,{LootReturn}','ldrb w10,[x10,#0x10]','cbnz w10,{LootReturn}',
    'adrp x10,0x22b3000','add x10,x10,#0xfd0','stp x9,x19,[x10]',
    'stp x22,x21,[x10,#0x10]','mov w0,#1',('L','LootReturn'),'ret'])
# Dispatch with the attacker as recipient (7B9880..7B98A8). This also
# covers a kill without a normal drop or native drop-side selector.
place_small([('L','LootNotice'),'adrp x9,0x22b3000','add x9,x9,#0xfd0',
    'ldp x10,x11,[x9]','cmp x10,x0','b.ne {LootOriginal}','str xzr,[x9]',
    'ldr x10,[x0,#0xd8]','cmp x10,x11','b.ne {LootOriginal}',
    'ldp x12,x13,[x9,#0x10]','ldr x10,[x0,#0x3d0]','cbz x10,{LootRecipient}',
    'cmp x10,x12','b.ne {LootOriginal}',('L','LootRecipient'),
    'ldrsh w10,[x11,#0x1ec]','cmp w10,#0','b.le {LootOriginal}'] + _P + [
    'mov x19,x0','mov x20,x11','mov w21,#0x5a38','add x21,x19,x21',
    'mov x10,#1','orr x10,x13,x10,lsl #32','str x10,[sp,#0x40]',
    'mov x0,x21','add x1,sp,#0x40','bl @0x8b75a0',
    'stp x20,xzr,[sp,#0x40]','stp xzr,xzr,[sp,#0x50]',
    'mov x0,x19','mov x1,x21','add x2,sp,#0x40','bl @0x8b7e20',
    'ldr x8,[x21]','str x8,[x21,#8]'] + _E + [
    ('L','LootOriginal'),'ldr x8,[x0,#0x5a40]','b @0x7b97b4'])
CF[CF.index('bl {LootStatus}')]='bl @%#x'%labelsN['DStatus']
CF[CF.index('bl {LootQueue}')]='bl @%#x'%labelsN['LootQueue']
print('LootQueue',hex(labelsN['LootQueue']),hex(labelsN['LootNotice']))
GAF = fwsw.make_gaps2(gapasm)(0x1600000, 0x1a00000); GAF.G = [g for g in GAF.G if not any(g <= x < g + 4 * GAF.cap[g] for x in code0)]; labelsF, codeF = GAF.assemble(CF); assert not set(codeF) & set(code0); code0.update(codeF)
C = [x if not isinstance(x, str) else _re0.sub(r'\{(FIND|FINDA|INV|RVS|RVP|FXP|GV|PHX|SBF|GST)\}', lambda m: '@%#x' % {**labelsF, **labelsN}[m.group(1)], x) for x in C]
C.insert(C.index(('L','CMs')), 'bl @%#x'%labelsF['LootCapture'])
print('LootCapture',hex(labelsF['LootCapture']),'BSV',hex(labelsN['BSV']),'RVS',hex(labelsF['RVS']))
C[C.index('bl {GBdamage}')] = 'bl @%#x' % labelsN['GBdamage']
print('GBdamage', hex(labelsN['GBdamage']))
if SLOG: C = far(C)   # 2026-12-13: with the --slog lines C spans more than 1 MB of gaps
GA = fwsw.make_gaps2(gapasm)(0xa00000 if SLOG else 0xb00000, 0x1000000)
if SLOG: GA.G = [g for g in GA.G if not any(g <= x < g + 4 * GA.cap[g] for x in code0)]
labels, code = GA.assemble(C); labels['FIND'] = labelsF['FIND']; assert not set(code) & set(code0); code.update(code0)
code[labelsN['RawCall']] = b(labelsN['RawCall'],labels['MINE'],True)
import re as _re
C2 = [x if not isinstance(x, str) else _re.sub(r'\{(TF|MINE|FIND|HAS|ADD)\}', lambda m: '@%#x' % labels[m.group(1)], x) for x in C2]
GA2 = fwsw.make_gaps2(gapasm)(0x1600000, 0x1a00000); GA2.G = [g for g in GA2.G if not any(g <= x < g + 4 * GA2.cap[g] for x in list(codeF) + list(code0))]; labels2, code2 = GA2.assemble(C2)
assert not set(code) & set(code2); code.update(code2); labels['TFA'] = labels2['TFA']; labels['DS'] = labels2['DS']; labels['DE'] = labels2['DE']
GAV = fwsw.make_gaps2(gapasm)(0x1900000, 0x1a00000); GAV.G = [g for g in GAV.G if not any(g <= x < g + 4 * GAV.cap[g] for x in code)]
labelsV, codeV = GAV.assemble(far(NEWV)); assert not set(code) & set(codeV); code.update(codeV); labelsN['DVS'] = labelsV['DVS']
# DWP (2026-12-14, owner: "Dual wield - how exactly it is triggered? I press dual wield, there should be a popup to select to equip a
#  weapon and another to select a tome"). Read in main.mem: the unit menu's skill commands are SkillMenuItem (vtable 0x2090960); its
#  A press (0x15F1C30) ends in 0x15F1F00, which sets the map sequence's next label [[0x220F890]+0x98] = 0x17 (the skill confirm).
#  The 持有物品 command (0x1A32C60) sets label 0x11, whose step 0x1A33FA0 opens MapUnitCommandItemMenu (0x15F4360; OnBuild 0x15F3B40:
#  the 6 belongings slots 0..5 as ItemMenuItem, then 0x15AEBA0 lists slots 6..29 by group, flag word [sp+0x1C]: 1 = all, 0 = none,
#  2 = attack magic only). ItemMenuItem (vtable 0x2091E38; +0x28 slot, +0x58 unit, +0x60 enabled, +8 its menu) A press 0x15F4CE0.
#  0x6DAA00(unit, slot) = equip (returns 1 if equipped), 0x6EA680(entry, unit) = the unit can use the item.
#  - DWQ (0x1A33744, below): the 双持 command -> DWB = 1 and label 0x11 (the item menu) instead of the skill confirm.
#  - DWB0 (0x15F3B68): an item menu being built takes DWB (DWMM = that menu, DWMO = its mode; no request -> DWMM = 0).
#  Both menus show belongings and attack magic. DWROW sets the enabled
#  flag at construction and DWA rechecks the same rules on selection.
#  Nothing unit-, class- or map-specific. Cancel (B) leaves the menus as the game does; the next item menu build clears DWMM.
# 2026-12-14: DWB / DWMO moved off 0x22b3d20 (shield_scene_code.py's HGC word); DWK = the 双持 item's +0x54 word.
DWMM = 0x22b3d18; DWB = 0x22b3d24; DWMO = 0x22b3d25; DWK = 0x22b3d28
assert DWF < DWMM and DWMM + 8 <= 0x22b3d20 and 0x22b3d24 <= DWB and DWK + 4 <= SMK and DWMM & ~0xfff == GP
_g = lambda r: 'adrp %s,%#x' % (r, GP)
_LG = lambda t, a, b_, c, d: (['mov w9,#%#x' % t, 'mov x10,%s' % a, 'mov x11,%s' % b_, 'mov x12,%s' % c, 'mov x13,%s' % d, 'bl @%#x' % labels0['LOG']] if DWLOG else [])
NEWW = []
# DWQ (0x1A33744): the command's item is the class whose A press is 0x1A336A0 (Eden probe: 双持 entered only that one of the
#  game's label-setting A presses); it stores label = vfunc +0x280() at 0x1A33750; +0x54 = skill index (15 bits, skill_limit masks
#  0x1A33784). For SID_FW_双持: DWB = 1 and label 0x11 (the item menu); any other skill keeps its label.
NEWW += [('L', 'DWQ')] + _P + ['mov w22,w0', 'ldr w20,[x19,#0x54]', 'and w20,w20,#0x7fff'] + _LG(0x50, 'x20', 'x30', 'x22', 'x19') + _hdS('SID_FW_双持', 1) + [
        'cbz w1,{DSs}', 'cmp w20,w1', 'b.ne {DSs}', _g('x9'), 'mov w10,#1', 'strb w10,[x9,#%#x]' % (DWB & 0xfff), 'mov w22,#0x11',
        'ldr w10,[x19,#0x54]', 'str w10,[x9,#%#x]' % (DWK & 0xfff),
        ('L', 'DSs'), 'adrp x8,0x220f000', 'ldr x8,[x8,#0x890]', 'cbz x8,{DSo}', 'str w22,[x8,#0x98]', ('L', 'DSo'),
        'ldp x23,x24,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'b @0x1a33754']
NEWW += [('L', 'DWB0'), 'stp x29,x30,[sp,#-0x10]!', 'mov x29,sp', 'bl @0x15f39c0', _g('x9'), 'ldrb w10,[x9,#%#x]' % (DWB & 0xfff),
         'strb wzr,[x9,#%#x]' % (DWB & 0xfff), 'strb w10,[x9,#%#x]' % (DWMO & 0xfff), 'mov x11,#0', 'cbz w10,{D0s}', 'mov x11,x19',
         ('L', 'D0s'), 'str x11,[x9,#%#x]' % (DWMM & 0xfff)] + _LG(0x42, 'x11', 'x19', 'x0', 'xzr') + [ 'ldp x29,x30,[sp],#0x10', 'ret']
NEWW += [('L', 'DWB2'), 'mov w10,w23', _g('x11'), 'ldr x12,[x11,#%#x]' % (DWMM & 0xfff), 'cmp x12,x19', 'b.ne {D2s}',
         'mov w10,#2', ('L', 'D2s'), 'str w10,[sp,#0x1c]', 'b @0x15f3ef8']
NEWW += [('L', 'DWA'), _g('x9'), 'ldr x10,[x9,#%#x]' % (DWMM & 0xfff), 'cbz x10,{DAo}', 'ldr x11,[x0,#8]', 'cmp x10,x11', 'b.ne {DAo}',
         'ldrb w8,[x0,#0x60]', 'cmp w8,#1', 'b.ne {DAb}'] + _P + ['mov x19,x0', 'ldrb w20,[x9,#%#x]' % (DWMO & 0xfff), 'ldrsw x21,[x19,#0x28]',
         'ldr x22,[x19,#0x58]'] + _LG(0x41, 'x20', 'x21', 'x22', 'x19') + [ 'cbz x22,{DAf}', 'cmp w21,#30', 'b.hs {DAf}',
         'mov x0,x19','bl @%#x' % labelsN['DWVALID'],'cbz w0,{DAf}','cmp w20,#1', 'b.ne {DAt}',
         'add x8,x22,#0x33c', 'add x8,x8,x21,lsl #3', 'ldrb w8,[x8,#3]', 'and w8,w8,#1', 'cbnz w8,{DAk}',
         'mov x0,x22', 'mov w1,w21', 'bl @0x6daa00', 'and w0,w0,#1', 'cbz w0,{DAf}', ('L', 'DAk'), _g('x9'),
         'add x8,x22,x21,lsl #3','ldrh w8,[x8,#0x33c]','strh w8,[x9,#0xd2c]','strb w21,[x9,#0xd2e]', 'mov w10,#2', 'strb w10,[x9,#%#x]' % (DWB & 0xfff), 'mov w21,#0x11', 'b {DAs}',
         ('L', 'DAt'), 'mov x0,x22', 'mov x1,x21', 'bl {DWT}', 'cbz w0,{DAf}',
         # the item menu reused the action ([0x220D148] +8): set it up again for 双持 as its press did (vtable +0x268 = 0x1A33970
         #  on a stand-in item: DirectSkillMenuItem vtable, +0x54 = DWK; +0x238 / +0x260 / K read nothing else)
         'sub sp,sp,#0x60', 'adrp x8,0x2168000', 'add x8,x8,#0xce0', 'str x8,[sp]', _g('x9'), 'ldr w10,[x9,#%#x]' % (DWK & 0xfff),
         'str w10,[sp,#0x54]', 'adrp x8,0x220d000', 'ldr x1,[x8,#0x148]', 'cbz x1,{DAy}', 'add x1,x1,#8', 'mov x0,sp', 'bl @0x1a33970',
         ('L', 'DAy'), 'add sp,sp,#0x60',
         ('L', 'DAz'), _g('x9'), 'str xzr,[x9,#%#x]' % (DWMM & 0xfff), 'mov w21,#0x17',
         ('L', 'DAs'), 'adrp x8,0x220f000', 'ldr x8,[x8,#0x890]', 'cbz x8,{DAr}', 'str w21,[x8,#0x98]', ('L', 'DAr'), 'mov w0,#2'] + _E + [
         ('L', 'DAf'), 'mov w0,#1'] + _E + [('L', 'DAb'), 'mov w0,#1', 'ret',
         ('L', 'DAo'), 'ldrb w8,[x0,#0x60]', 'b @0x15f4ce4']
# PID_D bits 0..11 secondary IID, 12..16 original primary slot, 17..31 primary IID.
# Commit together after pick two. A cancelled menu must not replace an existing pair.
NEWW += [('L','DWT'),'stp x19,x30,[sp,#-0x10]!','add x19,x0,x1,lsl #3',
         'ldrh w19,[x19,#0x33c]','mov w1,#68','bl @%#x' % labelsH['STATE'],
         'cbz x0,{DTdone}','adrp x9,%#x' % GP,'ldrh w10,[x9,#0xd2c]','ldrb w9,[x9,#0xd2e]',
         'orr w19,w19,w9,lsl #12','orr w19,w19,w10,lsl #17','bl @%#x' % labelsH['PairSave'],'mov w0,#1',('L','DTdone'),
         'ldp x19,x30,[sp],#0x10','ret']
# Placed piece by piece in the zero padding between functions below 0x600000 (gaps_free.json, which the other lists use, starts at
#  0x600000 and is nearly used up): runs of >= 5 zero words right after a ret / retab / b / br, not in the IPS; each piece in one
#  run of gaps less than 0xF0000 apart, so far()'s skip branches stay in range.
import numpy as _np
_U = gapasm.used(); _w = _np.frombuffer(bytes(mem[:0x600000]), dtype='<u4'); _z = _np.diff(_np.concatenate([[0], (_w == 0).astype(_np.int8), [0]]))
_ZCAP = {}
for _s0, _e0 in zip(_np.nonzero(_z == 1)[0], _np.nonzero(_z == -1)[0]):
    _a0, _l0 = int(_s0) * 4, int(_e0 - _s0)
    if _a0 < 0x100000 or _l0 < 5: continue
    _pv = next(md.disasm(bytes(mem[_a0 - 4:_a0]), _a0 - 4), None)
    if _pv is None or _pv.mnemonic not in ('ret', 'retab', 'b', 'br') or any((_a0 + k_) in _U for k_ in range(4 * _l0)): continue
    _ZCAP[_a0] = _l0
_ZC = [[]]
for g in sorted(_ZCAP):
    if _ZC[-1] and g - _ZC[-1][-1] >= 0xf0000: _ZC.append([])
    _ZC[-1].append(g)
_DWP = {}
for _nm in ('DWQ', 'DWB0', 'DWB2', 'DWT', 'DWA'):
    _k = [n_ for n_, it in enumerate(NEWW) if it == ('L', _nm)][0]
    _e = min([n_ for n_, it in enumerate(NEWW) if isinstance(it, tuple) and it[1] in ('DWQ', 'DWB0', 'DWB2', 'DWT', 'DWA') and n_ > _k] + [len(NEWW)])
    _piece = [x if not isinstance(x, str) else x.replace('{DWT}', '@%#x' % labelsN['DWT']) if 'DWT' in labelsN else x for x in far(NEWW[_k:_e])]; _ok = None
    for _c in _ZC:
        GAW = fwsw.make_gaps2(gapasm)(0, 0); GAW.G = [g for g in _c if not any(g <= x < g + 4 * _ZCAP[g] for x in code)]; GAW.cap = _ZCAP; GAW.i = 0
        try: _ok = GAW.assemble(_piece); break
        except (IndexError, AssertionError): continue
    assert _ok is not None, (_nm, len(_piece))
    labelsW, codeW = _ok; assert not set(code) & set(codeW); code.update(codeW); labelsN[_nm] = labelsW[_nm]; _DWP[_nm] = hex(labelsW[_nm])
dpi_metadata.update({k:labelsN[k] for k in ('DWT','DWVALID','DFH','DWNAME')})
print('DWP', _DWP, file=sys.stderr)
GMB = far([x if not isinstance(x, str) else x.replace('{SMX}', '@%#x' % labels['SM']) for x in GMB]); _ok = None   # 2026-12-15 GM, in the zero padding as the DW pieces
for _c in _ZC:
    GAW = fwsw.make_gaps2(gapasm)(0, 0); GAW.G = [g for g in _c if not any(g <= x < g + 4 * _ZCAP[g] for x in code)]; GAW.cap = _ZCAP; GAW.i = 0
    try: _ok = GAW.assemble(GMB); break
    except (IndexError, AssertionError): continue
assert _ok is not None, len(GMB)
labelsM, codeM = _ok; assert not set(code) & set(codeM); code.update(codeM); labels['GM'] = labelsM['GM']; print('GM', hex(labels['GM']), file=sys.stderr)
DCB = far(_f(DCB) if LOGON or DWLOG else DCB); _ok = None   # 2026-12-15 DWC, in the zero padding as GM
for _c in _ZC:
    GAW = fwsw.make_gaps2(gapasm)(0, 0); GAW.G = [g for g in _c if not any(g <= x < g + 4 * _ZCAP[g] for x in code)]; GAW.cap = _ZCAP; GAW.i = 0
    try: _ok = GAW.assemble(DCB); break
    except (IndexError, AssertionError): continue
assert _ok is not None, len(DCB)
labelsC, codeC = _ok; assert not set(code) & set(codeC); code.update(codeC); labelsN['DWC'] = labelsC['DWC']; labelsN['DWM'] = labelsC['DWM']; print('DWC', hex(labelsN['DWC']), file=sys.stderr)
chk(0x763ef8, 'bl #0x6caf30')
chk(0x7975b4, 'ldr x0, [x27, #0x40]'); chk(0x7975b8, 'ldr x23, [sp, #0x60]'); chk(0x797558, 'ldr x23, [sp, #0x60]'); chk(0x7973ec, 'b #0x7975b4'); chk(0x797550, 'b.ge #0x7975b4'); chk(0x797554, 'tbnz w0, #0, #0x7975b4'); chk(0x7973e0, 'ldr x28, [sp, #0x10]'); chk(0x797548, 'ldr x28, [sp, #0x10]')
for a in (0x77f66c, 0x121fe88, 0x6e0dc0, 0x6cc240, 0x794a84, 0x7974c8, 0x7975b4, 0x79ab20, 0x7b960c, 0x797224, 0x763ef8): assert cover(a) is None, hex(a)
chk(0x79a808, 'bl #0x6d09c0'); chk(0x79a7f8, 'cbz x0, #0x79a810'); assert cover(0x79a808) is None
code[0x7b97b0] = b(0x7b97b0,labelsN['LootNotice'],False)
code[0x79a808] = b(0x79a808, labelsF['ATK'], True)
chk(0x6cc240, 'ldr x9, [x0, #0x6f8]'); chk(0x729210, 'cmp w9, #1'); chk(0x729214, 'b.eq #0x72923c')
assert cover(0x729210) is None
code[0x729210] = b(0x729210, labelsN['PSS'], False)   # 2026-12-13 Backstab / Soar fades
chk(0x775e1c, 'cbz x20, #0x775f28'); chk(0x775f00, 'adrp x8, #0x220a000'); assert cover(0x775e1c) is None
code[0x775e1c] = b(0x775e1c, labelsN['DTH'], False)
chk(0x7634b4, 'adrp x19, #0x220d000'); chk(0x76351c, 'ldp x20, x19, [sp, #0x20]'); chk(0x763520, 'ldp x29, x30, [sp, #0x10]')
assert cover(0x7634b4) is None and cover(0x76351c) is None
chk(0x820500, 'pacibsp'); assert cover(0x820500) is None
chk(0x6c9890, 'fmov s0, s8'); chk(0x6c9894, 'mov x0, x19')
chk(0x6c9898, 'bl #0x820500'); assert cover(0x6c9898) is None
code[0x6c9898] = b(0x6c9898, labelsN['SHW'], True)
chk(0xf9d9e0, 'mov w0, #0xc'); chk(0xf9d9e4, 'bl #0x827ac0'); chk(0xf9d9d8, 'fmov s9, s1'); assert cover(0xf9d9e0) is None
code[0xf9d9e0] = b(0xf9d9e0, labelsN['HPR'], False)   # 2026-12-14 Backstab: the player's hidden unit keeps its map HP model
chk(0x80db88, 'ldr x0, [x19, #0x20]'); chk(0x80db84, 'b.le #0x80dbac'); assert cover(0x80db88) is None
code[0x80db88] = b(0x80db88, labelsN['SHD'], False)   # 2026-12-14 Backstab: no ground shadow for the player's hidden unit
chk(0x7641a0, 'pacibsp'); chk(0x7641a4, 'sub sp, sp, #0xc0'); assert cover(0x7641a0) is None
code[0x7641a0] = b(0x7641a0, labelsN['AEH'], False)   # Backstab cleanup only
chk(0x107e080, 'pacibsp'); chk(0x107e084, 'sub sp, sp, #0x80'); chk(0x107ecc0, 'pacibsp'); chk(0x107ecc4, 'sub sp, sp, #0xb0')
chk(0x10f7e68, 'adrp x1, #0x1b33000'); chk(0x10f7e7c, 'bl #0x10ac180'); assert mem[0x1b3379f:0x1b3379f + 17] == b'Btl_Charge_Smoke\0'
assert struct.unpack_from('<Q', mem, 0x20433f0 + 0x10 + 5 * 8)[0] == 0x107e080 and struct.unpack_from('<Q', mem, 0x2043440 + 0x10 + 5 * 8)[0] == 0x107ecc0
assert cover(0x107e080) is None and cover(0x107ecc0) is None
chk(0x821304, 'fmov s0, s8'); chk(0x821308, 'mov w1, wzr'); chk(0x82130c, 'bl #0x10a3380'); chk(0x8212a8, 'ldr s8, [x19, #0xb8]'); assert cover(0x821304) is None
if not DVLOG: code[0x821304] = b(0x821304, labelsN['UAH'], False)   # 2026-12-14 Backstab: the player's hidden body stays hidden through any fade-in (rewind)
if DVLOG:   # TEMPORARY Eden-only log build: FWG = map gesture 0x7BAE60(seq, unit x10, skill index x11); FWS = 0x7AE860(sound name: x10 ptr, x11 first 4 bytes, x12 unit)
    chk(0x7bae60, 'pacibsp'); chk(0x7bae64, 'stp x29, x30, [sp, #-0x30]!'); chk(0x7ae860, 'cbz x1, #0x7ae998'); chk(0x7ae864, 'pacibsp')
    _DL = [('L', 'DLG'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x1', 'ldr w11,[x2]', 'mov x12,#0', 'mov x13,#0', 'mov w9,#0x47', 'bl @%#x' % labels0['LOG'],
           'ldp x29,x30,[sp],#0x10', 'pacibsp', 'b @0x7bae64',
           ('L', 'DLS'), 'stp x29,x30,[sp,#-0x10]!', 'mov x10,x1', 'mov x11,#0', 'cbz x1,{DLs1}', 'ldr w11,[x1]', ('L', 'DLs1'), 'mov x12,x2', 'mov x13,#0', 'mov w9,#0x53',
           'bl @%#x' % labels0['LOG'], 'ldp x29,x30,[sp],#0x10', 'cbnz x1,{DLs2}', 'b @0x7ae998', ('L', 'DLs2'), 'b @0x7ae864']
    _lD, _cD = GA0.assemble(_DL); assert not set(_cD) & set(code); code.update(_cD)
    code[0x7bae60] = b(0x7bae60, _lD['DLG'], False); code[0x7ae860] = b(0x7ae860, _lD['DLS'], False)
code[0x107e080] = b(0x107e080, labelsN['BCA'], False); code[0x107ecc0] = b(0x107ecc0, labelsN['BCT'], False)   # Start reveal once
assert cover(0x1086afc) is None
code[0x1086afc] = b(0x1086afc, labelsN['BFRAME'], True)
code[0x7634b4] = b(0x7634b4, labelsN['SQ1'], False); code[0x76351c] = b(0x76351c, labelsN['SQ2'], False)   # 2026-12-13 Soar parent
chk(0x79770c, 'bl #0x7a6970'); chk(0x797970, 'ldr x8, [x27, #0x38]'); assert cover(0x79770c) is None and cover(0x797970) is None
code[0x79770c] = b(0x79770c, labelsN['DWD'], True)   # 2026-12-13 Dual Wield: the 2nd / 4th strike uses the follow-up item
code[0x797970] = b(0x797970, labelsN['DWI'], True)   # 2026-12-13 Dual Wield: that strike's log entry names the follow-up
chk(0x797928, 'bl #0x7a06a0'); assert cover(0x797928) is None
code[0x797928] = b(0x797928, labelsN['DWS'], True)   # 2026-12-13 Dual Wield: the follow-up does not spend the first item
chk(0x107ece4, 'ldr x20, [x0, #0x18]'); chk(0x107ece8, 'ldr x26, [x0, #8]'); assert cover(0x107ece4) is None
code[0x107ece4] = b(0x107ece4, labelsN['DWC'], False)   # 2026-12-14 Dual Wield: the magic strike plays the tome cast (AttackM2)
chk(0x107e0bc, 'bl #0x10af320'); assert cover(0x107e0bc) is None
code[0x107e0bc] = b(0x107e0bc, labelsN['DWM'], True)   # 2026-12-15 Dual Wield: the strike's cached spell / mode follow the strike (DWM)
chk(0x10ef800, 'tbnz w8, #7, #0x10ef850'); assert cover(0x10ef800) is None
code[0x10ef800] = b(0x10ef800, labelsN['DVS'], False)   # 2026-12-14 Duel: the "Strategy" shout plays during the command's combat
chk(0x15f3b68, 'bl #0x15f39c0'); chk(0x15f3bd8, 'adrp x24, #0x2169000')
chk(0x15f3ef4, 'str w23, [sp, #0x1c]'); chk(0x15f4ce0, 'ldrb w8, [x0, #0x60]'); chk(0x15f3ed8, 'ldur x0, [x29, #-8]')
for a_ in (0x15f3b68, 0x15f3bd8, 0x15f3ef4, 0x15f4ce0): assert cover(a_) is None, hex(a_)
chk(0x1a33744, 'adrp x8, #0x220f000'); chk(0x1a33750, 'str w0, [x8, #0x98]'); chk(0x1a33754, 'ldr w8, [x19, #0x28]'); assert cover(0x1a33744) is None
code[0x1a33744] = b(0x1a33744, labelsN['DWQ'], False)   # 2026-12-14 Dual Wield: the command opens the first item menu
code[0x15f3b68] = b(0x15f3b68, labelsN['DWB0'], True)
for site in (0x15f3c68,0x15f3cc8,0x15f3d38,0x15f3da4,0x15f3e10,0x15f3e7c,0x15f8254,0x15f8714):
    chk(site,'bl #0x15f5640')
    assert cover(site) is None
    code[site] = b(site,labelsN['DWROW'],True)
chk(0x7768b0,'ldrb w8, [x0, #0x18]')
assert cover(0x7768b0) is None
code[0x7768b0] = b(0x7768b0,labelsN['DuelTiles'],False)
chk(0x1652048,'strb w8, [x0, #0x52]')
assert cover(0x1652048) is None
code[0x1652048] = b(0x1652048,labelsN['DWLOCK'],False)
chk(0x15f4ff0,'pacibsp')
assert cover(0x15f4ff0) is None
code[0x15f4ff0] = b(0x15f4ff0,labelsN['DWDRAW'],False)
code[0x15f3ef4] = b(0x15f3ef4, labelsN['DWB2'], False)
code[0x15f4ce0] = b(0x15f4ce0, labelsN['DWA'], False)   # 2026-12-14 Dual Wield: first pick -> second pick -> skill confirm
for a_ in (0x79aae8, 0x79aaf4, 0x79ab00, 0x79ab0c):
    chk(a_, 'bl #0x7a2950'); assert cover(a_) is None
    code[a_] = b(a_, labelsN['DWU'], True)            # 2026-12-13 Dual Wield: follow-up uses after the real fight
code[0x797224] = b(0x797224, labels['DS'], False)
code[0x763ef8] = b(0x763ef8, labels['CG'], True)
code[0x77f66c] = b(0x77f66c, labels['TF'], True)
for a in MENUSITES + (0x1a33b88,): assert cover(a) is None, hex(a)
for a in MENUSITES: code[a] = b(a, labels['TF'], True)
code[0x1a33b88] = b(0x1a33b88, labels['DE'], True)
for a in AISITES: assert cover(a) is None, hex(a); code[a] = b(a, labels['TFA'], True)
code[0x6e0dc0] = b(0x6e0dc0, labels['PH'], False); code[0x6cc240] = b(0x6cc240, labels['GR'], False)
code[0x794a84] = b(0x794a84, labels['SBH'], False); code[0x7974c8] = b(0x7974c8, labels['GH'], False); code[0x7975b4] = b(0x7975b4, labels['GM'], False); code[0x7b960c] = b(0x7b960c, labels['DH'], False); code[0x79ab20] = b(0x79ab20, labels['CM'], True); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); publish(BP, cur, RECS, WR, new, dpi=dpi_metadata)
print({k: hex(labels[k]) for k in ('TF', 'PH', 'DP', 'GR', 'FIND', 'MINE', 'HC', 'GS', 'SB', 'GH', 'CM', 'DH')}, 'words', len(code))
