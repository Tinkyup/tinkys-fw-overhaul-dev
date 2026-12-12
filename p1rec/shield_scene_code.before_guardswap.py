"""Owner 2026-12-10 (Shield Ally test): "when the unit blocks the hit, the unit is invisible".
Traced (main.mem, read only): the combat scene info builder 0x11095C0 copies all four battle sides (0x1109370; side 2 / 3 at
battle +0x600 / +0x8F8) and 0x108BAC0 makes a CombatCharacter for every filled one, so the shielder's character is built. The
game's own guard battles (the dungeon path 0xEF7600, which fills side 2 with state 3 at 0xEF7B90) set battle +0x2C0C bit 16
(0xEF7CA4: | 0x10088); 0x11095C0 turns that bit into scene flag 0x40 (0x110989C -> 0x110A6A0: [info +0x70] |= 0x40), which the
combat scene checks in about 18 places (camera / character set-up, e.g. 0x108C25C, 0x108AD9C). Shield Ally's sides (duel_code.py
SB) are filled in an ordinary map battle without that bit. Not traced: what each 0x40 check does; this is the closest match to
the game's own guard scene, not a verified cause.
Patch (main IPS, in place, records bak_shieldscene/written.json): 0x1109898 'ldr w9, [x20, #0x2c0c]' -> HK: same load, and when
side 2 or side 3 has state 3 (+0x12) and a unit (+0x18), OR 0x10000 into the loaded value only (the battle data is not
changed, so the battle rules that read bit 16 at 0x794B48 / 0x795814 / 0x7A25A4 / 0x7A3310 are untouched). Back to 0x110989C.
Owner 2026-12-10 test: "Guarding animation works but the shielder glitches when walking away - after battle the combat view
also looks completely different with no info displayed anymore - map is no longer in grids and unit hp no longer show".
Traced (main.mem, read only): flag 0x40 picks the command-battle camera at both ends of the scene. Start: 0x110BBF0 (from 0x10F4488)
builds 0x110CCC0 "CmdBtlZoomIn" instead of 0x110BC60 "BMapZoomIn". End: 0x10F5390 with (flags & 0x2040) == 0x40 tail-calls
0x110CE70 (undoes the command-battle state: 0x110CF60(0), the hide counter [[0x2243630]+0x278]) and builds no zoom-out; a map
battle instead goes to 0x110BE10, which builds "BMapZoomOut". So after our guard battle the map never got its zoom-out back.
A first fix (owner test: "the shielder is invisible, and scene hangs after a shield is triggered") forced BMapZoomIn at the start
while the end still took 0x110CE70: reverted (shield_scene_code.before_zoomout.py has it).
Fix: HK also sets a marker, bit 31 of scene info +0x74 (zeroed with +0x70 at 0x1109638; the game's reads of that word through
[[0x222C860]+8] use bits 10-12 and the low byte only, not a proof that bit 31 is free). HZ at 0x10F5490 'b 0x110CE70': with the
marker, call 0x110CE70 and then go on to 0x110BE10 (the map battle's zoom-out); without it, unchanged. Not traced: whether
BMapZoomOut expects state that only BMapZoomIn sets up.
Owner 2026-12-10: "Try to fix the walk away . Make the guarding unit step aside instead of walking away".
Traced (main.mem, read only): after the guard the scene runs game::combat::ActionPostCoGuard (vtable 0x20456D8, built at
0x10B29C0). Its start 0x1128E30 (shared with ActionPostCoAttackBackstep, vtable 0x204CB78) plays BackStep (0x82451873) and moves the
character (0x1089B80, speed 0.15) to its position + a unit direction (away from the other side, turned by 0.487 rad) x 10000.0
(0x11290FC 'fmov s1, w10'): far off screen. For scale, the post-attack backstep compares squared distances with 4.0 (0x10808EC).
HS at 0x11290FC: for ActionPostCoGuard only ([x19] = its vtable), the distance is 1.5 instead of 10000.0; the co-attack backstep
keeps 10000. The value 1.5 is a guess from the 4.0 above, not measured.
Owner 2026-12-10 test of the zoom-out fix: "guading still does not work properly. goes into black screen".
Inferred cause (not traced): the scene opened with CmdBtlZoomIn and closed with 0x110CE70 + BMapZoomOut, a mismatched pair.
Fix: a marked guard battle now uses the map battle's own pair at both ends while scene flag 0x40 stays set for the character
set-up: HB at 0x110BC08 'tbnz w9, #6, 0x110BC2C' (start: 0x40 -> CmdBtlZoomIn): with the marker, go on to the map checks at
0x110BC0C (0x1020 / 0x110 / bit 1 / bit 7, else BMapZoomIn); HZ: with the marker, go straight to 0x110BE10 (BMapZoomOut), no
0x110CE70. Not traced: whether the 0x40 character set-up needs the command-battle camera. Previous version kept as
shield_scene_code.before_bmappair.py.
Owner 2026-12-10 test of the map-camera pair: "guard - map camera hangs the round , invisible guard again / cant you move this dungeon
guard sequence to map camera??". So the command-battle camera is needed for the shielder.
Traced (main.mem, read only): the three openers / closers run step lambdas (vtable +0x30): BMapZoomIn 0x110C1F0 sets the display mode
[0x2219380] = 3 and calls 0x7C9360 (applies the mode), and +1 on the map-busy counter [[0x220D130]+8]+8; BMapZoomOut 0x110C660 sets
the mode back to 1, calls 0x7C9360 and -1 on that counter; CmdBtlZoomIn 0x110D9C0 calls 0x110CF60(1), sets the mode to 3 and +1 on the
hide counter [[0x2243630]+0x278], but does not touch the map-busy counter; 0x110CE70 undoes 0x110CF60 and the hide counter only. So:
after CmdBtlZoomIn + 0x110CE70 the mode stays 3 (inferred: the gridless map without HP bars of the first test), and BMapZoomOut after
CmdBtlZoomIn drops the map-busy counter below its start (inferred: the black screen).
Fix: HB removed (the start is CmdBtlZoomIn again, as in the first test where the guard showed). HZ with the marker: call 0x110CE70,
then, like BMapZoomOut's first step, if the mode is not 1, set it to 1 and call 0x7C9360; no counter change, no BMapZoomOut. Previous
version shield_scene_code.before_moderestore.py. Not traced: whatever else the dungeon does after its guard battle.
Run after the other in-place code scripts, before skill_limit_code.py. Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_shieldscene/'; os.makedirs(BK, exist_ok=True)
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
if '--remove' in sys.argv:
    json.dump([], open(WR, 'w')); print('shield scene: removed'); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
chk(0x1109898, 'ldr w9, [x20, #0x2c0c]'); chk(0x110989c, 'tbnz w9, #0x10, #0x110a6a0'); chk(0x110a6a0, 'orr w8, w8, #0x40')
chk(0xef7b90, 'strb w8, [x19, #0x612]'); chk(0x10f5490, 'b #0x110ce70'); chk(0x11290fc, 'fmov s1, w10'); chk(0x1129050, 'movk w10, #0x461c, lsl #16'); chk(0x1128fb4, 'mov x19, x0'); chk(0x1129174, 'mov x19, x0'); chk(0x10b29c4, 'add x8, x8, #0x6d8'); chk(0x10f5444, 'ldr x8, [x8, #0x4a8]'); chk(0x10f53b0, 'ldr x20, [x20, #0x488]'); chk(0x10f54f0 + 0x14, 'b #0x110be10'); chk(0x1109a7c, 'bl #0x1109370'); chk(0x110c690, 'mov w9, #1'); chk(0x110c698, 'bl #0x7c9360'); chk(0x110d9f8, 'bl #0x7c9360'); chk(0x110bc04, 'ldr w9, [x8, #0x70]'); chk(0x110bc08, 'tbnz w9, #6, #0x110bc2c'); chk(0x110bc2c, 'b #0x110ccc0'); chk(0x110bc0c, 'mov w10, #0x1020')
C = [('L', 'HK'), 'ldr w9,[x20,#0x2c0c]', 'ldrb w16,[x20,#0x612]', 'cmp w16,#3', 'b.ne {C3}', 'ldr x16,[x20,#0x618]', 'cbnz x16,{SET}',
     ('L', 'C3'), 'ldrb w16,[x20,#0x90a]', 'cmp w16,#3', 'b.ne {BK}', 'ldr x16,[x20,#0x910]', 'cbz x16,{BK}',
     ('L', 'SET'), 'orr w9,w9,#0x10000', 'ldr w16,[x19,#0x74]', 'orr w16,w16,#0x80000000', 'str w16,[x19,#0x74]',
     ('L', 'BK'), 'b @0x110989c',
     ('L', 'HZ'), 'adrp x16,0x216b000', 'ldr x16,[x16,#0x488]', 'ldr x16,[x16]', 'cbz x16,{Z0}', 'ldr x16,[x16,#8]', 'cbz x16,{Z0}',
     'ldr w16,[x16,#0x74]', 'and w16,w16,#0x80000000', 'cbz w16,{Z0}',
     'stp x29,x30,[sp,#-0x20]!', 'mov x29,sp', 'bl @0x110ce70', 'adrp x8,0x2219000', 'ldr w9,[x8,#0x380]', 'cmp w9,#1', 'b.eq {Z1}',
     'mov w9,#1', 'str w9,[x8,#0x380]', 'bl @0x7c9360', ('L', 'Z1'), 'ldp x29,x30,[sp],#0x20', 'ret',
     ('L', 'Z0'), 'b @0x110ce70',
     ('L', 'HS'), 'fmov s1,w10', 'ldr x16,[x19]', 'adrp x17,0x2045000', 'add x17,x17,#0x6d8', 'cmp x16,x17', 'b.ne {S0}',
     'movz w16,#0x3fc0,lsl #16', 'fmov s1,w16',
     ('L', 'S0'), 'b @0x1129100']
GA = fwsw.make_gaps2(gapasm)(0x1000000, 0x1400000); labels, code = GA.assemble(C)
assert cover(0x1109898) is None and cover(0x10f5490) is None and cover(0x11290fc) is None
code[0x1109898] = b(0x1109898, labels['HK'], False); code[0x10f5490] = b(0x10f5490, labels['HZ'], False); code[0x11290fc] = b(0x11290fc, labels['HS'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK', 'HZ', 'HS')}, 'words', len(code))
