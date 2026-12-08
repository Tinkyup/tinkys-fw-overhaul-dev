"""One pack, step 2 (owner 2026-12-03; design/pack_switch_design.md 2.1 / 2.6): the Original Difficulty switch (boon kind 66,
fwsw.py) selects the no-difficulty map files and turns off the Hard +10 levels.
Dispos (checked in code): the map-file loader 0x6BAFE0 (callers 0x7266AC map setup, 0x865B90, 0x16DA000 battle hint) builds
'GameData/Dispos/' (16 bytes at 0x1B080A2, copied with one ldp at 0x6BB154) + name + '.bin' (0x1B17349), copies it into the
string at [sp+0x48] (data pointer x21, 0x6BB1D0 / 0x6BB224) and loads it with 0x66CC80(&path, sret x8 = [sp+0x60] list of
files; empty list = not found, 0x6BB270).
- 0x6BB14C 'adrp x8, 0x1B08000' -> b DA: switch ON -> x8 = 'GameData/DispoN/' (16 bytes, in a padding gap), else the game's
  string; then 0x6BB154.
- 0x6BB24C 'bl 0x66CC80' -> bl DB: calls 0x66CC80; when the list is empty and the path has 'N' at index 14 (only set by DA),
  that byte becomes 's' (same length, 'GameData/Dispos/') and 0x66CC80 runs again, so a map without a DispoN file loads the
  normal one. romfs GameData/DispoN/ holds the no-difficulty set (pack_switch_dispos_data.py).
Hard +10 (was the option folder 'Hard Enemies +10 Levels': 0x6D8544 / 0x6D93E4 -> add w1, w1, #5 on the Hard level bonus
read from the variable at 0x6D8540 / 0x6D93E0): now in the base IPS, the +5 only when the switch is OFF (difficulty changes on).
- 0x6D8544 'b 0x6D85D0' -> b HA: bl SWD; switch OFF -> w1 += 5; b 0x6D85D0. Same at 0x6D93E4 -> 0x6D9470.
  Owner 2026-12-06 (Enemy Level Bonus boon, enemy_level_boon.py): HA / HB now add fwsw.el_sub's value instead (not set: 5,
  else the boon's 0..20, OFF: 0), whatever Original Difficulty is. Previous version pack_switch_dispos_code.before_enemylv.py.
  Both return points call 0x6D8F40 at once (x16 / x17 are dead there).
  Owner 2026-12-06: the boon's levels (w16) are also added to the unit's level byte +0x1F2 (max 255), so the shown level
  rises too; the game's own Hard bonus stays stats only, as in the base game. Previous version .before_reallv.py.
  Owner 2026-12-06: units with SID_難易度_無効 (skip all difficulty changes) get the boon's levels too (IA / IB at the early
  exits 0x6D84C4 / 0x6D9364), nothing else. Previous version .before_immune.py.
Fix 2026-12-04 (owner: Original Difficulty, Dietrich chapter 2: no units spawn; a player's save there gets an instant game
over): the first version tested and wrote index 15, which is the '/' ('GameData/Dispo' = 0-13, 's'/'N' = 14), so the
fallback never ran and every map without a DispoN file loaded an empty list. Previous script: pack_switch_dispos_code.before_idx14.py.
The fallback never runs: 0x66CC80 always lists the requested path itself (found 2026-12-07). DispoN holds every map file instead
(pack_switch_dispos_data.py); DB is left in place and does nothing.
Registers: x16 = switch result (unused in 0x6BAFE0; dead at the +10 sites). SWD preserves everything else.
Base IPS, in place, records in p1rec/bak_pswdispos/written.json (first-run IPS backup base.ips)."""
import os, sys, json, struct, shutil, re
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_pswdispos/'; os.makedirs(BK, exist_ok=True)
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
sys.path.insert(0, '/home/claude/p1rec')
from fwsw import sw_sub, DIFF, el_sub, off_sub, ENEMYHP
sys.path.insert(0, '/home/claude/exefs'); os.chdir('/home/claude/exefs')
import gapasm, fwsw
from gapasm import *
def chk(a, txt):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == txt, (hex(a), i.mnemonic, i.op_str)
# ---- Dispos loader
for a, t in ((0x6bb144, 'mov x0, x19'), (0x6bb148, 'strb w8, [sp, #0x30]'), (0x6bb14c, 'adrp x8, #0x1b08000'), (0x6bb150, 'add x8, x8, #0xa2'),
             (0x6bb154, 'ldp x9, x8, [x8]'), (0x6bb158, 'stur x9, [sp, #0x31]'), (0x6bb15c, 'stur x8, [sp, #0x39]'),
             (0x6bb1d0, 'orr x21, x8, #1'), (0x6bb224, 'mov x21, x0'), (0x6bb230, 'mov x0, x21'), (0x6bb240, 'add x8, sp, #0x60'),
             (0x6bb244, 'add x0, sp, #0x48'), (0x6bb248, 'strb wzr, [x21, x19]'), (0x6bb24c, 'bl #0x66cc80'),
             (0x6bb258, 'ldp x19, x28, [sp, #0x60]'), (0x6bb270, 'cmp x19, x28')):
    chk(a, t)
assert mem[0x1b080a2:0x1b080b3] == b'GameData/Dispos/\0' and mem[0x1b080a2 + 14] == ord('s') and mem[0x1b17349:0x1b1734e] == b'.bin\0'
FN = list(md.disasm(bytes(mem[0x6bafe0:0x6bcb08]), 0x6bafe0))
assert not any(re.search(r'\b[xw]1[67]\b', i.op_str) for i in FN), 'x16/x17 in 0x6BAFE0'
# x21 is not written between 0x6BB224 and 0x6BB24C
assert not [i for i in FN if 0x6bb228 <= i.address < 0x6bb24c and re.match(r'[xw]21\b', i.op_str)]
# ---- Hard +10 sites (the option folder's records)
for a, rb, ret in ((0x6d8544, 0x6d8540, 0x6d85d0), (0x6d93e4, 0x6d93e0, 0x6d9470)):
    chk(rb, 'ldr w1, [x0, #0x20]'); chk(a, 'b #%#x' % ret); chk(ret, 'mov x0, x19'); chk(ret + 4, 'bl #0x6d8f40')
FOLDER = R + 'Hard Enemies +10 Levels/exefs/%s.ips' % bid
for a in (0x6bb14c, 0x6bb24c, 0x6d8544, 0x6d93e4, 0x6d84c4, 0x6d9364, 0x6d84ec, 0x6d938c): assert cover(a) is None, hex(a)
G = Gaps(0x1400000, 0x1c00000)
code = {}
def data(bs):
    g = G.G[G.i]; G.i += 1; bs = bs.ljust(28, b'\0'); assert len(bs) <= 28
    for k in range(7):
        assert struct.unpack_from('<I', mem, g + 4 * k)[0] == 0; code[g + 4 * k] = struct.unpack_from('<I', bs, 4 * k)[0]
    return g
DSTR = data(b'GameData/DispoN/\0')
# Owner 2026-12-06 ("Make it raise the real level too"): the slider's levels (w16, not the game's own Hard bonus in w1)
# are also added to the unit's level byte (+0x1F2), capped at 255 (the mod's enemy level cap). x19 = the unit at both
# sites (0x6D8480 / 0x6D931C 'mov x19, x0'); w17 is dead there like w16 (0x6D8F40 is called next).
def LV(t):
    return ['ldrb w17,[x19,#0x1f2]', 'add w17,w17,w16', 'cmp w17,#0xff', 'b.ls {%sk}' % t, 'mov w17,#0xff',
            ('L', t + 'k'), 'strb w17,[x19,#0x1f2]']
chk(0x6d8480, 'mov x19, x0'); chk(0x6d931c, 'mov x19, x0')
# Owner 2026-12-06 ("slider is not working at all", wild wolf in a skirmish): 0x6D8460 / 0x6D9300 return at once when the
# unit has SID_難易度_無効 (skill table 0x22197A0 +0x1FC, filled at 0x7CC638; +0x1F4 弱体, +0x1F8 強化) - checked at
# 0x6D84C0 / 0x6D9360 'bl 0x849E00; tbnz w0, #0, <epilogue>'. Those units (e.g. wild monsters) never reached HA / HB.
# IA / IB: immune units on Hard or Lunatic (unit +0x270 != 0, set before both calls) get the boon's levels on the level
# byte and 0x6D8F40(unit, w16) for the stats; no game bonus, no Hard skill (they stay vanilla otherwise). Old max HP is
# taken first (0x6DEC50, as 0x6D84D8 / 0x6D9378 do, into w20 - callee-saved in both prologues) and they then continue at the
# game's HP fix-up (0x6D8A4C / 0x6D9480), so current HP rises with max HP. Not applied (Normal, boon 0): original epilogue.
# x30 saved by both prologues; return value unused by every caller (0x6D834C, 0x73E704, 0x7448DC, 0x1051CD8).
# Fix 2026-12-07 (owner: "nothing changes" with the boon OFF vs +20): the difficulty byte is 0 = Normal, 1 = Hard,
# 2 = Lunatic (unused, empty text): checked in the lower-difficulty dialog 0x169BA10 (current byte 1 shows MID_Difficulty_Hard,
# 2 MID_Difficulty_Lunatic; new = byte - 1, names table 0x20B7D88 = Normal / Hard / Lunatic). 0x6D8460 / 0x6D9300 give Hard
# no bonus at all (0x6D84EC / 0x6D938C 'cbnz w8' -> HP fix-up); only Lunatic reaches the 強化 branch, so HA / HB and the old
# 'cmp w8,#2' in IA / IB never ran in play. HC / HD replace those cbnz: Hard -> boon levels + stats, then the HP fix-up.
# Previous version .before_hardidx.py.
# Owner 2026-12-08: "Enemy HP x1.5 should be Hard only, only when Original difficulty is OFF". The skill row SID_FW_難易度_強化 never
# worked: 0x902540 (the only stat sum, one caller) takes rows with タイミング (+0x73) == 2, that row has 0. HPX does it here instead:
# Original Difficulty OFF and the person without the roster flag (+0x31 bit 0: may be / become your real unit, as army_match_code.py):
# half of the HP without gear (0x6DEC50 flag 0, after the boon's levels) goes into the stat block +0x1D4 (as 0x6D8F40, max 255).
# Both callers then run the game's HP fix-up, so current HP rises too. Called on Hard (HC / HD) and for SID_難易度_無効 units
# when the difficulty byte is not 0 (IA / IB). Normal and the unused Lunatic branch: nothing. Previous version .before_hardhp.py.
# Owner 2026-12-08 (Enemy HP x1.5 boon, enemy_hp_boon.py): HPX also does nothing when that boon is switched OFF (HPB). Previous version
# .before_hpboon.py.
def IMM(t, cont, out, hp, ELVA, pre):
    return [('L', t), 'and w9,w0,#1', 'cbnz w9,{%sy}' % t, 'b @%#x' % cont,
            ('L', t + 'y'), 'ldrb w8,[x19,#0x270]', 'cbz w8,{%so}' % t] + pre + [
            'mov x0,x19', 'bl @0x6dec50', 'mov w20,w0', 'bl @%#x' % ELVA, 'cbz w16,{%sh}' % t] + LV(t) + [
            'mov x0,x19', 'mov w1,w16', 'bl @0x6d8f40', ('L', t + 'h'), 'bl {HPX}', 'b @%#x' % hp, ('L', t + 'o'), 'mov w0,#1', 'b @%#x' % out]
def HARD(t, normal, hp, ELVA):
    return [('L', t), 'cbnz w8,{%sy}' % t, 'b @%#x' % normal, ('L', t + 'y'), 'bl @%#x' % ELVA, 'cbz w16,{%so}' % t] + LV(t) + [
            'mov x0,x19', 'mov w1,w16', 'bl @0x6d8f40', ('L', t + 'o'), 'bl {HPX}', 'b @%#x' % hp]
def HPX(SWDA):
    return [('L', 'HPX'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'ldr x8,[x19,#0x188]', 'cbz x8,{HPo}', 'ldrb w8,[x8,#0x31]',
            'and w8,w8,#1', 'cbnz w8,{HPo}', 'bl @%#x' % SWDA, 'cbnz w16,{HPo}', 'bl {HPB}', 'cbnz w16,{HPo}', 'strb wzr,[sp,#0x18]', 'add x1,sp,#0x18', 'mov x0,x19',
            'mov w2,#0', 'bl @0x6dec50', 'cmp w0,#0', 'b.le {HPo}', 'ldrsh w8,[x19,#0x1d4]', 'add w8,w8,w0,lsr #1', 'mov w9,#0xff',
            'cmp w8,w9', 'csel w8,w9,w8,gt', 'strh w8,[x19,#0x1d4]', ('L', 'HPo'), 'ldp x29,x30,[sp],#0x20', 'ret']
chk(0x6d84d8, 'bl #0x6dec50'); chk(0x6d84e0, 'mov w20, w0'); chk(0x6d84e4, 'cmp w8, #2'); chk(0x6d84e8, 'b.eq #0x6d851c')
chk(0x6d84ec, 'cbnz w8, #0x6d8a4c'); chk(0x6d84f0, 'mov w0, #0x2a'); chk(0x6d8a4c, 'add x1, x29, #0x1c'); chk(0x6d8a60, 'subs w8, w0, w20')
chk(0x6d9378, 'bl #0x6dec50'); chk(0x6d9380, 'mov w20, w0'); chk(0x6d9384, 'cmp w8, #2'); chk(0x6d9388, 'b.eq #0x6d93bc')
chk(0x6d938c, 'cbnz w8, #0x6d9480'); chk(0x6d9390, 'mov w0, #0x2a'); chk(0x6d9480, 'add x1, x29, #0x18'); chk(0x6d9494, 'subs w8, w0, w20')
chk(0x6d8470, 'stp x20, x19, [sp, #0x30]'); chk(0x6d9310, 'stp x20, x19, [sp, #0x30]')
assert bytes(mem[0x1af6e09:0x1af6e1d]) == b'MID_Difficulty_Hard\0' and struct.unpack_from('<3Q', mem, 0x20b7d88) == (0x1adf675, 0x1af6e09, 0x1b2875a)
chk(0x6d84c0, 'bl #0x849e00'); chk(0x6d84c4, 'tbnz w0, #0, #0x6d8abc'); chk(0x6d84c8, 'add x1, x29, #0x1c')
chk(0x6d9360, 'bl #0x849e00'); chk(0x6d9364, 'tbnz w0, #0, #0x6d94f0'); chk(0x6d9368, 'sub x1, x29, #4')
chk(0x6d8abc, 'ldp x20, x19, [sp, #0x30]'); chk(0x6d94f0, 'ldp x20, x19, [sp, #0x30]')
chk(0x6d8464, 'stp x29, x30, [sp, #-0x40]!'); chk(0x6d9308, 'stp x29, x30, [sp, #0x10]')
assert struct.unpack_from('<Q', mem, 0x216b370)[0] == 0x22197a0 and bytes(mem[0x1abe8bc:0x1abe8bc + len('SID_難易度_無効'.encode()) + 1]) == 'SID_難易度_無効'.encode() + b'\0'
it = [('L', 'DA'), 'bl {SWD}', 'cbz w16,{DAo}', 'adrp x8,%#x' % (DSTR & ~0xfff), 'add x8,x8,#%#x' % (DSTR & 0xfff), 'b @0x6bb154',
      ('L', 'DAo'), 'adrp x8,0x1b08000', 'add x8,x8,#0xa2', 'b @0x6bb154',
      ('L', 'DB'), 'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'stp x0,x8,[sp,#0x10]', 'bl @0x66cc80',
      'ldr x8,[sp,#0x18]', 'ldp x9,x10,[x8]', 'cmp x9,x10', 'b.ne {DBo}', 'ldrb w9,[x21,#14]', 'cmp w9,#0x4e', 'b.ne {DBo}',
      'mov w9,#0x73', 'strb w9,[x21,#14]', 'ldp x0,x8,[sp,#0x10]', 'bl @0x66cc80',
      ('L', 'DBo'), 'ldp x29,x30,[sp],#0x20', 'ret',
      ('L', 'HA'), 'bl {ELV}', 'add w1,w1,w16'] + LV('HA') + ['b @0x6d85d0',
      ('L', 'HB'), 'bl {ELV}', 'add w1,w1,w16'] + LV('HB') + ['b @0x6d9470'] + sw_sub('SWD', DIFF) + el_sub('ELV')
labels, c2 = G.assemble(it); code.update(c2)
# IA / IB in the denser 0x1900000 area (the 0x1400000 chain is too spread out for their conditional branches)
G2 = fwsw.make_gaps2(gapasm)(0x1900000, 0x1a00000)
PA = ['add x1,x29,#0x1c', 'mov w2,#1', 'strb wzr,[x29,#0x1c]']; PB = ['sub x1,x29,#4', 'mov w2,#1', 'sturb wzr,[x29,#-4]']
l2, c3 = G2.assemble(IMM('IA', 0x6d84c8, 0x6d8abc, 0x6d8a4c, labels['ELV'], PA) + IMM('IB', 0x6d9368, 0x6d94f0, 0x6d9480, labels['ELV'], PB) +
                     HARD('HC', 0x6d84f0, 0x6d8a4c, labels['ELV']) + HARD('HD', 0x6d9390, 0x6d9480, labels['ELV']) + HPX(labels['SWD']) + off_sub('HPB', ENEMYHP))
assert not set(c3) & set(code); code.update(c3); labels.update(l2)
code[0x6bb14c] = b(0x6bb14c, labels['DA'], False)
code[0x6bb24c] = b(0x6bb24c, labels['DB'], True)
code[0x6d8544] = b(0x6d8544, labels['HA'], False)
code[0x6d93e4] = b(0x6d93e4, labels['HB'], False)
code[0x6d84c4] = b(0x6d84c4, labels['IA'], False)
code[0x6d9364] = b(0x6d9364, labels['IB'], False)
code[0x6d84ec] = b(0x6d84ec, labels['HC'], False)
code[0x6d938c] = b(0x6d938c, labels['HD'], False)
new = {}
for a, x in code.items():
    o = a + 0x100; assert cover(a) is None, hex(a); new[o] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print('DispoN string', hex(DSTR), 'DA', hex(labels['DA']), 'DB', hex(labels['DB']), 'HA', hex(labels['HA']), 'HB', hex(labels['HB']),
      'SWD', hex(labels['SWD']), 'words', len(new))
