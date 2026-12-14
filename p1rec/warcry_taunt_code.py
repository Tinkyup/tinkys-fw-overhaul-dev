"""Owner 2026-12-10 (War Cry, Axe path): "foes will prioritize attacking unit" (taunt) and "limit it so only one war cry can be
used per turn (if multiple units with that command are deployed)". Data rows from war_cry.py: debuff SID_[e]FW_鬨の声[効果]
(配置確率 0xF8 = this hook's trigger), markers SID_[e]FW_鬨の声[挑発] (taunt, on the user) and SID_[e]FW_鬨の声[済] (used this
turn, on every unit of the user's army; the command row's 無効スキル switches War Cry off for a unit holding it), all 周期 09
寿命 1 (gone at the next player phase start; see war_cry.py).
Traced (main.mem, read only):
  - Enemy attack planning: 0x121FD20 (game::AIThink::GetAttackResult, named by its lambda's typeinfo
    "ZN4game7AIThink15GetAttackResultEPNS0_11AttackParamEPNS0_12AttackResultEE3$_0", vtable 0x2056310 built at 0x121FD74)
    walks every hostile unit of every army (head [[0x220A350]+0x38 + army*0x18 + 0x87BE0], next +0x1B0) and every attack
    square; the lambda 0x1222A50 simulates (0x12204E0) and asks 0x12222D0(x0 = attacker = [param+0x18], x1 = best result
    ([x1] = best target), x2 = candidate param ([x2+8] = candidate target), x3 = candidate result) whether the candidate
    is better; 1 -> it becomes the best. With no best yet 0x12222D0 returns 1 at once.
  - Grants: 0x6CC220(unit, &skill) adds a status to a map unit (combat-log loop 0x79A6C0 for statuses with a 周期; see
    spread_status_code.py, which owns the 0x6CC220 entry hook). The current action record is the global [0x220D168]
    (GOT 0x216B010 points at it): +8 the acting unit's handle (0x6EC380(record+8) -> unit; the self-grant state 0x7634A0
    grants the action skill [record+0x38] to that unit), +0x38 the action's skill.
Patches:
  A: 0x6CC234 'ldrh w8, [x1]' (after the prologue, so spread_status_code.py's entry hook stays as it is) -> b HKA. If the
     skill's 配置確率 is 0xF8 (the War Cry debuff only): actor = unit of [0x220D168]+8; only if it exists, has a person and
     is of another army than the unit receiving the debuff: 0x6CC220(actor, taunt marker) and 0x6CC220(u, used marker) for
     every unit u with a person in the actor's army. Then the original 'ldrh w8, [x1]' and back to 0x6CC238.
  B: 0x12222D0 'ldr x8, [x1]' -> b HKB. No best yet -> return 1 (as the game). If the attacker has the War Cry debuff and
     exactly one of best / candidate has the taunt marker -> return 1 when it is the candidate, else 0. Otherwise the game's
     own comparison runs (original instruction, back to 0x12222D4).
Skill handles by name: 0x849560 (FNV-1a 64 of the name) and list check 0x8534F0(unit+0x6D0, &skill), as riposte_combat_idle_code.py.
Limits (not verified in game): with two War Cries in one turn (now blocked for one army) a debuffed foe would prefer any
marked unit. Whether the action record at [0x220D168] is still War Cry's when its combat log grants the debuff is assumed
from the self-grant state, not traced through the combat path. The AI may still pick no attack at all (move AI decides
where it goes first); this only changes which target wins among the ones it can attack.
Owner 2026-12-10 (Blacksmith "Repair": "restore 10 to an adjacent unit's equipped weapon's durability (does not work on
magic)"; "go for it"). The same grant hook (0x6CC234 is this script's) also handles the Repair marker SID_[e]FW_修理[効果]
(配置確率 0xF9, data from repair.py). Traced (main.mem, read only):
  - Unit inventory: unit+0x33C, 8-byte entries: u16 item index, +2 u8 uses spent, +3 flags (bit0 equipped, bit3 broken:
    stats from the item are halved, 0x6E0474), +4 low nibble = uses multiplier. Max uses = Item.bin 耐久 (+0x57) x nibble,
    0 = no durability. SetEnduranceItem 0x119BB00: spent = clamp(max - n); broken = spent >= max, never for 種類 5/6
    (tomes, staves). Uses go up by 1 per use (0x764D28, same layout).
  - Equipped weapon: 0x6C6CC0 copies the first inventory entry with bit0 set and Item 種類 < 8 (30 entries) to unit+0x7A0
    (or [unit+0x8A0]+0x10 when that is set); stat code (0x6E0458) and the terrain forecast (0x850C80) read that copy.
  R: on a 0xF9 grant, unit with a person, [unit+0x8A0] empty, marker not yet on the unit (0x8534F0; so a second grant in the
     same turn does nothing): the entry the game would pick as equipped weapon; not 種類 5/6 (magic), max > 0 ->
     spent = max(spent - 10, 0), broken bit = spent >= max, and the unit+0x7A0 copy is refreshed when it is that item.
Area (2026-12-12, measured in Eden with warcry_taunt_log.py: two runs, 2 and 4 foes inside the range, each time ONE combat-log
entry 0x0E and one 0xF8 grant, to the selected foe only): on the first 0xF8 grant of a War Cry (actor does not hold the taunt
marker yet; the marker is given before the loop, so the nested grants below skip all of this) every unit of an army hostile to
the actor (as shield_facing_code.py: other army, 0 and 3 not hostile to each other) that has a person, is on the map (X / Z
+0x248 / +0x249 >= 0, 0x756B40) and stands within RANGE tiles of the actor (|dx| + |dz|, RANGE = the command's 範囲遠, asserted 2)
gets the same skill word through 0x6CC220. The receiver itself is left to the game. These direct grants do not pass the
combat log's checks (0x79A8A4: 種類 7 on a side with [side+0x7c] bit 0), so ailment immunity is not looked at for them.
Previous version: warcry_taunt_code.before_area.py.
Pray / Aim (2026-12-12; owner's three new path commands, rows from pray.py / aim.py): the same grant hook handles two more
markers. P (0xFD, the hidden marker Pray gives its user): every unit of the receiver's army or of the army friendly to it (0 and
3) that has a person, is on the map and stands within 2 tiles (|dx| + |dz|) gets SID_[e]FW_祈り[効果] through 0x6CC220; the
receiver itself does not. M (0xFC, the hidden marker Aim gives its user before its status): the receiver also gets one rider: roll = system counter (mrs cntpct_el0,
xor-mixed, low 16 bits) modulo 100; < 25 SID_[e]FW_狙い[特効], < 75 SID_[e]FW_狙い[足止], else SID_[e]FW_狙い[鈍足]. Not the game's
own random number (not traced), so it does not follow the game's seed. Previous version: warcry_taunt_code.before_prayaim.py.
Energize (2026-12-14; owner: "transfer unit's own equipped magic use to an ajacent unit's equipped magic use by 5 (up to the
magic's cap)"; rows from energize.py): E (0xF7, the hidden marker Energize gives the picked ally): receiver = x0 (has a person,
[unit+0x8A0] empty, marker not yet on it, as Repair), actor = unit of [0x220D168]+8 (has a person, [unit+0x8A0] empty, not the
receiver). For each, the first inventory entry with bit 0 set and Item 種類 5 or 6 (both may be different tomes). n = min(5, the
actor's uses left = max - spent, the receiver's spent (at most its max)); receiver spent -= n, actor spent += n; each unit's
+0x7A0 copy is refreshed when it holds that item. n = 0 -> nothing. Previous version: warcry_taunt_code.before_energize.py.
Base IPS in place, records bak_warcrytaunt/written.json (first-run IPS backup base.ips). Run after spread_status_code.py and
the other in-place code scripts, then skill_limit_code.py. Untested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_warcrytaunt/'; os.makedirs(BK, exist_ok=True)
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
def mov64(r, v): return ['movz x%d,#%#x' % (r, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (r, v >> k & 0xffff, k) for k in (16, 32, 48)]
for a, t in ((0x6cc234, 'ldrh w8, [x1]'), (0x6cc238, 'tst w8, #0xfff'), (0x6cc24c, 'mov x19, x0'),
             (0x12222d0, 'ldr x8, [x1]'), (0x12222d4, 'cbz x8, #0x122232c'), (0x122232c, 'mov w0, #1'), (0x1222330, 'ret'),
             (0x1222b18, 'bl #0x12222d0'), (0x121fd8c, 'ldr x8, [x11, #0x18]!'), (0x121fe44, 'ldr x23, [x8, x10]'),
             (0x121fe64, 'ldr x23, [x8, #0x1b0]'), (0x121fdb0, 'mov w10, #0x7be0'),
             (0x121fdb4, 'movk w10, #8, lsl #16'), (0x7634b4, 'adrp x19, #0x220d000'), (0x7634b8, 'add x19, x19, #0x168'),
             (0x7634c0, 'ldrb w8, [x0, #8]!'), (0x7634c8, 'bl #0x6ec380'), (0x8534f0, 'ldr w8, [x1]'),
             # Repair: equipped-weapon copy rebuilt by 0x6C6CC0, uses spent / broken flag as SetEnduranceItem 0x119BB00
             (0x6c7600, 'ldr x8, [x19, #0x8a0]'), (0x6c7614, 'add x8, x19, #0x33c'), (0x6c7644, 'ldurb w13, [x11, #-0x10]'),
             (0x6c7648, 'tbz w13, #0, #0x6c7660'), (0x6c7654, 'ldrb w12, [x12, #0x48]'), (0x6c7658, 'cmp w12, #8'),
             (0x6c7634, 'cmp x9, #0x20'), (0x6c76e0, 'str x8, [x19, #0x7a0]'), (0x119bb78, 'ldrb w11, [x9, #0x57]'),
             (0x119bb80, 'and w9, w9, #0xf'), (0x119bb9c, 'strb w11, [x8, #2]'), (0x119bbe0, 'and w10, w10, #0xfffffff7')):
    chk(a, t)
assert struct.unpack_from('<Q', mem, 0x216b010)[0] == 0x220d168
assert struct.unpack_from('<Q', mem, 0x216a8b8)[0] == 0x22099f8   # GOT of the item table the game code reads (Item.bin rows at [[0x22099f8]+0x40])
TM, UM, EF = 'SID_[e]FW_鬨の声[挑発]', 'SID_[e]FW_鬨の声[済]', 'SID_[e]FW_鬨の声[効果]'
for p_ in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p_)
from sk import SK
_S = SK(R + 'Mods/romfs/GameData/Skill.bin'); _f = [f[0] for f in _S.F]
RANGE = _S.get('SID_FW_鬨の声', _f.index('範囲遠')); assert RANGE == 2 and _S.get('SID_FW_鬨の声', _f.index('効果範囲')) == 'RID_範囲２', RANGE
chk(0x756b40, 'cbz x0, #0x756db8'); chk(0x119c080, 'ldrsb w0, [x8, #0x248]'); chk(0x119c240, 'ldrsb w0, [x8, #0x249]')
# Pray / Aim (2026-12-12): rows from pray.py and aim.py (markers 配置確率 0xFD / 0xFC), run before this script
PB = 'SID_[e]FW_祈り[効果]'; AR1, AR2, AR3 = 'SID_[e]FW_狙い[特効]', 'SID_[e]FW_狙い[足止]', 'SID_[e]FW_狙い[鈍足]'
_c = _f.index('配置確率'); assert _S.F[_c][3] == 0x27a
assert _S.get('SID_[e]FW_祈り[印]', _c) == 0xFD and _S.get('SID_[e]FW_狙い[印]', _c) == 0xFC and all(k in _S.rows for k in (PB, AR1, AR2, AR3))
assert [k for k in _S.rows if _S.get(k, _c) in (0xFC, 0xFD)] == ['SID_[e]FW_祈り[印]', 'SID_[e]FW_狙い[印]'] or \
    sorted(k for k in _S.rows if _S.get(k, _c) in (0xFC, 0xFD)) == sorted(['SID_[e]FW_祈り[印]', 'SID_[e]FW_狙い[印]'])
PRANGE = 2
def handle(name, dst):   # w<dst> = skill word of name (0 if missing); uses x0, x1, [sp,#0x40..0x4f] of the caller's frame
    return mov64(8, fnv(name)) + ['str x8,[sp,#0x40]', 'str wzr,[sp,#0x48]', 'add x0,sp,#0x48', 'add x1,sp,#0x40', 'bl @0x849560',
                                  'ldr w%d,[sp,#0x48]' % dst, 'and w%d,w%d,#0x7fff' % (dst, dst)]
EN = 5   # Energize: uses moved per command (owner: "by 5")
# Energize (0xF7) sits outside the C window (0x1600000-0x16ff000 is full, 2026-12-14): MG in 0x1900000-0x19ff000, HKE in
# 0x700000-0x7ff000; HKE returns to the game with an unconditional branch, HKA reaches it with one.
# MG(x0 = unit): x0 = address of the unit's first inventory entry with bit 0 (equipped) and Item 種類 5 / 6, else 0;
#                w1 = that entry's max uses (Item 耐久 x the entry's nibble). Uses x9-x13, x17.
MG = [('L', 'MG'), 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f8]', 'ldr x17,[x17,#0x40]', 'add x9,x0,#0x33c', 'mov w10,#0',
      ('L', 'Mlp'), 'ldrh w11,[x9]', 'cbz w11,{Mnx}', 'ldrb w12,[x9,#3]', 'and w12,w12,#1', 'cbz w12,{Mnx}', 'ldr x12,[x17,x11,lsl #3]', 'cbz x12,{Mnx}',
      'ldrb w13,[x12,#0x48]', 'sub w13,w13,#5', 'cmp w13,#1', 'b.ls {Mgot}',
      ('L', 'Mnx'), 'add x9,x9,#8', 'add w10,w10,#1', 'cmp w10,#30', 'b.lo {Mlp}', 'mov x0,#0', 'ret',
      ('L', 'Mgot'), 'ldrb w13,[x12,#0x57]', 'ldr w1,[x9,#4]', 'and w1,w1,#0xf', 'mul w1,w13,w1', 'mov x0,x9', 'ret']
GM = fwsw.make_gaps2(gapasm)(0x1900000, 0x19ff000); lM, cM = GM.assemble(MG)
def copy(u, e, L):   # refresh the equipped copy unit+0x7A0 when it holds that item (as Repair)
    return ['ldrh w10,[%s,#0x7a0]' % u, 'ldrh w11,[%s]' % e, 'cmp w10,w11', 'b.ne {%s}' % L, 'ldr x10,[%s]' % e, 'str x10,[%s,#0x7a0]' % u, ('L', L)]
E = [
 # ---- E: Energize marker granted (配置確率 0xF7, energize.py) -> up to EN uses move from the actor's equipped magic to the receiver's
 ('L', 'HKE'), 'cbz x0,{Eo}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Eo}', 'ldr x9,[x0,#0x8a0]', 'cbnz x9,{Eo}',
 'stp x29,x30,[sp,#-0x50]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]', 'mov x19,x0',
 'add x0,x19,#0x6d0', 'bl @0x8534f0', 'and w0,w0,#1', 'cbnz w0,{Ed}',
 'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{Ed}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{Ed}',
 'bl @0x6ec380', 'cbz x0,{Ed}', 'cmp x0,x19', 'b.eq {Ed}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Ed}', 'ldr x9,[x0,#0x8a0]', 'cbnz x9,{Ed}', 'mov x20,x0',
 'mov x0,x19', 'bl @%#x' % lM['MG'], 'cbz x0,{Ed}', 'mov x21,x0', 'str w1,[sp,#0x40]',
 'mov x0,x20', 'bl @%#x' % lM['MG'], 'cbz x0,{Ed}', 'mov x22,x0',
 'ldrb w15,[x22,#2]', 'subs w14,w1,w15', 'csel w14,wzr,w14,lt',                       # actor: uses left
 'ldr w13,[sp,#0x40]', 'cbz w13,{Ed}', 'ldrb w15,[x21,#2]', 'cmp w15,w13', 'csel w15,w13,w15,hi',   # receiver: uses missing
 'cmp w14,w15', 'csel w14,w15,w14,hi', 'mov w9,#%d' % EN, 'cmp w14,w9', 'csel w14,w9,w14,hi', 'cbz w14,{Ed}',
 'ldrb w15,[x21,#2]', 'sub w15,w15,w14', 'strb w15,[x21,#2]',
 'ldrb w15,[x22,#2]', 'add w15,w15,w14', 'strb w15,[x22,#2]'] + \
 copy('x19', 'x21', 'Ec1') + copy('x20', 'x22', 'Ec2') + [
 ('L', 'Ed'), 'ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x50',
 ('L', 'Eo'), 'ldrh w8,[x1]', 'b @0x6cc238']
GE = fwsw.make_gaps2(gapasm)(0x700000, 0x7ff000); lE, cE = GE.assemble(E)
assert not set(cM) & set(cE); cE.update(cM)
C = [
 # ---- A: War Cry debuff granted -> markers
 ('L', 'HKA'), 'ldrh w16,[x1]', 'and w16,w16,#0xfff', 'cbz w16,{Aorig}',
 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f0]', 'ldr x17,[x17,#0x40]', 'ldr x17,[x17,x16,lsl #3]', 'cbz x17,{Aorig}',
 'ldrb w16,[x17,#0x27a]', 'cmp w16,#0xf9', 'b.eq {HKR}', 'cmp w16,#0xf7', 'b.ne {Anf7}', 'b @%#x' % lE['HKE'], ('L', 'Anf7'), 'cmp w16,#0xfd', 'b.eq {HKP}', 'cmp w16,#0xfc', 'b.eq {HKM}', 'cmp w16,#0xf8', 'b.ne {Aorig}',
 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]', 'str x23,[sp,#0x60]',
 'adrp x8,0x220d000', 'ldr x8,[x8,#0x168]', 'cbz x8,{Adone}', 'add x0,x8,#8', 'ldrb w9,[x0]', 'cbz w9,{Adone}',
 'bl @0x6ec380', 'cbz x0,{Adone}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Adone}', 'mov x19,x0',
 'ldr x10,[sp,#0x30]', 'cmp x10,x19', 'b.eq {Adone}',
 'ldr x9,[x19,#0x1b8]', 'cbz x9,{Adone}', 'ldrb w20,[x9,#0x10]',
 'ldr x9,[x10,#0x1b8]', 'cbz x9,{Adone}', 'ldrb w9,[x9,#0x10]', 'cmp w9,w20', 'b.eq {Adone}'] + \
 handle(TM, 21) + ['cbz w21,{Au}', 'str w21,[sp,#0x50]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x50', 'bl @0x8534f0', 'and w0,w0,#1', 'cbnz w0,{Adone}',
 'str w21,[sp,#0x50]', 'mov x0,x19', 'add x1,sp,#0x50', 'bl @0x6cc220', ('L', 'Au')] + \
 handle(UM, 21) + ['cbz w21,{Aarea}', 'str w21,[sp,#0x54]',
 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Aarea}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Aarea}',
 'mov w9,#0x18', 'umaddl x8,w20,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x22,[x8,x9]',
 ('L', 'Alp'), 'cbz x22,{Aarea}', 'ldr x9,[x22,#0x188]', 'cbz x9,{Anx}', 'mov x0,x22', 'add x1,sp,#0x54', 'bl @0x6cc220',
 ('L', 'Anx'), 'ldr x22,[x22,#0x1b0]', 'b {Alp}',
 # ---- area: the game's battle record holds only the selected foe (measured 2026-12-12), so the other foes in range get the debuff here
 ('L', 'Aarea'), 'ldr x9,[sp,#0x38]', 'ldr w9,[x9]', 'str w9,[sp,#0x58]', 'mov w23,#0',
 ('L', 'Aa'), 'cmp w23,w20', 'b.eq {Aan}', 'cbnz w20,{Aa1}', 'cmp w23,#3', 'b.eq {Aan}', 'b {Aag}',
 ('L', 'Aa1'), 'cmp w20,#3', 'b.ne {Aag}', 'cbz w23,{Aan}',
 ('L', 'Aag'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Adone}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Adone}',
 'mov w9,#0x18', 'umaddl x8,w23,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x22,[x8,x9]',
 ('L', 'Aau'), 'cbz x22,{Aan}', 'ldr x9,[x22,#0x188]', 'cbz x9,{Aax}', 'ldr x9,[sp,#0x30]', 'cmp x22,x9', 'b.eq {Aax}',
 'ldrsb w9,[x22,#0x248]', 'cmp w9,#0', 'b.lt {Aax}', 'ldrsb w10,[x22,#0x249]', 'cmp w10,#0', 'b.lt {Aax}',
 'ldrsb w11,[x19,#0x248]', 'ldrsb w12,[x19,#0x249]', 'subs w9,w9,w11', 'cneg w9,w9,mi', 'subs w10,w10,w12', 'cneg w10,w10,mi',
 'add w9,w9,w10', 'cmp w9,#%d' % RANGE, 'b.hi {Aax}', 'mov x0,x22', 'bl @0x756b40', 'and w0,w0,#1', 'cbz w0,{Aax}',
 'ldr w9,[sp,#0x58]', 'str w9,[sp,#0x5c]', 'mov x0,x22', 'add x1,sp,#0x5c', 'bl @0x6cc220',
 ('L', 'Aax'), 'ldr x22,[x22,#0x1b0]', 'b {Aau}',
 ('L', 'Aan'), 'add w23,w23,#1', 'cmp w23,#4', 'b.lo {Aa}',
 ('L', 'Adone'), 'ldr x23,[sp,#0x60]', 'ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70',
 ('L', 'Aorig'), 'ldrh w8,[x1]', 'b @0x6cc238',
 # ---- R: Repair marker granted (配置確率 0xF9) -> the receiving unit's equipped weapon gets 10 uses back
 ('L', 'HKR'), 'cbz x0,{Aorig}', 'ldr x9,[x0,#0x188]', 'cbz x9,{Aorig}', 'ldr x9,[x0,#0x8a0]', 'cbnz x9,{Aorig}',
 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'add x0,x0,#0x6d0', 'bl @0x8534f0', 'mov w9,w0',
 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x20', 'and w9,w9,#1', 'cbnz w9,{Aorig}',
 'adrp x17,0x2209000', 'ldr x17,[x17,#0x9f8]', 'ldr x17,[x17,#0x40]', 'add x9,x0,#0x33c', 'mov w10,#0',
 ('L', 'Rlp'), 'ldrh w11,[x9]', 'cbz w11,{Rnx}', 'ldrb w12,[x9,#3]', 'and w12,w12,#1', 'cbz w12,{Rnx}',
 'ldr x12,[x17,x11,lsl #3]', 'ldrb w13,[x12,#0x48]', 'cmp w13,#8', 'b.lo {Rgot}',
 ('L', 'Rnx'), 'add x9,x9,#8', 'add w10,w10,#1', 'cmp w10,#30', 'b.lo {Rlp}', 'b {Aorig}',
 ('L', 'Rgot'), 'sub w13,w13,#5', 'cmp w13,#1', 'b.ls {Aorig}',
 'ldrb w14,[x12,#0x57]', 'ldr w15,[x9,#4]', 'and w15,w15,#0xf', 'mul w14,w14,w15', 'cbz w14,{Aorig}',
 'ldrb w15,[x9,#2]', 'subs w15,w15,#10', 'csel w15,wzr,w15,lt', 'strb w15,[x9,#2]',
 'ldrb w16,[x9,#3]', 'and w16,w16,#0xfffffff7', 'cmp w15,w14', 'b.lo {Rfl}', 'orr w16,w16,#8',
 ('L', 'Rfl'), 'strb w16,[x9,#3]',
 'ldrh w10,[x0,#0x7a0]', 'cmp w10,w11', 'b.ne {Aorig}', 'ldr x10,[x9]', 'str x10,[x0,#0x7a0]', 'b {Aorig}',
 # ---- P: Pray marker granted (配置確率 0xFD) -> every friendly unit within PRANGE tiles of the receiver (not the receiver) gets the buff
 ('L', 'HKP'), 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]', 'str x23,[sp,#0x60]',
 'mov x19,x0', 'cbz x19,{Adone}', 'ldr x9,[x19,#0x188]', 'cbz x9,{Adone}', 'ldr x9,[x19,#0x1b8]', 'cbz x9,{Adone}', 'ldrb w20,[x9,#0x10]'] + \
 handle(PB, 21) + ['cbz w21,{Adone}', 'mov w23,#0',
 ('L', 'Pa'), 'cmp w23,w20', 'b.eq {Pg}', 'cbnz w20,{P1}', 'cmp w23,#3', 'b.eq {Pg}', 'b {Pn}',
 ('L', 'P1'), 'cmp w20,#3', 'b.ne {Pn}', 'cbnz w23,{Pn}',
 ('L', 'Pg'), 'adrp x8,0x220a000', 'ldr x8,[x8,#0x350]', 'cbz x8,{Adone}', 'ldr x8,[x8,#0x38]', 'cbz x8,{Adone}',
 'mov w9,#0x18', 'umaddl x8,w23,w9,x8', 'movz x9,#0x7be0', 'movk x9,#8,lsl #16', 'ldr x22,[x8,x9]',
 ('L', 'Pu'), 'cbz x22,{Pn}', 'ldr x9,[x22,#0x188]', 'cbz x9,{Px}', 'cmp x22,x19', 'b.eq {Px}',
 'ldrsb w9,[x22,#0x248]', 'cmp w9,#0', 'b.lt {Px}', 'ldrsb w10,[x22,#0x249]', 'cmp w10,#0', 'b.lt {Px}',
 'ldrsb w11,[x19,#0x248]', 'ldrsb w12,[x19,#0x249]', 'subs w9,w9,w11', 'cneg w9,w9,mi', 'subs w10,w10,w12', 'cneg w10,w10,mi',
 'add w9,w9,w10', 'cmp w9,#%d' % PRANGE, 'b.hi {Px}', 'mov x0,x22', 'bl @0x756b40', 'and w0,w0,#1', 'cbz w0,{Px}',
 'str w21,[sp,#0x5c]', 'mov x0,x22', 'add x1,sp,#0x5c', 'bl @0x6cc220',
 ('L', 'Px'), 'ldr x22,[x22,#0x1b0]', 'b {Pu}',
 ('L', 'Pn'), 'add w23,w23,#1', 'cmp w23,#4', 'b.lo {Pa}', 'b {Adone}',   # Adone: same frame as HKP's (x23 at 0x60), then Aorig
 # ---- M: Aim marker granted (配置確率 0xFC) -> one rider to the same unit: 25 % effective, 50 % immobilize, 25 % halved Spd.
 #      The roll is the system counter (cntpct_el0, mixed) modulo 100, not the game's random number.
 ('L', 'HKM'), 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]',
 'mov x19,x0', 'cbz x19,{Md}', 'ldr x9,[x19,#0x188]', 'cbz x9,{Md}',
 'mrs x9,cntpct_el0', 'eor x9,x9,x9,lsr #7', 'eor x9,x9,x9,lsr #13', 'and w9,w9,#0xffff', 'mov w10,#100', 'udiv w11,w9,w10', 'msub w20,w11,w10,w9',
 'cmp w20,#25', 'b.lo {M1}', 'cmp w20,#75', 'b.lo {M2}'] + handle(AR3, 21) + ['b {Mg}',
 ('L', 'M1')] + handle(AR1, 21) + ['b {Mg}',
 ('L', 'M2')] + handle(AR2, 21) + [
 ('L', 'Mg'), 'cbz w21,{Md}', 'str w21,[sp,#0x5c]', 'mov x0,x19', 'add x1,sp,#0x5c', 'bl @0x6cc220',
 ('L', 'Md'), 'ldp x0,x1,[sp,#0x30]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70', 'b {Aorig}',
 # ---- B: AI target comparison
 ('L', 'HKB'), 'ldr x8,[x1]', 'cbz x8,{Bone}',
 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x19,x20,[sp,#0x10]', 'stp x21,x22,[sp,#0x20]', 'stp x0,x1,[sp,#0x30]',
 'stp x2,x3,[sp,#0x50]', 'mov x19,x0', 'mov x20,x8', 'ldr x21,[x2,#8]', 'cbz x21,{Borig}', 'cbz x19,{Borig}'] + \
 handle(EF, 22) + ['cbz w22,{Borig}', 'str w22,[sp,#0x60]', 'add x0,x19,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0',
 'and w0,w0,#1', 'cbz w0,{Borig}'] + handle(TM, 22) + ['cbz w22,{Borig}', 'str w22,[sp,#0x60]',
 'add x0,x20,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0', 'and w20,w0,#1',
 'str w22,[sp,#0x60]', 'add x0,x21,#0x6d0', 'add x1,sp,#0x60', 'bl @0x8534f0', 'and w21,w0,#1',
 'cmp w20,w21', 'b.eq {Borig}', 'mov w0,w21',
 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70', 'ret',
 ('L', 'Borig'), 'ldp x0,x1,[sp,#0x30]', 'ldp x2,x3,[sp,#0x50]', 'ldp x21,x22,[sp,#0x20]', 'ldp x19,x20,[sp,#0x10]',
 'ldp x29,x30,[sp],#0x70', 'ldr x8,[x1]', 'b @0x12222d4',
 ('L', 'Bone'), 'mov w0,#1', 'ret']
G = fwsw.make_gaps2(gapasm)(0x1600000, 0x16ff000); labels, code = G.assemble(C)
assert not set(code) & set(cE); code.update(cE); labels['HKE'] = lE['HKE']   # 2026-12-12: 0x600000-0x6f0000 has no room for Pray / Aim
assert cover(0x6cc234) is None and cover(0x12222d0) is None
code[0x6cc234] = b(0x6cc234, labels['HKA'], False); code[0x12222d0] = b(0x12222d0, labels['HKB'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HKA', 'HKB', 'HKR', 'HKE', 'HKP', 'HKM')}, 'words', len(code))
