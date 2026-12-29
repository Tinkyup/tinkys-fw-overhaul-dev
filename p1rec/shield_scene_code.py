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
Owner 2026-12-11 (after my test: a foe's hit on the shielded ally shows MISS / NO DAMAGE on the ally, the shielder never steps in):
"Enemy attacks guarded unit -> Guarding unit steps front of the guarded unit to block the damage -> guarding unit steps aside ->
guarded unit counterattacks"; "i suspect the code does not work one for one, you need to rewrite them to make it fit the turn based
combat?". Read (main.mem): the guard actions are built at 0x10B27C0 for the character of slot step +0xC, which 0x11095C0 sets to the
STRUCK main slot (0x110A04C: 1 for strikers 0 / 2, 0 for 1 / 3). That character A is the one that moves in and plays GuardLoop /
DamageN (ActionCoGuard 0x1129830 / 0x1129AF0), and its partner slot (table 0x1BEBAC8, 0<->2, 1<->3) is the one that BackSteps
(ActionWaitCoGuard 0x1129640). So the game's sequence guards with the struck main unit and protects the partner; Shield Ally has the
ally as the struck main unit and the shielder as the partner, the reverse.
First try (HA at 0x10B27C0: build the guard actions for the partner slot, so on the partner's own queue; IPS f32bd505): tested on the
owner's PC, no visible change (the ally still stands in front with NO DAMAGE, the shielder behind; no hang). Not known why (the
partner's queue may not run them).
Fix (scene only, the battle is unchanged, so the ally keeps its counterattack): with the marker, HP0..2 (below) keep the guard actions
on the struck unit's queue but give them the partner slot's character, and HW at 0x11295F0 'ldr w9, [x8, #0xc]'
(ActionWaitCoGuard's wait for its step, compared with the character's slot +0x60) adds the same 2. The other guard functions map
from the character's own slot, so they then take the ally as the one to step back. HK now sets the marker only when the game had not
set bit 16 itself (the game's own guard battles keep their sequence, and HZ no longer applies to them).
Tested on the owner's PC 2026-12-11 (IPS 86e0e601): no visible change. Then HD and the per-frame step (HC / HM / HQ), see the
comments at those hooks and CHANGES.md "Shield Ally scene: guard actions rewritten for the shielder". --trace adds TEMPORARY log
hooks for ObeliskChamber trace sites (never ship a --trace build).
Run after the other in-place code scripts, before skill_limit_code.py. The per-frame step (IPS d158fca4) is NOT tested in game."""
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
from patch_publish import reserve, publish
if '--remove' in sys.argv:
    publish(BP, cur, RECS, WR, []); print('shield scene: removed'); sys.exit(0)
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw
reserve(gapasm, BP, RECS)
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str).strip() == t, (hex(a), i.mnemonic, i.op_str)
chk(0x1109898, 'ldr w9, [x20, #0x2c0c]'); chk(0x110989c, 'tbnz w9, #0x10, #0x110a6a0'); chk(0x110a6a0, 'orr w8, w8, #0x40')
chk(0xef7b90, 'strb w8, [x19, #0x612]'); chk(0x10f5490, 'b #0x110ce70'); chk(0x11290fc, 'fmov s1, w10'); chk(0x1129050, 'movk w10, #0x461c, lsl #16'); chk(0x1128fb4, 'mov x19, x0'); chk(0x1129174, 'mov x19, x0'); chk(0x10b29c4, 'add x8, x8, #0x6d8'); chk(0x10f5444, 'ldr x8, [x8, #0x4a8]'); chk(0x10f53b0, 'ldr x20, [x20, #0x488]'); chk(0x10f54f0 + 0x14, 'b #0x110be10'); chk(0x1109a7c, 'bl #0x1109370'); chk(0x110c690, 'mov w9, #1'); chk(0x110c698, 'bl #0x7c9360'); chk(0x110d9f8, 'bl #0x7c9360'); chk(0x110bc04, 'ldr w9, [x8, #0x70]'); chk(0x110bc08, 'tbnz w9, #6, #0x110bc2c'); chk(0x110bc2c, 'b #0x110ccc0'); chk(0x110bc0c, 'mov w10, #0x1020')
chk(0x10b27c0, 'ldr w9, [x21, #0xc]'); chk(0x10b27c4, 'cmp w9, #3'); chk(0x10b27cc, 'umaddl x8, w9, w27, x8'); chk(0x10b27b8, 'ldr x8, [x22]')
chk(0x11295f0, 'ldr w9, [x8, #0xc]'); chk(0x11295f4, 'ldr w10, [x10, #0x60]'); chk(0x1129800, 'str d0, [x19, #0x20]')
assert struct.unpack_from('<Q', mem, 0x216b488)[0] == 0x222c860
def MK(lbl): return ['adrp x16,0x216b000', 'ldr x16,[x16,#0x488]', 'ldr x16,[x16]', 'cbz x16,{%s}' % lbl, 'ldr x16,[x16,#8]', 'cbz x16,{%s}' % lbl, 'ldr w16,[x16,#0x74]', 'and w16,w16,#0x80000000', 'cbz w16,{%s}' % lbl]
def WALK(t, node, op, rec=False):   # every unit of the four armies (or only the one whose node is x13): bit 27 of [[unit+8]+0x1A0]; uses x9-x14
    return (['ldr x13,[x16,#0x58]', 'cbz x13,{W%sE}' % t, 'ldr x13,[x13,#8]', 'cbz x13,{W%sE}' % t] if node else []) + [
        'adrp x9,0x220a000', 'ldr x9,[x9,#0x350]', 'cbz x9,{W%sE}' % t, 'ldr x9,[x9,#0x38]', 'cbz x9,{W%sE}' % t,
        'movz x10,#0x7be0', 'movk x10,#8,lsl #16', 'add x9,x9,x10', 'mov w10,#4',
        ('L', 'W%sA' % t), 'ldr x11,[x9]', 'add x9,x9,#0x18',
        ('L', 'W%sU' % t), 'cbz x11,{W%sN}' % t] + (['ldr x12,[x11,#0xe8]', 'cmp x12,x13', 'b.ne {W%sX}' % t] + (['mov x15,x11'] if rec else []) if node else []) + [
        'ldr x12,[x11,#8]', 'cbz x12,{W%sX}' % t, 'ldr w14,[x12,#0x1a0]', op, 'str w14,[x12,#0x1a0]',
        ('L', 'W%sX' % t), 'ldr x11,[x11,#0x1b0]', 'b {W%sU}' % t,
        ('L', 'W%sN' % t), 'subs w10,w10,#1', 'b.ne {W%sA}' % t, ('L', 'W%sE' % t)]
ARC = 0.375; ARCG = 0x22b3f40
SETF, CLRF = 'orr w14,w14,#0x8000000', 'and w14,w14,#0xf7ffffff'
WALKZ = WALK('z', False, CLRF)
SIDE = 6.0   # 2026-12-13 eve (owner: "What if Tobias was guarding a melee ally? Would the ally counterattacking clip through Tobias model?"):
#  the ally goes back BACK and SIDE to the side (perpendicular (-dz, dx) of the ally-to-foe direction), so her own run to the foe and the
#  foe's run to the guard pass beside him. 2026-12-13 log (fight 2): straight back 10 the ally was held at 6.6 (x 50.93, pin 47.5;
#  something clamps the position, not traced), and the guard's own tile was on that line.
SIDEMAX = 7.5   # 2026-12-14 (owner video 15-42, 64-65 s: "an enemy bow user is hitting tobias which is outside of the camera"): the side step
#  only when the foe is next to the ally (distance <= 7.5, a tile is 5.0); a foe further away (bow, magic) cannot be met by a melee
#  ally's run, and with the ally 6 to the side the scene's framing (foe to ally) left the guard at the screen's edge. Then the ally
#  goes straight back, on the line foe - guard - ally.
BACK = 6.0   # 2026-12-13 eve: 6 back + 6 to the side (8.5 from the spot); was 10.0 straight back.
_BACK_OLD = 10.0   # 2026-12-13 owner: "the ally is in the back by 10 spaces" (was 5.0); 2026-12-12 owner: "leave at least 3 units space"; 3.0 tested (log: ally held 3 back), but a mounted guard still overlapped the ally on screen, so one tile (5.0)
# 2026-12-14 night (owner: "now the 2 are too far apart ... you can make them closer just make a routing so they do NOT overlap" and
#  "deeply study how the dungeon guarding sequence works and adapt that spacing for guarder, guarded and enemy"). Read: the game's own
#  dungeon guard (ActionWaitCoGuard finish 0x1129640) moves the guard onto the protected unit's spot (P.pos + the guard's model offset,
#  0x1087BF0) and the protected unit plays BackStep 0x82451873 (0x1097FC0), so it gives way by that clip's own root motion only; the
#  foe keeps its ordinary distance to the spot. The clip's distance is not read (animation data not in the repo). Now: BACK 3.5 and
#  SIDE 3.0 (4.6 from the spot, was 6 + 6 = 8.5), always to the side (SIDEMAX no longer used), and the side is the one AWAY from the
#  guard's start: S = -SIDE when (guard - ally) . p > 0, p = (-uz, ux), u = unit ally -> foe. The guard's arc (ARCG, POS: perp of
#  his step d, (-dz, dx)) bulges to his own side, away from the ally: ARCG = -ARC when S (d . u) > 0, else +ARC. Both slide linearly
#  over the same 0.5 s, so the side component between them keeps the sign of the guard's start side and the arc adds to it.
#  Previous version shield_scene_code.before_closer.py (BACK 6, SIDE 6 when the foe is within SIDEMAX, ARCS sign).
SIDE = 3.0
BACK = 3.5
# 2026-12-15 (owner video 17-14-58, 0:13: "dadao is not moving in front of yang jie to block"). Frames 12.75-13.2 s: the camera frames
#  the foe and the ally's stepped-back position; with the ally 3.0 to the side, the spot the guard holds (the ally's old tile) was at the
#  right edge of the shot, so the foe ran off to the edge to strike him. The guard's own position was right in every logged fight
#  (Eden log FWH = model node x, z: on ORIG within 0.6 s, 24 fights). Now the ally goes 4.0 back and 1.0 to the side, so the guard
#  stays between the two on screen while a melee counter still passes beside him. Previous version shield_scene_code.before_side1.py.
# Give the horse almost a tile of clearance along the attack axis.
# Keep lateral travel small so the guard stays on the camera line.
SIDE = 1.5
BACK = 4.5
RTE = ['fmul s25,s16,s23', 'fmsub s25,s17,s22,s25', 'fmov s26,#%s' % SIDE, 'fcmp s25,#0.0', 'b.le {RT1}', 'fneg s26,s26', ('L', 'RT1'),
       'fmul s27,s16,s22', 'fmadd s27,s17,s23,s27', 'fmul s27,s27,s26', 'fmov s28,#%s' % ARC, 'fcmp s27,#0.0', 'b.le {RT2}', 'fneg s28,s28', ('L', 'RT2'),
       'adrp x9,%#x' % (ARCG & ~0xfff), 'str s28,[x9,#%#x]' % (ARCG & 0xfff)]   # s16/s17 = d (ally - guard), s22/s23 = u; out: s26 = S, ARCG
# 2026-12-29 (owner: "in simple it should NOT hide, only in Full animations it should HIDE"). From 2.0.3 on the hiding waited for the
#  native hide bit ([board+0x4B8] & 4). Only 0x110D9C0 calls 0x110CF60(1), and CmdBtlZoomIn (0x110D2A0) queues 0x110D9C0 only for a
#  scene with flag 0x80 (0x110D2E0 / 0x110D338 -> 0x110D3D4). A Protect scene has flag 0x40 without 0x80: its zoom-in sets mode 3
#  (0x110DCD8, 0x110DEB8, 0x110E16C, 0x110E47C) and leaves every unit shown, so the bit was never there and nobody was hidden.
# Full = mode 3, flag 0x40 (the exit 0x10F5464 then reaches HZ), no 0x8000 (Simple: no zoom-in, exit before HZ), no 0x2000, no 0x80.
# Bit 27 of the participants is still set in Simple too, so the map does not move them there.
# HIDEW keeps its own record: a shown scene node it switches off (+0x120) gets HMAG at +0x126. Restore switches on marked nodes only
#  (0x110CF60(0) would also show child nodes that 0x822FE4 keeps off). It runs at HZ and, if a scene ended another way, at the next HK.
#  The native hide bit is neither read nor written. HIDF = 1 while nodes are hidden.
HIDF = 0x22b3de4   # PIN + 0x24
HMAG = 0x4857
chk(0x110d2e0, 'tbnz w8, #7, #0x110d3d4'); chk(0x110d338, 'tbnz w8, #7, #0x110d3d4'); chk(0x110d9d8, 'bl #0x110cf60')
chk(0x110e47c, 'str w9, [x8]'); chk(0x10f53c8, 'tbnz w9, #7, #0x10f5404')
chk(0x10f5464, 'mov w9, #0x2040')
chk(0x822fe0, 'strb w9, [x8, #0x120]'); chk(0x823004, 'strb wzr, [x10, #0x120]'); chk(0x821f18, 'str w8, [x0, #0x124]')
# The map writer at 821068 honors bit 27 independently of visibility.
# Protect the participants even if zoom-in hasn't hidden the map yet.
chk(0x821068, 'and w8, w8, #0x8000000')
def camera_hide(late=False):
    skip = 'FacingHold' if late else 'MapOnly'
    target = '@%#x' % labels6['HIDEW'] if late else '{HIDEW}'
    return ['adrp x9,0x2219000','ldr w9,[x9,#0x380]','cmp w9,#3'] + (
        ['b.ne {FacingHold}','mov w15,#1','mov x16,x19'] if late else ['cset w15,eq']) + [
        'adrp x9,0x216b000','ldr x9,[x9,#0x488]','ldr x9,[x9]','cbz x9,{%s}' % skip,
        'ldr x10,[x9,#8]','cbz x10,{%s}' % skip,'bl '+target,
    ] + [('L',skip)]
CAMERA_HIDE = camera_hide()
# HIDEW is one word in GA6, patched below into a branch to HideNodes in the dense window. w15 = 1: hide too, 0: only bit 27.
HIDEW = [('L','HIDEW'), 'nop']
HIDEN = [('L','HideNodes'), 'ldr w10,[x10,#0x70]',
         'mov w11,#0x20c0', 'and w11,w10,w11', 'cmp w11,#0x40', 'b.ne {HWr}',
         'tst w10,#0x8000', 'csel w15,w15,wzr,eq']   # Simple: only bit 27 of the participants, as before
# Main slots 0/1 and the actual protector in x16. The other support
# slot may be occupied by an unrelated map unit.
HIDEN += ['ldr x3,[x16,#0x58]','cbz x3,{HWr}','ldr x3,[x3,#8]','cbz x3,{HWr}']
for _k in range(2):   # a main character without a model yet: hide nobody, the next update tries again
    HIDEN += ['ldr x%d,[x9,#%#x]' % (_k + 1, 0x28 + 0x18 * _k), 'cbz x%d,{HWr}' % (_k + 1), 'ldr x%d,[x%d,#0x58]' % (_k + 1, _k + 1), 'cbz x%d,{HWr}' % (_k + 1),
              'ldr x%d,[x%d,#8]' % (_k + 1, _k + 1), 'cbz x%d,{HWr}' % (_k + 1)]
HIDEN += ['ldr w10,[x16,#0x60]','cmp w10,#2','csel x10,x1,x2,eq',
          'adrp x11,0x22b3000','str x3,[x11,#0xde8]','str x10,[x11,#0xdf0]',
          'cbz w15,{HWs}','str w15,[x11,#%#x]' % (HIDF & 0xfff),('L','HWs'),'movz w13,#%#x' % HMAG,
          'adrp x9,0x220a000', 'ldr x9,[x9,#0x350]', 'cbz x9,{HWr}', 'ldr x9,[x9,#0x38]', 'cbz x9,{HWr}',
          'movz x10,#0x7be0', 'movk x10,#8,lsl #16', 'add x9,x9,x10', 'mov w10,#4',
          ('L', 'HWA'), 'ldr x11,[x9]', 'add x9,x9,#0x18',
          ('L', 'HWU'), 'cbz x11,{HWN}',
          'ldr x12,[x11,#0xe8]', 'cbz x12,{HWX}', 'cmp x12,x1', 'b.eq {Actor}', 'cmp x12,x2', 'b.eq {Actor}',
          'cmp x12,x3', 'b.eq {Actor}', 'cbz w15,{HWX}',
          'ldp x5,x6,[x11,#0xf0]',
          ('L', 'HWS'), 'ldrb w14,[x12,#0x120]', 'cbz w14,{HWK}', 'strb wzr,[x12,#0x120]', 'strh w13,[x12,#0x126]',
          ('L', 'HWK'), 'cmp x5,x6', 'b.hs {Actor}', 'ldr x12,[x5],#8', 'b {HWS}',
          ('L','Actor'),'ldr x12,[x11,#8]', 'cbz x12,{HWX}', 'ldr w14,[x12,#0x1a0]', SETF, 'str w14,[x12,#0x1a0]',
          ('L', 'HWX'), 'ldr x11,[x11,#0x1b0]', 'b {HWU}',
          ('L', 'HWN'), 'subs w10,w10,#1', 'b.ne {HWA}',
          ('L', 'HWr'), 'ret']
LOGON = '--log' in sys.argv   # 2026-12-12 TEMPORARY measuring build (never ship): FWK / FWP / FWA / FWC lines, LOG as in duel_code.py
CNT3 = 0x22b3f74   # --log guard-line counter (CNT + 4; log builds only)
CNT = 0x22b3f70   # --log frame counter for FWA (2026-12-13: moved, ARCG + 0x18 is the ally's slide offset now; log builds only)
def LG0(tag, pre): return []   # 2026-12-14 night: log line switched off (C window full in the log build)
def LG(tag, pre): return (pre + ['mov w9,#%#x' % ord(tag), 'bl {LOG}']) if LOGON else []   # hooks sit in functions that saved x30; LOG keeps x0-x8, x14-x17, flags
PIN = 0x22b3dc0   # 2026-12-12: the ally's pinned (x, z) at +0, its character at +8 (0 = no pin), slide offset at +0x10, ORIG at +0x18
# 2026-12-13 eve: PIN was ARCG + 8 = 0x22B3F48..0x22B3F60, the same bytes as duel_code.py's Dual Wield table DWT (0x22B3F48..0x22B3F58):
#  a guard fight overwrote DWT and Dual Wield overwrote the pin. Moved after duel_code.py's PAIR table (0x22B3D40..0x22B3DC0), below
#  repair_hammer_code.py's G (0x22B3E00); 0x22B3DC0..0x22B3E00 is not used by any script (grep of p1rec/*.py, 2026-12-13).
ORIG = PIN + 0x18   # 2026-12-13 eve: the ally's spot when the pre-place ran (x, z): the spot the guard holds for the whole scene (HD)
assert PIN >= 0x22b3dc0 and ORIG + 8 <= 0x22b3e00
PLG = ARCG + 4   # 2026-12-12 pre-place flag (see HM 'MPL'), same page as ARCG. 2026-12-13: 0 none, 1 done, 2 stepping in, 3 stepping in and ActionCoGuard has started
AOF = PIN + 0x10   # 2026-12-13: the ally's slide offset (dx, dz) for the pre-place step
assert AOF == PIN + 0x10
STEPF = 0x3d088889   # 2026-12-13: 1/30 per frame (0.5 s at 60 fps) for the pre-place step in and the way back, independent of the frame time
# 2026-12-14 night (owner: "the guarding unit should run into the position before the enemy attacks"). Read: 0x1086AD0 (per character,
#  per frame, from 0x108D4E0) runs the character's two action queues (0x10858A0 on +0x118 and +0xC0: start / update / finish of the
#  front action, e.g. ActionApproach) and then its mover (+0x260, 0x1089530, HM). HG at 0x1086AE8: in a marked scene, while the
#  pre-place step runs (PLG >= 2), the main characters (slot 0 / 1: the foe and the ally) skip their action queues, so the foe's run and
#  strike start only once the guard is on the spot; their movers, models and the guard (slot 2 / 3) run on. Safety: at most HGMAX
#  skipped calls per scene (HGC, cleared once by HK), then the queues run again whatever PLG is.
HGC = 0x22b3d20; assert 0x22b3d08 <= HGC and HGC + 4 <= 0x22b3d30   # free word below duel_code.py's SMK (grep of p1rec/*.py, 2026-12-14)
HGMAX = 150   # shared by setup and movement, counted per queue visit
chk(0x1086ae8, 'add x0, x0, #0x118'); chk(0x1086aec, 'bl #0x10858a0'); chk(0x1086af8, 'add x0, x19, #0x260')
# Protect: hold both main queues from the first update, including PLG=0
# before the guard's mover initializes. Only PLG=1 releases them normally.
assert HGC >> 12 == PLG >> 12 == PIN >> 12
DIST = PIN + 0x20
assert DIST + 4 == HIDF
HG = [('L', 'HG')] + MK('HGo') + ['adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cmp w10,#1', 'b.eq {HGo}',
      'ldr w10,[x19,#0x60]', 'cmp w10,#1', 'b.hi {HGo}', 'adrp x9,%#x' % (HGC & ~0xfff), 'ldr w10,[x9,#%#x]' % (HGC & 0xfff), 'add w10,w10,#1',
      'str w10,[x9,#%#x]' % (HGC & 0xfff), 'cmp w10,#%d' % HGMAX, 'b.hi {HGo}', 'b @0x1086af8',
      ('L', 'HGo'), 'add x0,x19,#0x118', 'b @0x1086aec']
# 2026-12-15 (owner: black screen after a guard fight; reproduced in Eden by me: holding + to skip a guard fight leaves the screen
#  black for good; the owner had held + too). Read (main.mem): the combat skip state machine 0x10F6200 (run from 0x10F5A3C while
#  the scene runs; 0x10F5DE0 starts it) fades fade layer 2 of [0x222C600] (+0x1E0 = layer index) to black, then later fades it back
#  in with 0x80F1C0(fade, 0.1) (target alpha 0), unless scene flag 0x40 / 0x1020 is set (0x10F6378). A first fix that ignored 0x40
#  there in a marked scene (IPS 19af55d9) still left the screen black in Eden: the marked scene ends (HZ) before that step is reached.
#  ZFADE: at the end of every marked scene HZ fades layer 2 back in the same way (0.1 s; a layer that is already clear stays clear).
ZFADE = ['adrp x8,0x222c000', 'ldr x0,[x8,#0x600]', 'cbz x0,{Z2}', 'ldrb w9,[x0,#0x1e0]', 'str w9,[sp,#0x10]', 'mov w9,#2', 'strb w9,[x0,#0x1e0]',
         'movz w9,#0xcccd', 'movk w9,#0x3dcc,lsl #16', 'fmov s0,w9', 'bl @0x80f1c0', 'adrp x8,0x222c000', 'ldr x0,[x8,#0x600]', 'cbz x0,{Z2}',
         'ldr w9,[sp,#0x10]', 'strb w9,[x0,#0x1e0]', ('L', 'Z2')]
chk(0x10f6398, 'ldr x0, [x20, #0x600]'); chk(0x10f63ac, 'bl #0x80f1c0'); chk(0x80f1d8, 'ldrb w8, [x0, #0x1e0]')
C = [('L', 'HK'), 'adrp x16,%#x' % (PLG & ~0xfff),  'str wzr,[x16,#%#x]' % (PLG & 0xfff), 'str wzr,[x16,#%#x]' % (HGC & 0xfff), 'ldr w9,[x20,#0x2c0c]', 'ldrb w16,[x20,#0x612]', 'cmp w16,#3', 'b.ne {C3}', 'ldr x16,[x20,#0x618]', 'cbnz x16,{SET}',
     ('L', 'C3'), 'ldrb w16,[x20,#0x90a]', 'cmp w16,#3', 'b.ne {BK}', 'ldr x16,[x20,#0x910]', 'cbz x16,{BK}',
     ('L', 'SET'), 'and w16,w9,#0x10000', 'cbnz w16,{BK}', 'orr w9,w9,#0x10000', 'ldr w16,[x19,#0x74]', 'orr w16,w16,#0x80000000', 'str w16,[x19,#0x74]'] + LG('K', ['mov w17,w9', 'ldr x10,[x20,#0x618]', 'ldr x11,[x20,#0x910]', 'mov w12,w9', 'ldr x13,[x20,#0x28]']) + (['mov w9,w17'] if LOGON else []) + [
     ('L', 'BK'), 'b @0x110989c',
     ('L', 'HZ'), 'adrp x16,0x216b000', 'ldr x16,[x16,#0x488]', 'ldr x16,[x16]', 'cbz x16,{Z0}', 'ldr x16,[x16,#8]', 'cbz x16,{Z0}',
     'ldr w16,[x16,#0x74]', 'and w16,w16,#0x80000000', 'cbz w16,{Z0}',
     'stp x29,x30,[sp,#-0x20]!', 'bl {ReturnStart}'] + WALKZ + ['bl @0x110ce70', 'adrp x8,0x2219000', 'ldr w9,[x8,#0x380]', 'cmp w9,#1', 'b.eq {Z1}',
     'mov w9,#1', 'str w9,[x8,#0x380]', 'bl @0x7c9360', ('L', 'Z1')] + ZFADE + ['ldp x29,x30,[sp],#0x20', 'ret',
     ('L', 'Z0'), 'b @0x110ce70',
     ('L', 'HS'), 'fmov s1,w10', 'ldr x16,[x19]', 'adrp x17,0x2045000', 'add x17,x17,#0x6d8', 'cmp x16,x17', 'b.ne {S0}',
     'movz w16,#0x3fc0,lsl #16', 'fmov s1,w16',
     ('L', 'S0'), 'b @0x1129100',
     ('L', 'HW'), 'ldr w9,[x8,#0xc]', 'cmp w9,#1', 'b.hi {W0}'] + MK('W0') + ['add w9,w9,#2',
     ('L', 'W0'), 'b @0x11295f4']
TRACE = '--trace' in sys.argv
# HP1..3: the three guard actions (WaitCoGuard 0x10B2848, CoGuard 0x10B28F4, PostCoGuard 0x10B29AC) take their character from
# 'ldr x28, [x26, #0xc8]' (x26 = the struck main character, whose queue runs them). With the marker and a character in the partner
# slot, x28 = that partner's +0xC8 instead: the actions stay on the struck unit's queue but act on the shielder.
for n, site in enumerate((0x10b2848, 0x10b28f4, 0x10b29ac)):
    chk(site, 'ldr x28, [x26, #0xc8]')
    C += [('L', 'HP%d' % n), 'ldr x28,[x26,#0xc8]', 'ldr w16,[x21,#0xc]', 'cmp w16,#1', 'b.hi {P%d}' % n] + MK('P%d' % n) + [
          'ldr x17,[x22]', 'cbz x17,{P%d}' % n, 'ldr w16,[x21,#0xc]', 'add w16,w16,#2', 'add x16,x16,x16,lsl #1', 'add x17,x17,x16,lsl #3',
          'ldr x16,[x17,#0x28]', 'cbz x16,{P%d}' % n, 'ldr x16,[x16,#0xc8]', 'cbz x16,{P%d}' % n, 'mov x28,x16',
          ('L', 'P%d' % n), 'b @%#x' % (site + 4)]
# HD: ActionWaitCoGuard's finish 0x1129640 sets the guard's destination (step +0x20) = the stepping-back character P's position
# (+0x70) + [0x1087BF0(A) - A's position]. 0x1087BF0 takes a point from A's model for A's opposing MAIN slot; for a partner-slot
# guard that offset led next to the foe (trace on the owner's PC, 2026-12-11: the guard actions ran for the shielder, and the shielder
# was seen beside the attacking thief). With the marker and P in a main slot: the offset = SHD x the unit vector (x, z) from P to
# the opposing main character, so the shielder stands between the ally and the foe. SHD is a first value, not measured.
SHD = 2.0   # 2026-12-12 (owner: "the guarding unit clips into the same spot as the guarded unit"): 1.25 -> 2.0, at most half the way to the foe
chk(0x11297f4, 'ldr q0, [x20, #0x70]'); chk(0x11297f8, 'ldr q1, [sp]'); chk(0x11297fc, 'fadd v0.4s, v1.4s, v0.4s'); chk(0x11297ac, 'str q0, [sp]')
C += [('L', 'HD')] + MK('D0') + ['ldr w16,[x20,#0x60]', 'cmp w16,#1', 'b.hi {D0}', 'mov w17,#1', 'sub w16,w17,w16',
      'adrp x17,0x216b000', 'ldr x17,[x17,#0x488]', 'ldr x17,[x17]', 'add x16,x16,x16,lsl #1', 'add x17,x17,x16,lsl #3',
      'ldr x16,[x17,#0x28]', 'cbz x16,{D0}',
      # 2026-12-13 eve (log of the owner's 15:04 video, fight 2: the guard was at the ally's spot x 57.5 for the first strike and at
      #  x 51.1 for the second, next to the pushed-back ally at 50.9): with the pre-place (PLG set) the destination is ORIG, the ally's
      #  spot the guard was put on, not the ally's current position + SHD; so every strike of the scene ends with him on that spot.
      'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{Dn}',
      'adrp x9,%#x' % (ORIG & ~0xfff), 'add x9,x9,#%#x' % (ORIG & 0xfff), 'ldp s16,s17,[x9]', 'ldr s18,[x20,#0x70]', 'fsub s16,s16,s18',
      'ldr s18,[x20,#0x78]', 'fsub s17,s17,s18', 'b {Ds}', ('L', 'Dn'),
      'ldr s16,[x16,#0x70]', 'ldr s17,[x20,#0x70]', 'fsub s16,s16,s17', 'ldr s17,[x16,#0x78]', 'ldr s18,[x20,#0x78]', 'fsub s17,s17,s18',
      'fmul s18,s16,s16', 'fmadd s18,s17,s17,s18', 'fsqrt s18,s18', 'fmov s19,#0.5', 'fcmp s18,s19', 'b.lt {D0}',
      'fmov s19,#%s' % SHD, 'fmov s20,#0.5', 'fmul s20,s18,s20', 'fminnm s19,s19,s20', 'fdiv s18,s19,s18', 'fmul s16,s16,s18', 'fmul s17,s17,s18',
      ('L', 'Ds'), 'str s16,[sp]', 'str wzr,[sp,#4]', 'str s17,[sp,#8]', 'str wzr,[sp,#12]'] + (
      # TEMPORARY trace (--trace): calls 0x1087BF0 with a fake character (+0x50 = 0), which takes its no-model path; the trace site
      # 0x1087C20 is on that path only. x1/x2/x3 = A/P/foe +0x28 (x,z), [x0] = A slot, P slot, [x0+0x38] = A, x20 -> the offset
      ['ldr x3,[x16,#0x28]', 'ldr x2,[x20,#0x28]', 'ldr x17,[x21,#8]', 'ldr x1,[x17,#0x28]', 'mov x21,x20',
       'sub sp,sp,#0x80', 'str xzr,[sp,#0x50]', 'ldr w16,[x17,#0x60]', 'str w16,[sp]', 'ldr w16,[x21,#0x60]', 'str w16,[sp,#4]',
       'str x17,[sp,#0x38]', 'add x20,sp,#0x80', 'mov x0,sp', 'add x8,sp,#0x60', 'bl @0x1087bf0', 'add sp,sp,#0x80',
       'ldr q0,[x21,#0x70]', 'ldr q1,[sp]',
       'b @0x11297fc'] if TRACE else []) + [
      ('L', 'D0'), 'ldr q1,[sp]', 'b @0x11297fc']
if TRACE:   # ActionCoGuard's update: x20 (free until 0x1129B90) -> A +0x28 at the site 0x1129B0C
    chk(0x1129b08, 'ldr x8, [x0, #0x18]'); chk(0x1129b0c, 'mov x19, x0'); chk(0x1129b00, 'stp x20, x19, [sp, #0x30]')
    # every 16th update: x1 = A +0x28, x2 = mover state / mode, x3 = mover destination, [x0] = mover time / counter (+0x44, used
    # as the counter), [x0+0x38] = mover direction, x20 -> A's model node position (+0x130)
    C += [('L', 'HT'), 'mov x19,x0', 'ldr x17,[x19,#8]', 'ldr w16,[x17,#0x2a4]', 'add w16,w16,#1', 'str w16,[x17,#0x2a4]',
          'tst w16,#0xf', 'b.ne {T0}',
          'sub sp,sp,#0x80', 'str xzr,[sp,#0x50]', 'ldr x16,[x17,#0x2a0]', 'str x16,[sp]', 'ldr x16,[x17,#0x298]', 'str x16,[sp,#0x38]',
          'ldr x1,[x17,#0x28]', 'ldr x2,[x17,#0x288]', 'ldr x3,[x17,#0x290]', 'ldr x20,[x17,#0x58]', 'ldr x20,[x20,#8]',
          'add x20,x20,#0x130', 'mov x0,sp', 'add x8,sp,#0x60', 'bl @0x1087bf0', 'add sp,sp,#0x80',
          ('L', 'T0'), 'mov x0,x19', 'ldr x8,[x0,#0x18]', 'b @0x1129b0c']
# Trace on the owner's PC (2026-12-11, five runs): with HP / HW / HD the guard actions run for the shielder A (slot 2 when the ally is
# slot 0), HD gives the destination 1.25 in front of the ally, and A's mover (+0x260) runs (its time advances, it reaches state 3 or
# stays in state 1), but A +0x28 and A's model node (+0x130) keep the tile position in every sample: the position is put back each
# frame (0x108D4E0 pulls it from the model node with 0x1087440 before the updates). Not found: what resets the node.
# So the shielder's step is set as an absolute position each frame. State in A's mover, fields that only the path state 2 uses:
# +0x44 p (> 0 stepping in / holding at 1, < 0 stepping back, 0 idle), +0x48 / +0x4C the destination (x, z).
#  HC at 0x11299A8 'bl 0x10892a0' (ActionCoGuard start, move branch): marker and owner slot >= 2: store the destination, p = 0.001,
#     mover state 0, no game mover. Otherwise the original call.
#  HM at 0x1089540 'ldr w8, [x0, #0x28]' (mover update, every frame for every character): marker, owner slot >= 2, p != 0:
#     p += dt * 4 (dt as the game computes it at 0x10895AC: [[owner +0x58] +0x130] +0x10 * 16.683 * 0.001; until 2026-12-12 this hook
#     read [[owner +0x50] +0x130] by mistake, so p did not advance as intended); position = current + (destination -
#     current) * |p|. When p reaches 1: mover state = 3 (ActionCoGuard's update waits for that before GuardLoop / DamageN) and this
#     frame's mover update is skipped (0x108964C, the function's exit) so that state 3 survives until the next frame.
#  HQ at 0x1128E34 'mov w10, #0x20a8' (start shared by ActionPostCoGuard / PostCoAttackBackstep): for ActionPostCoGuard with p > 0,
#     release the ally's pin for its counter. Keep p positive for HM. HS2 handles the guard's stance.
chk(0x11299a8, 'bl #0x10892a0'); chk(0x11299ac, 'ldr x8, [x19, #8]'); chk(0x1089540, 'ldr w8, [x0, #0x28]'); chk(0x1089544, 'cmp w8, #3')
chk(0x108964c, 'ldr x19, [sp, #0x10]'); chk(0x1128e34, 'mov w10, #0x20a8'); chk(0x1128e30, 'ldr x8, [x0, #8]')
# 2026-12-12 (model flag): the map side put the shielder's node back every frame (0x72B5BC -> 0x822B60 -> 0x821040). 0x821040 leaves
# the node alone when [[unit+8]+0x1A0] has bit 27, so HC sets that bit on the shielder's map unit (found by its node [unit+0xE8] ==
# [[char+0x58]+8]) and HM clears it when the step back is done; HZ clears it on every unit when a marked scene ends (safety).
# With the node no longer reset, the step is incremental: +0x48 / +0x4C hold the offset (destination - start), and each frame the
# position moves by offset * (|p new| - |p old|).
TA = '--testA' in sys.argv    # 2026-12-11 Eden test A: HC sets bit 27 on EVERY unit (no node match); TEMPORARY, never ship
TB = '--testB' in sys.argv    # 2026-12-12 Eden test B: HC hides (node +0x120 = 0) the shielder's node and the slot 0 character's node; TEMPORARY, never ship
HIDE = ['ldr x9,[x16,#0x58]', 'cbz x9,{TB1}', 'ldr x9,[x9,#8]', 'cbz x9,{TB1}', 'strb wzr,[x9,#0x120]', ('L', 'TB1'),
        'adrp x9,0x216b000', 'ldr x9,[x9,#0x488]', 'ldr x9,[x9]', 'ldr x9,[x9,#0x28]', 'cbz x9,{TB2}', 'ldr x9,[x9,#0x58]', 'cbz x9,{TB2}', 'ldr x9,[x9,#8]', 'cbz x9,{TB2}', 'strb wzr,[x9,#0x120]', ('L', 'TB2')]
TCC = '--testC' in sys.argv   # 2026-12-12 Eden test C: HM hides the slot 1 character's node while it steps (p != 0) and the slot 0 character's node when p reaches 1; TEMPORARY, never ship
def HIDS(off, t): return ['adrp x9,0x216b000', 'ldr x9,[x9,#0x488]', 'ldr x9,[x9]', 'ldr x9,[x9,#%#x]' % off, 'cbz x9,{%s}' % t, 'ldr x9,[x9,#0x58]', 'cbz x9,{%s}' % t, 'ldr x9,[x9,#8]', 'cbz x9,{%s}' % t, 'strb wzr,[x9,#0x120]', ('L', t)] if TCC else []
T2 = '--trace2' in sys.argv   # 2026-12-12 logging run (owner chose "Yes, one logging run")
def TR(pre):   # TEMPORARY (--trace2): one log line at the ObeliskChamber site 0x1087C20 (fake character, no-model path of 0x1087BF0).
    # pre sets x1, x2, x3, x17 (logged as [x0]), x16 (logged as [x0+0x38]) and x20 (three qwords logged). Keeps x0, x1, x20, x30.
    return ['sub sp,sp,#0xa0', 'stp x0,x30,[sp,#0x80]', 'stp x20,x1,[sp,#0x90]'] + pre + ['str xzr,[sp,#0x50]', 'str x17,[sp]', 'str x16,[sp,#0x38]',
            'mov x0,sp', 'add x8,sp,#0x60', 'bl @0x1087bf0', 'ldp x0,x30,[sp,#0x80]', 'ldp x20,x1,[sp,#0x90]', 'add sp,sp,#0xa0']
TC = TM = []
if T2:
    # at HC after the walk: x16 = shielder character, x1 -> destination, x15 = matched map unit or 0
    TC = ['ldr x14,[x16,#0x58]', 'cbnz x14,{SK1}', 'b {CT}', ('L', 'SK1'), 'ldr x14,[x14,#8]', 'cbnz x14,{SK2}', 'b {CT}', ('L', 'SK2'), 'mov x13,x16', 'mov x12,x1',
          'adrp x11,0x216b000', 'ldr x11,[x11,#0x488]', 'ldr x11,[x11]']
    TC += TR(['mov x1,#0xc1', 'ldr x2,[x13,#0x28]', 'mov x3,x15', 'mov x17,x14', 'ldr x16,[x12]', 'add x20,x14,#0x120'])
    TC += TR(['mov x1,#0xc2', 'ldr x16,[x11,#8]', 'ldr x2,[x16,#0x100]', 'ldr x3,[x16,#0x160]', 'ldr x17,[x11,#0x28]', 'add x20,x13,#0x50'])
    TC += ['cbnz x15,{SK3}', 'b {CT3}', ('L', 'SK3'), 'ldr x17,[x15,#8]', 'cbnz x17,{SK4}', 'b {CT3}', ('L', 'SK4')] + TR(['mov x1,#0xc3', 'ldr x17,[x15,#8]', 'ldr w2,[x17,#0x1a0]', 'ldr w3,[x15,#0x20]', 'ldr x16,[x15,#0xe8]', 'add x20,x15,#0x60']) + [('L', 'CT3')]
    for tag, off in ((0xc4, 0x100), (0xc5, 0x160)):
        TC += ['ldr x10,[x11,#8]', 'ldr x10,[x10,#%#x]' % off, 'cbnz x10,{SKu%x}' % tag, 'b {CTu%x}' % tag, ('L', 'SKu%x' % tag)] + TR(['mov x1,#%#x' % tag, 'mov x2,x10', 'ldr x3,[x10,#0xe8]', 'ldr x17,[x10,#8]', 'ldr w16,[x10,#0x20]', 'add x20,x10,#0x60']) + [('L', 'CTu%x' % tag)]
    for tag, off in ((0xc6, 0x28), (0xc7, 0x40)):
        TC += ['ldr x10,[x11,#%#x]' % off, 'cbnz x10,{SKc%x}' % tag, 'b {CTc%x}' % tag, ('L', 'SKc%x' % tag), 'ldr x9,[x10,#0x58]', 'cbnz x9,{SKd%x}' % tag, 'b {CTc%x}' % tag, ('L', 'SKd%x' % tag)] + TR(['mov x1,#%#x' % tag, 'mov x2,x10', 'ldr x3,[x9,#8]', 'ldr x17,[x10,#0x28]', 'ldr w16,[x10,#0x60]', 'add x20,x10,#0x50']) + [('L', 'CTc%x' % tag)]
    TC += [('L', 'CT')]
    # at HM with p != 0 and p < 1 (x0 = mover, x16 = character): the position as pulled this frame, p, the node, the offset
    TM = ['fmov s18,#1.0', 'fcmp s16,s18', 'b.lt {SKp}', 'b {MT}', ('L', 'SKp'), 'ldr x14,[x16,#0x58]', 'cbnz x14,{SK5}', 'b {MT}', ('L', 'SK5'), 'ldr x14,[x14,#8]', 'cbnz x14,{SK6}', 'b {MT}', ('L', 'SK6'), 'mov x13,x16', 'mov x12,x0'] + TR(
          ['mov x1,#0xd0', 'ldr x2,[x13,#0x28]', 'ldr w3,[x12,#0x44]', 'mov x17,x14', 'ldr x16,[x12,#0x48]', 'add x20,x14,#0x128']) + [
          ('L', 'MT')]
# 2026-12-12 (owner: "make the pathing better so the guarding unit does not walk through the guarded unit before and after guarding"):
# the step was a straight line from the shielder's tile to the spot in front of the ally, which crosses the ally when the shielder
# starts behind or beside him. Now the path is an arc: besides offset * d|p| the position gets perp * k * d f(|p|), f(a) = 4a(1-a)
# (0 at both ends, 1 half way), perp = the offset turned by 90 degrees (-dz, dx). k = +-ARC, signed by HC so that the arc bulges to
# the side away from the ally (cross product of the offset with ally - start; ally exactly on the line: one fixed side). k is kept
# in a spare word of the mod's data area (ARCG; one guard scene at a time). The way back runs the same arc in reverse. ARC is a
# first value (bulge = 0.375 x the step length, about 2.5 for a step of one tile plus the guard distance), not measured.
_mo = struct.unpack_from('<I', mem, 4)[0]; assert _mo + struct.unpack_from('<I', mem, _mo + 12)[0] == 0x22b3d08 and 0x22b3f00 <= ARCG < 0x22b3fa8   # after the bss end, same page (as duel_code.py's G / G2, which end below 0x22b3f00)
POS = ['ldp s17,s18,[x16,#0x28]', 'ldp s19,s20,[x0,#0x48]', 'fmadd s17,s19,s16,s17', 'fmadd s18,s20,s16,s18',
       'ldr s22,[x0,#0x44]', 'fabs s22,s22', 'fadd s22,s22,s22', 'fsub s22,s22,s16', 'fmov s23,#1.0', 'fsub s22,s23,s22', 'fmul s22,s22,s16',
       'fmov s23,#4.0', 'fmul s22,s22,s23', 'adrp x17,%#x' % (ARCG & ~0xfff), 'ldr s23,[x17,#%#x]' % (ARCG & 0xfff), 'fmul s22,s22,s23',
       'fmul s23,s20,s22', 'fsub s17,s17,s23', 'fmadd s18,s19,s22,s18', 'stp s17,s18,[x16,#0x28]']
ARCS = ['ldr w17,[x16,#0x60]', 'sub w17,w17,#2', 'adrp x9,0x216b000', 'ldr x9,[x9,#0x488]', 'ldr x9,[x9]', 'add x17,x17,x17,lsl #1',
        'add x9,x9,x17,lsl #3', 'ldr x9,[x9,#0x28]', 'fmov s23,#%s' % ARC, 'cbz x9,{AR1}', 'ldp s20,s21,[x9,#0x28]', 'fsub s20,s20,s18',
        'fsub s21,s21,s19', 'fmul s22,s16,s21', 'fmul s20,s17,s20', 'fsub s22,s22,s20', 'fcmp s22,#0.0', 'b.lt {AR1}', 'fneg s23,s23',
        ('L', 'AR1'), 'adrp x9,%#x' % (ARCG & ~0xfff), 'str s23,[x9,#%#x]' % (ARCG & 0xfff)]
# 2026-12-12 (owner: "the guarding unit is always in the running state where he should already be in the guarding spot when enemy
# attacks -> then enter return animation to walk or run back to his tile"). Read: the game's GuardLoop for the guard is played by
# ActionCoGuard's update only in a frame where it sees mover state 3; the mover's own state-3 handler (0x10897B0) counts +0x40 down
# and sets state 0, so that frame can be missed (order of the two updates across characters not read). Now the hooks play the
# motions themselves (0x1097FC0(animation [char+0x170], motion hash, blend, -1, speed 1), as the game calls it): HC plays the run
# motion 0x33D65CB7 (what the game's mover start 0x10892A0 plays) and faces the shielder along the step; the step in takes about
# 0.125 s (rate 8, was 4); at p = 1 HM plays GuardLoop 0x6C4E9EC9; on the first frame of the way back (p = -1) HM plays the run
# motion and faces him toward his tile; when he is back HM plays the run-stop motion 0x0723D4B8 (what 0x10897B0 plays after a
# run) and faces him forward again. Facing = the unit vector at char +0x30 / +0x34 (as 0x1089B80 writes it for time 0).
_fn = [0]
def FACE(neg):   # x0 = mover, x16 = character: facing = +- the step offset, normalised; uses s19-s22
    _fn[0] += 1; L = 'FC%d' % _fn[0]
    return ['ldp s19,s20,[x0,#0x48]', 'fmul s21,s19,s19', 'fmadd s21,s20,s20,s21', 'fsqrt s21,s21', 'fmov s22,#0.125', 'fcmp s21,s22', 'b.lt {%s}' % L,
            'fdiv s19,s19,s21', 'fdiv s20,s20,s21'] + (['fneg s19,s19', 'fneg s20,s20'] if neg else []) + ['stp s19,s20,[x16,#0x30]', ('L', L)]
# 10981F4 / 1098478 / 1098534 / 1098630 propagate s2 to animation tracks.
# Hold the Protect GuardLoop pose only, including its mounted tracks.
def PLAY(h, blend):   # x16 = character; clobbers x0, x1, x30 and the caller-saved registers
    return ['ldr x0,[x16,#0x170]', 'movz w1,#%#x' % (h & 0xffff), 'movk w1,#%#x,lsl #16' % (h >> 16)] + (
            ['fmov s0,#%s' % blend] if isinstance(blend, float) else ['movz w17,#%#x' % (blend & 0xffff), 'movk w17,#%#x,lsl #16' % (blend >> 16), 'fmov s0,w17']) + [
            'fmov s1,#-1.0', 'fmov s2,wzr' if h == 0x6c4e9ec9 else 'fmov s2,#1.0', 'bl @0x1097fc0']
_ff = [0]
def FFOE():   # x16 = character (slot 2 / 3): facing = unit vector to the opposing main character (slot 3 - slot); uses x11, x12, x17, s19-s22
    _ff[0] += 1; L = 'FF%d' % _ff[0]
    return ['ldr w17,[x16,#0x60]', 'mov w12,#3', 'sub w12,w12,w17', 'adrp x11,0x216b000', 'ldr x11,[x11,#0x488]', 'ldr x11,[x11]', 'cbz x11,{%s}' % L,
            'add x12,x12,x12,lsl #1', 'add x12,x11,x12,lsl #3', 'ldr x12,[x12,#0x28]', 'cbz x12,{%s}' % L,
            'ldp s19,s20,[x12,#0x28]', 'ldp s21,s22,[x16,#0x28]', 'fsub s19,s19,s21', 'fsub s20,s20,s22', 'fmul s21,s19,s19', 'fmadd s21,s20,s20,s21',
            'fsqrt s21,s21', 'fmov s22,#0.125', 'fcmp s21,s22', 'b.lt {%s}' % L, 'fdiv s19,s19,s21', 'fdiv s20,s20,s21', 'stp s19,s20,[x16,#0x30]', ('L', L)]
_al = [0]
def ALLY():   # Original tile plus progress times the slide, even if the map reset the node.
    _al[0] += 1; L = 'AL%d' % _al[0]
    return ['adrp x9,%#x' % (PIN & ~0xfff), 'add x9,x9,#%#x' % (PIN & 0xfff), 'ldr x10,[x9,#8]', 'cbz x10,{%s}' % L,
            'ldp s17,s18,[x9,#0x18]', 'ldp s19,s20,[x9,#0x10]', 'ldr s21,[x0,#0x44]',
            'fmadd s17,s19,s21,s17', 'fmadd s18,s20,s21,s18', 'stp s17,s18,[x10,#0x28]',
            'stp s17,s18,[x9]', ('L', L)]
FIXR = ['movz w17,#%#x' % (STEPF & 0xffff), 'movk w17,#%#x,lsl #16' % (STEPF >> 16), 'fmov s17,w17']
chk(0x1097fc0, 'pacibsp'); chk(0x10893ac, 'bl #0x1097fc0'); chk(0x1089818, 'bl #0x1097fc0'); chk(0x1129d08, 'bl #0x1097fc0'); chk(0x1089ce0, 'stp s2, s0, [x8, #0x30]')
CJ, MJ = 'CJ', 'MJ'   # --trace2: near labels that jump on (a cbz / b.cond reaches only 1 MB)
C += [('L', 'HC')] + MK(CJ) + ['ldr x16,[x0,#8]', 'cbz x16,{%s}' % CJ, 'ldr w17,[x16,#0x60]', 'cmp w17,#2', 'b.lo {%s}' % CJ] + ['b {CG}', ('L', 'CJ'), 'b {C0}', ('L', 'CG')] + [
      'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cmp w10,#2', 'b.ne {CP2}', 'mov w10,#3', 'str w10,[x9,#%#x]' % (PLG & 0xfff),
      'str wzr,[x0,#0x28]', 'b @0x11299ac', ('L', 'CP2'),
      'ldr s16,[x0,#0x44]', 'fmov s18,#1.0', 'fcmp s16,s18', 'b.ge {CPL}', 'b {CN}', ('L', 'CPL')] + LG0('C', ['ldr w10,[x16,#0x28]', 'ldr w11,[x16,#0x2c]', 'adrp x9,%#x' % (PIN & ~0xfff), 'add x9,x9,#%#x' % (PIN & 0xfff), 'ldr x13,[x9,#8]', 'mov w12,#0', 'cbz x13,{CL1}', 'ldr w12,[x13,#0x28]', 'ldr w13,[x13,#0x2c]', ('L', 'CL1')]) + [
      'movz w17,#0xbe77', 'movk w17,#0x3f7f,lsl #16', 'str w17,[x0,#0x44]', 'str wzr,[x0,#0x28]', 'b @0x11299ac',
      ('L', 'CN'), 'ldp s16,s17,[x1]', 'ldp s18,s19,[x16,#0x28]', 'fsub s16,s16,s18', 'fsub s17,s17,s19', 'stp s16,s17,[x0,#0x48]'] + ARCS + FACE(False) + [
      'movz w17,#0x126f', 'movk w17,#0x3a83,lsl #16', 'str w17,[x0,#0x44]', 'str wzr,[x0,#0x28]'] + (['mov x15,xzr'] if T2 else []) + (HIDE if TB else WALK('c', False, SETF) if TA else WALK('c', True, SETF, T2)) + (['mov x7,x30', 'bl {TCS}', 'mov x30,x7'] if T2 else []) + PLAY(0x33d65cb7, -1.0) + ['b @0x11299ac',
      ('L', 'C0'), 'bl @0x10892a0', 'b @0x11299ac',
      ('L', 'HM')] + MK(MJ) + ['ldr x16,[x0,#8]', 'cbz x16,{%s}' % MJ, 'ldr w17,[x16,#0x60]', 'cmp w17,#2', 'b.hs {MGx}', 'b {MA}', ('L', 'MGx'),
      # The per-scene flag owns setup. Native mover fields can still contain
      # a previous motion when another attack immediately follows a block.
      'adrp x9,%#x' % (PLG & ~0xfff),'ldr w10,[x9,#%#x]' % (PLG & 0xfff),
      'ldr s16,[x0,#0x44]','cbnz w10,{MGo}','b {MPL}', ('L', 'MGo'),'fcmp s16,#0.0','b.eq {MJ}'] + ['b {MG}', ('L', 'MJ'), 'b {M0}', ('L', 'MG')] + ((['adrp x11,%#x' % (CNT3 & ~0xfff), 'ldr w12,[x11,#%#x]' % (CNT3 & 0xfff), 'add w12,w12,#1', 'str w12,[x11,#%#x]' % (CNT3 & 0xfff), 'tst w12,#7', 'b.ne {MGq}'] + LG('G', ['ldr w10,[x16,#0x28]', 'ldr w11,[x16,#0x2c]', 'ldr w12,[x0,#0x44]', 'adrp x13,%#x' % (PLG & ~0xfff), 'ldr w13,[x13,#%#x]' % (PLG & 0xfff), 'ldr w9,[x16,#0x60]', 'bfi w13,w9,#8,#8', 'ldr w9,[x0,#0x28]', 'bfi w13,w9,#16,#8']) + [('L', 'MGq'), 'ldr s16,[x0,#0x44]']) if LOGON else []) + (['mov x7,x30', 'bl {TMS}', 'mov x30,x7', 'ldr x16,[x0,#8]', 'ldr s16,[x0,#0x44]'] if T2 else []) + [
      'ldr x17,[x16,#0x50]', 'cbz x17,{MJ}', 'ldr x17,[x16,#0x58]', 'cbz x17,{MJ}', 'ldr x17,[x17,#0x130]', 'ldr s17,[x17,#0x10]'] + HIDS(0x40, 'TC1') + [
      'movz w17,#0xab85', 'movk w17,#0x3c88,lsl #16', 'fmov s18,w17', 'fmul s17,s17,s18', 'fmov s18,#8.0', 'fmul s17,s17,s18',
      'fcmp s16,#0.0', 'b.lt {MN}',
      'fmov s18,#1.0', 'fcmp s16,s18', 'b.ge {MH}',
      'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cmp w10,#2', 'b.lo {MFr}'] + FIXR + [
      # Initial foe distance, before either character moves. Faster approach
      # at 1/8 per tick (8 ticks to clamp), only for adjacent threats.
      'ldr s19,[x9,#%#x]' % (DIST & 0xfff), 'fmov s20,#6.0', 'fcmp s19,s20', 'b.hi {MFr}', 'fmov s17,#0.125',
      ('L', 'MFr'),   # 2026-12-14 owner: "make proper running animation to the position instead" (was rate 1.0: on the spot in one frame)
     
      'fmov s21,s16', 'fadd s16,s16,s17', 'fcmp s16,s18', 'b.lt {MS}',
      'fmov s16,s18', 'str s16,[x0,#0x44]', 'fsub s16,s16,s21', 'cmp w10,#2', 'b.lo {MFe}', 'b.ne {MF3}',
      ('L','FinishOpening'),
      # 2026-12-13 pre-place step done before the guard action started: hold the guard pose, no mover state 3
      'mov w10,#1', 'str w10,[x9,#%#x]' % (PLG & 0xfff)] + ['bl {StepToBlock}', 'bl {ALLYS}', 'bl {FFOES}'] + PLAY(0x6c4e9ec9, 0x3e2aaaab) + ['b @0x108964c',
      ('L', 'MF3'), 'mov w10,#1', 'str w10,[x9,#%#x]' % (PLG & 0xfff), 'bl {StepToBlock}', 'bl {ALLYS}', 'bl {FFOES}', 'mov w17,#3',
      'str w17,[x0,#0x28]'] + PLAY(0x6c4e9ec9, 0x3e2aaaab) + ['b @0x108964c',
      ('L', 'MFe'), 'mov w17,#3', 'str w17,[x0,#0x28]'] + HIDS(0x28, 'TC2') + POS + PLAY(0x6c4e9ec9, 0x3e2aaaab) + ['b @0x108964c',
      ('L', 'MS'), 'str s16,[x0,#0x44]', 'fsub s16,s16,s21', 'cmp w10,#2', 'b.lo {MP}', 'bl {ALLYS}', 'bl {StepToBlock}', 'b @0x108964c',
      ('L', 'MN'), 'fmov s18,#-1.0', 'fcmp s16,s18', 'b.ne {MNa}'] + FACE(True) + ['movz w17,#0xbe77', 'movk w17,#0xbf7f,lsl #16', 'str w17,[x0,#0x44]'] + PLAY(0x33d65cb7, -1.0) + ['b @0x108964c',
      ('L', 'MNa')] + FIXR + [ 'fmov s21,s16', 'fadd s16,s16,s17', 'fcmp s16,#0.0', 'b.lt {MN1}', 'str wzr,[x0,#0x44]', 'fmov s16,s21'] + POS + WALK('m', True, CLRF) + FACE(False) + PLAY(0x0723d4b8, 0.5) + ['b @0x108964c',
      ('L', 'MN1'), 'str s16,[x0,#0x44]', 'fsub s16,s21,s16',
      ('L', 'MP')] + POS + [
      ('L', 'M0'), 'ldr w8,[x0,#0x28]', 'b @0x1089544',
      # 2026-12-14 (Eden log FWG, owner's save: guard on the spot at p = 1, then within 0.7 s carried 3-4 units to the stepped-back
      #  ally's side before the foe's strike, so he stood behind her; owner: "tobias has trouble running into the position"): once
      #  the step is done (p >= 1) and the pre-place ran (PLG set), the guard's position = ORIG (the ally's spot) every frame.
      ('L', 'MH'), 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{MJ}',
      'adrp x9,%#x' % (ORIG & ~0xfff), 'add x9,x9,#%#x' % (ORIG & 0xfff), 'ldr d17,[x9]', 'str d17,[x16,#0x28]', 'b {HoldMover}',
      ]
# 2026-12-13 (owner video: "units are just teleporting, they don't have walking animations ... I want it so the guard unit is
#  already at the ally's position at the enemy round start, and the ally is in the back by 10 spaces"; frames 9.2-13 s: the guard ran
#  in and the ally slid back over 0.5 s on screen, and between strikes the guard slid back to his tile and in again): the pre-place
#  step now completes on the next frame (rate 1.0 instead of STEPF, no run clip), BACK = 10.0, and HQ no longer starts the way back
#  (p stays 1: the guard holds the spot for the rest of the scene; later strikes take HC's p >= 1 path, no step). Previous version
#  /tmp only (shield_scene_code.py of commit c631bc2).
C2 = [('L', 'MPL')] + LG('E', ['adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'mov w11,w17', 'ldr w12,[x16,#0x28]', 'ldr w13,[x16,#0x2c]']) + ['adrp x9,%#x' % (PLG & ~0xfff),  # HM already checked PLG
      'adrp x11,0x216b000', 'ldr x11,[x11,#0x488]', 'ldr x11,[x11]', 'cbz x11,{MPJ}',
      'sub w10,w17,#2', 'add x10,x10,x10,lsl #1', 'add x10,x11,x10,lsl #3', 'ldr x10,[x10,#0x28]', 'cbz x10,{MPJ}',
      'mov w12,#3', 'sub w12,w12,w17', 'add x12,x12,x12,lsl #1', 'add x12,x11,x12,lsl #3', 'ldr x12,[x12,#0x28]', 'cbz x12,{MPJ}',
      'ldp s20,s21,[x10,#0x28]', 'ldp s22,s23,[x12,#0x28]', 'fsub s22,s22,s20', 'fsub s23,s23,s21',
      'fmul s16,s22,s22', 'fmadd s16,s23,s23,s16', 'fsqrt s16,s16', 'fmov s17,#0.5', 'fcmp s16,s17', 'b.lt {MPJ}',
      'fdiv s22,s22,s16', 'fdiv s23,s23,s16', 'stp s22,s23,[x16,#0x30]', 'str s16,[x9,#%#x]' % (DIST & 0xfff), 'fmov s24,s16',
      'ldp s18,s19,[x16,#0x28]', 'fsub s16,s20,s18', 'fsub s17,s21,s19', 'stp s16,s17,[x0,#0x48]',
      'mov w11,#2', 'str w11,[x9,#%#x]' % (PLG & 0xfff)] + RTE + ['movz w17,#0x126f', 'movk w17,#0x3a83,lsl #16', 'str w17,[x0,#0x44]'] + [   # w11: x10 still holds the ally (2026-12-12 log: it was overwritten with 1, so the ally never moved)
      # RTE leaves the enemy direction in s22/s23.
      # Side guard and vertical attack in either orientation. Preserve the
      # block point and lateral camera offset. Only the ally steps farther.
      'mov x15,x10', 'bl {GuardGap}','fmul s20,s22,s18', 'fmul s21,s23,s18',
      'fmsub s20,s26,s23,s20', 'fmadd s21,s26,s22,s21',
      'ldp s16,s17,[x15,#0x28]', 'adrp x9,%#x' % (PIN & ~0xfff), 'add x9,x9,#%#x' % (PIN & 0xfff), 'stp s16,s17,[x9]', 'stp s16,s17,[x9,#0x18]', 'str x15,[x9,#8]', 'stp s20,s21,[x9,#0x10]'] + LG('F', ['ldr w10,[x12,#0x28]', 'ldr w11,[x12,#0x2c]', 'mov x12,x16', 'mov x13,x15']) + LG('P', ['ldr w10,[x16,#0x28]', 'ldr w11,[x16,#0x2c]', 'ldr w12,[x15,#0x28]', 'ldr w13,[x15,#0x2c]']) + CAMERA_HIDE + [
      # Side-on adjacent attacks can cut directly to impact. Use the final
      # block on the first update. s27 = signed dot product from RTE.
      'fmov s17,#6.0','fcmp s24,s17','b.hi {RunOpening}',
      'fabs s27,s27','fmov s17,#1.0','fcmp s27,s17','b.hs {RunOpening}',
      'str s17,[x0,#0x44]','adrp x9,%#x' % (PLG & ~0xfff),
      ('L','OpenNow'),'b @0x108964c',('L','RunOpening')] + FACE(False) + PLAY(0x33d65cb7, -1.0) + ['b @0x108964c',   # 2026-12-14: run clip for the step in (0.5 s, FIXR in HM)
      ('L', 'MPJ'), 'ldr w8,[x0,#0x28]', 'b @0x1089544',
      # MA (owner 2026-12-12 test: "guarding unit is overlapping with guard target": the ally's one-time move did not hold): every frame,
      # in the pinned ally's own mover update, its position = the pinned (x, z) while the pre-place flag is set; then the original update.
      ('L', 'MA'), 'adrp x9,%#x' % (PIN & ~0xfff), 'add x9,x9,#%#x' % (PIN & 0xfff), 'ldr x10,[x9,#8]', 'cmp x10,x16', 'b.ne {%s}' % ('MB' if LOGON else 'MPJ'),
      'adrp x10,%#x' % (PLG & ~0xfff), 'ldr w10,[x10,#%#x]' % (PLG & 0xfff), 'cbz w10,{MPJ}'] + (['adrp x11,%#x' % (CNT & ~0xfff), 'ldr w12,[x11,#%#x]' % (CNT & 0xfff), 'add w12,w12,#1', 'str w12,[x11,#%#x]' % (CNT & 0xfff), 'tst w12,#7', 'b.ne {MAs}'] + LG('A', ['ldr w10,[x16,#0x28]', 'ldr w11,[x16,#0x2c]', 'ldr w13,[x0,#0x28]']) + ['adrp x9,%#x' % (PIN & ~0xfff), 'add x9,x9,#%#x' % (PIN & 0xfff), ('L', 'MAs')] if LOGON else []) + ['ldr d16,[x9]', 'str d16,[x16,#0x28]', 'b {MPJ}'] + ([('L', 'MB'), 'adrp x10,%#x' % (PLG & ~0xfff), 'ldr w10,[x10,#%#x]' % (PLG & 0xfff), 'cbz w10,{MPJ}', 'ldr w10,[x0,#0x28]', 'cmp w10,#1', 'b.ne {MPJ}'] + LG('B', ['ldr w10,[x16,#0x28]', 'ldr w11,[x16,#0x2c]', 'ldr w12,[x0,#0x28]', 'ldr w13,[x0,#0x40]']) + ['b {MPJ}'] if LOGON else [])   # the window 0x1000000-0x1400000 is full: C2 goes to its own window
C += [
      ('L', 'HQ'), 'mov w10,#0x20a8', 'ldr x16,[x0]', 'adrp x17,0x2045000', 'add x17,x17,#0x6d8', 'cmp x16,x17', 'b.ne {Q0}',
      'ldr s16,[x8,#0x2a4]', 'fcmp s16,#0.0', 'b.le {Q0}', 'adrp x17,%#x' % (PIN & ~0xfff), 'str xzr,[x17,#%#x]' % ((PIN + 8) & 0xfff),
      ('L', 'Q0'), 'b @0x1128e38']
# HS2: HQ frees the ally for its counter but the guard holds position.
# Skipping only the mover left BackStep playing in place. Finish this action
# via the game's own no-step transition before starting GuardLoop so the
# queue never waits for a looping motion to end. Keep the native eligibility
# checks and the authenticated tail call, skipping BackStep's speed write.
chk(0x1128f38, 'ldr w8, [x0, #0x10]'); chk(0x1128f60, 'ret')
chk(0x1129130, 'ldp x22, x21, [sp, #0x20]'); chk(0x1129144, 'ldp x29, x30, [sp, #0x10]')
chk(0x1129158, 'ldr x8, [x19, #8]'); chk(0x112916c, 'b #0x1097fc0')
HOLD = [('L', 'HoldGuard'), 'ldr x16,[x19,#8]', 'ldr w17,[x16,#0x60]',
        'sub w17,w17,#2', 'cmp w17,#1', 'b.hi {OldStep}',
        'ldr s16,[x16,#0x2a4]', 'fcmp s16,#0.0', 'b.le {OldStep}',
        'mov x0,x19', 'bl @0x1128f38', 'ldp x22,x21,[sp,#0x20]',
        'movz w1,#0x9ec9', 'movk w1,#0x6c4e,lsl #16',
        'movz w9,#0xaaab', 'movk w9,#0x3e2a,lsl #16', 'fmov s0,w9',
        'fmov s1,#-1.0', 'fmov s2,wzr', 'ldp x29,x30,[sp,#0x10]', 'b @0x1129158',
        ('L', 'OldStep'), 'b @0x1129128']
# Once placed, never hand an active mover back to 1089544. Its three
# paths write position *after* MH pins it (1089720, 1089648, 10898DC).
# Preserve state 3 for one queue update (1129C00), then settle to idle.
# Check the current motion just as 10897EC does. Leave damage and other
# non-travel motions alone. The enclosing HM already checked the scene,
# partner slot, completed placement and PLG. The approach never enters MH.
chk(0x10897f4,'mov w9, #0x4faf')
chk(0x10897f8,'movk w9, #0xbf98, lsl #16')
chk(0x1089818,'bl #0x1097fc0')
chk(0x10897ec,'ldr w8, [x0, #0x78]')
chk(0x1129c00,'ldr w8, [x21, #0x288]')
chk(0x108964c,'ldr x19, [sp, #0x10]')
# Absolute quadratic arc from the guard's initial tile to ORIG. Native
# movement must not apply a second displacement after this frame.
STEPBLOCK = [('L','StepToBlock'),'adrp x9,%#x' % (ORIG & ~0xfff),
         'add x9,x9,#%#x' % (ORIG & 0xfff),'ldp s17,s18,[x9]',
         'ldp s19,s20,[x0,#0x48]','ldr s21,[x0,#0x44]','fmov s22,#1.0',
         'fsub s22,s22,s21','fmsub s17,s19,s22,s17','fmsub s18,s20,s22,s18',
         'fmul s22,s22,s21','fmov s23,#4.0','fmul s22,s22,s23',
         'adrp x9,%#x' % (ARCG & ~0xfff),'ldr s23,[x9,#%#x]' % (ARCG & 0xfff),
         'fmul s22,s22,s23','fmsub s17,s20,s22,s17','fmadd s18,s19,s22,s18',
         'stp s17,s18,[x16,#0x28]','ret']
HOLD += [('L','HoldMover'),'ldr w8,[x0,#0x28]','cbz w8,{HoldMotion}',
         'cmp w8,#3','mov w9,#3','csel w9,wzr,w9,eq','str w9,[x0,#0x28]',
         'str wzr,[x0,#0x40]','str wzr,[x0,#0x2c]',
         ('L','HoldMotion'),'ldr x9,[x16,#0x170]','cbz x9,{HoldDone}',
         'ldr w8,[x9,#0x78]','movz w9,#0x5cb7','movk w9,#0x33d6,lsl #16',
         # Arrival already requested GuardLoop. If still running, use
         # the native stop from 10897E0..1089818 for both travel hashes.
         'cmp w8,w9','b.eq {HoldStop}','movz w9,#0x4faf','movk w9,#0xbf98,lsl #16',
         'cmp w8,w9','b.ne {HoldCheckStep}',('L','HoldStop')] + PLAY(0x0723d4b8,0.5) + [
         'b {HoldDone}',('L','HoldCheckStep'),'movz w9,#0x1873','movk w9,#0x8245,lsl #16',
         'cmp w8,w9','b.ne {HoldDone}',('L','HoldPose')] + PLAY(0x6c4e9ec9,0x3e2aaaab) + [
         ('L','HoldDone'),'b @0x108964c']
# 2026-12-12 (owner: "position the guarding unit at where the guard target is supposed to stand, and move the guard target behind and
# leave at least 3 units space"): MPL now puts the shielder on the ally's own spot and moves the ally BACK units further from the foe
# (its map unit gets bit 27 too, so the map does not put it back; HZ clears it when the scene ends). Previous version
# shield_scene_code.before_swap.py. Below, the first pre-place version:
# 2026-12-12 (owner: "i asked you to put the guarding unit in front of the unit they are guarding at the beginning of enemy combat"):
# pre-place. HM, first frame of a marked scene with p = 0 for the shielder (flag PLG clear; HK clears it when a scene is built):
# spot = ally (slot - 2) + min(SHD, half the way) x the unit vector from the ally to the foe (main slot 3 - slot), the same rule as
# HD; the offset (spot - tile) goes to +0x48 / +0x4C (the way back uses it), the arc sign is set (ARCS), p = 1, he is put on the spot
# in one frame (POS), his map unit gets bit 27, he faces the foe and plays GuardLoop. HC with p >= 1 then sets p = 0.999 and no run:
# the next HM frame reaches p = 1 and does the tested step-end (mover state 3, GuardLoop) for ActionCoGuard. The way back is
# unchanged. If no guard happens in the scene he stays on the spot until the scene ends (HZ clears bit 27). Previous version
# shield_scene_code.before_preplace.py.
chk(0x1129124, 'bl #0x1089b80'); chk(0x1129128, 'ldr x8, [x19, #8]')
C += [('L', 'HS2')] + MK('S2') + ['ldr x16,[x19]', 'adrp x17,0x2045000', 'add x17,x17,#0x6d8', 'cmp x16,x17', 'b.ne {S2}', 'b {HoldGuard}',
      ('L', 'S2'), 'bl @0x1089b80', 'b @0x1129128']
if T2: C += [('L', 'TCS')] + TC + ['ret', ('L', 'TMS')] + TM + ['ret']   # the log subroutines go last so the hooks stay compact
if LOGON:
    LOGB = [('L', 'LOG'), 'stp x29,x30,[sp,#-0xb0]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp x4,x5,[sp,#0x30]',
     'stp x6,x7,[sp,#0x40]', 'stp x8,x14,[sp,#0x50]', 'stp x15,x16,[sp,#0x60]', 'str x17,[sp,#0x70]', 'mrs x14,nzcv', 'str x14,[sp,#0x78]',
     'add x1,sp,#0x80', 'mov w16,#0x46', 'strb w16,[x1],#1', 'mov w16,#0x57', 'strb w16,[x1],#1', 'strb w9,[x1],#1',
     'bl {HEX}', 'mov x10,x11', 'bl {HEX}', 'mov x10,x12', 'bl {HEX}', 'mov x10,x13', 'bl {HEX}',
     'add x0,sp,#0x80', 'mov x1,#39', 'svc #0x27',
     'ldr x14,[sp,#0x78]', 'msr nzcv,x14', 'ldr x17,[sp,#0x70]', 'ldp x15,x16,[sp,#0x60]', 'ldp x8,x14,[sp,#0x50]', 'ldp x6,x7,[sp,#0x40]',
     'ldp x4,x5,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0xb0', 'ret',
     ('L', 'HEX'), 'mov w16,#0x20', 'strb w16,[x1],#1', 'mov w14,#28',
     ('L', 'HXl'), 'lsr w15,w10,w14', 'and w15,w15,#0xf', 'add w16,w15,#0x30', 'add w17,w15,#0x57', 'cmp w15,#10', 'csel w16,w16,w17,lo',
     'strb w16,[x1],#1', 'subs w14,w14,#4', 'b.ge {HXl}', 'ret']
C2 += [('L', 'ALLYS')] + ALLY() + ['ret', ('L', 'FFOES')] + FFOE() + ['ret']
# 2026-12-13 HAP (owner video 14-26-31: "the melee enemy should be able to run up to tobias and hit him without stall"): ActionApproach
# (start 0x107e080, update 0x107ea20, also 0x107ecc0 / 0x10806f0 / 0x1082df0) takes its run-to point from 0x10aebf0 every frame: the
# model position of the scene character in the target's main slot ([info+0xC]; a sub slot 2 / 3 is mapped to its main slot first). With
# the pre-place the ally in that slot stands BACK units behind the shielder, so the run never reached its stop radius and the strike
# fired on the run's time budget (0x107eb0c-0x107eb40). At 0x10aed18 (x19 = that character on all paths): if the pre-place flag is set
# for this scene and the target is a main slot (0 / 1) with a character in its sub slot (slot + 2, the shielder that MPL put on the
# ally's spot), the run-to point (and the stop distance read from it) is the shielder's instead. Read from the code; not tested in game.
chk(0x10aed18, 'stp xzr, xzr, [x20]'); chk(0x10aed1c, 'adrp x8, #0x21e6000')
C4 = [('L', 'HAP'), 'stp xzr,xzr,[x20]', 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{HAPo}',
       # Only redirect an approach against the pinned ally until HQ releases it.
       'ldr x10,[x9,#%#x]' % ((PIN + 8) & 0xfff), 'cmp x10,x19', 'b.ne {HAPo}',
       'ldr w10,[x19,#0x60]', 'cmp w10,#1', 'b.hi {HAPo}', 'ldr x11,[x21]', 'cbz x11,{HAPo}',
       'add w10,w10,#2', 'mov w12,#0x18', 'umaddl x11,w10,w12,x11',
       'ldr x12,[x11,#0x20]', 'cbz x12,{HAPo}', 'ldr x12,[x12,#8]', 'cmn x12,#1', 'b.eq {HAPo}',
       'ldr x12,[x11,#0x28]', 'cbz x12,{HAPo}', 'mov x19,x12',
       ('L', 'HAPo'), 'b @0x10aed1c']
# 2026-12-14 (owner video 15-42: melee foes "running in place" during guarding). Traced in Eden with log builds (FWB / FWW / FWS / FWR):
#  1. the foe's run mover moved its character each frame, but its model stayed on the map tile and 0x108D4E0 (per frame: character <-
#     model, update, model <- character) put the character back: the map units of a marked scene had no bit 27 (the map keeps a unit
#     without it on its tile; 0x7C0F4C sets it on every unit for the game's own map battles). MPL now sets bit 27 on every unit
#     (WALK all, like 0x7C0F4C; HZ already clears it on all units). Log after the fix: the foe ran 27.5,127.5 -> 29.03,129.12.
#  2. there it stopped: game::combat::CombatCharacterObserver (vtable 0x204C368, update 0x1120C70) with scene flag 0x40 (0x1120E08,
#     the dungeon guard set-up our marker turns on) keeps each main character at least 5.5 + both radii from the opposing main
#     character (0x1120F64 -> 0x1121048: push out to that distance), here the pinned ally (7.6 away). HOB at 0x1120E0C: in a marked
#     scene the 0x40 bit is ignored there, so the observer runs its ordinary map-battle rule. Read from the code; tested in Eden 2026-12-14.
chk(0x1120e08, 'ldrb w10, [x9, #0x70]'); chk(0x1120e0c, 'and w10, w10, #0x40'); chk(0x1120e10, 'fcmp s0, s2')
C4 += [('L', 'HOB'), 'and w10,w10,#0x40', 'ldr w11,[x9,#0x74]', 'and w11,w11,#0x80000000', 'cbz w11,{OBo}', 'mov w10,#0', ('L', 'OBo'), 'b @0x1120e10']
# 2026-12-14 HHU / HHS (owner video 15-42: "the enemy's HP bar is not moving even when sofia counterattacks that does damage"; seen in
# Eden 2026-12-14: the foe's bar stayed at 149 through the guard scene, the map then showed 26 damage on it). Read: the per-step HUD
# update 0x108E3A0 (counts the steps per side up to the current one, writes +0xD6 / +0xDC of the HUD window) and the per-frame HUD
# call in 0x108D4E0 (0x108DCE8) send these to game::cmdbtl::CmdBtlWindow ([0x2259978]) when scene flag 0x40 is set, and to
# game::combat::CombatHUDWindow ([0x2211E98], the window a map battle shows) otherwise. In a marked scene the 0x40 bit is ignored at
# both places, so the map battle's window gets them. The game's own guard scenes (no marker) are unchanged.
chk(0x108dce4, 'ldrb w8, [x8, #0x70]'); chk(0x108dce8, 'tbnz w8, #6, #0x108dd08'); chk(0x108e458, 'ldr w9, [x1, #8]'); chk(0x108e468, 'tbnz w20, #6, #0x108e498')
chk(0x108e3bc, 'ldp x8, x19, [x21, #8]'); chk(0x108e3d0, 'ldr w20, [x8, #0x70]'); chk(0x108e480, 'tbnz w20, #6, #0x108e4b0')
HUD = [('L', 'HHU'), 'ldr w9,[x8,#0x74]', 'ldrb w8,[x8,#0x70]', 'and w9,w9,#0x80000000', 'cbz w9,{HUo}', 'and w8,w8,#0xffffffbf', ('L', 'HUo'), 'b @0x108dce8',
       ('L', 'HHS'), 'ldr x9,[x21,#8]', 'ldr w9,[x9,#0x74]', 'and w9,w9,#0x80000000', 'cbz w9,{HHo}', 'and w20,w20,#0xffffffbf', ('L', 'HHo'), 'ldr w9,[x1,#8]', 'b @0x108e45c']
i0 = C.index(('L', 'HM')); i1 = C.index(('L', 'HQ')); C3 = C2; C2 = C[i0:i1]; C = C[:i0] + C[i1:]   # 2026-12-12: the first window is full: HM in 0x1400000-0x1500000, MPL in 0x1500000-0x1600000
GAP = [('L','GuardGap'),'fmov s18,#%s' % -BACK,
      # A ranged foe on the protector's side has a negative projection
      # on guard -> ally. Use the unscaled dot, before lateral sign choice.
      'fmov s19,#6.0','fcmp s24,s19','b.ls {VerticalGap}',
      'fmul s19,s16,s22','fmadd s19,s17,s23,s19',
      'fmov s20,#-0.125','fcmp s19,s20','b.lt {WideGap}',
      ('L','VerticalGap'),
      'fabs s19,s22','fmov s20,#0.125','fcmp s19,s20','b.hs {NormalGap}',
      'fabs s19,s27','fmov s20,#1.0','fcmp s19,s20','b.hs {NormalGap}',
      ('L','WideGap'),'fmov s18,#-6.5',('L','NormalGap'),'ret']
GA6 = fwsw.make_gaps2(gapasm)(0xa00000, 0xaff000); labels6, code6 = GA6.assemble(HIDEW + HG + STEPBLOCK + GAP)   # 2026-12-14 night: HIDEW / HG in 0xA00000.. (0x1500000.. and 0x800000.. are full; 0xA00000.. had 170 free words after duel_code.py)
C3 = [t.replace('{GuardGap}', '@%#x' % labels6['GuardGap']).replace('{HIDEW}', '@%#x' % labels6['HIDEW']) if isinstance(t, str) else t for t in C3]
if LOGON:   # 2026-12-14 night TEMPORARY Eden-only log build: LOG / HEX in the zero page padding after the text segment (0x1A452F0..0x1A46000,
    #  as duel_code.py --dvlog; Eden maps the whole page). Never ship (ObeliskChamber not checked); 0x1500000.. has no room for it.
    GAL = fwsw.make_gaps2(gapasm)(0x1500000, 0x1600000); GAL.G = list(range(0x1a45300, 0x1a45f00, 0x20)); GAL.cap = {a_: 8 for a_ in GAL.G}; GAL.i = 0
    labelsL, codeL = GAL.assemble(LOGB)
    C3 = [t.replace('{LOG}', '@%#x' % labelsL['LOG']) if isinstance(t, str) else t for t in C3]
GA3 = fwsw.make_gaps2(gapasm)(0x1500000, 0x1600000)
if LOGON: GA3.G = GAL.G[GAL.i:]; GA3.cap = GAL.cap; GA3.i = 0   # log build: MPL / MA with their log lines do not fit in 0x1500000..; padding too
labels3, code3 = GA3.assemble(C3)
if LOGON: labels3['LOG'] = labelsL['LOG']; code3.update(codeL)
_h0 = C.index(('L', 'HD')); _h1 = C.index(('L', 'D0')) + 3; assert C[_h1 - 1] == 'b @0x11297fc'
assert not any(isinstance(t, str) and '{LOG}' in t for t in C[_h0:_h1])
C5 = C[_h0:_h1]; del C[_h0:_h1]
C5 += HUD   # 2026-12-14: C4 (0x1100000-0x1400000) is full in the log build
# --log only (2026-12-13 night, owner: melee foes "running in place" during guarding): FWR at 0x107EB1C (ActionApproach update, the
#  run's time budget store) in a pre-placed scene, every 4th frame: runner (x, z), the run-to point x, the budget. Never shipped.
CNT2 = ORIG + 8; assert CNT2 + 4 <= 0x22b3e00
if LOGON:
    chk(0x107eb1c, 'str s0, [x19, #0x2c]'); chk(0x107eb20, 'ldp s4, s5, [x8, #0x28]')
    C4 += [('L', 'HRL'), 'str s0,[x19,#0x2c]', 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{HRo}',
           'adrp x11,%#x' % (CNT2 & ~0xfff), 'ldr w12,[x11,#%#x]' % (CNT2 & 0xfff), 'add w12,w12,#1', 'str w12,[x11,#%#x]' % (CNT2 & 0xfff),
           'tst w12,#3', 'b.ne {HRo}', 'ldr w10,[x8,#0x28]', 'ldr w11,[x8,#0x288]', 'ldr w12,[x8,#0x2a0]', 'fmov w13,s0', 'mov w9,#0x52', 'bl {LOG}',
           ('L', 'HRo'), 'b @0x107eb20']
    # 2026-12-13 night trace 3: who puts the runner back? HSY at 0x1087440 (model -> character sync, a leaf): caller, char x, model x,
    #  mover state; HMV at 0x1089724 (just after the run mover's position write): char x, z, delta x (s1 - old)
    chk(0x1087440, 'ldr x8, [x0, #0x50]'); chk(0x1089724, 'ldr w8, [x19, #0x2c]')
    TR3 = False   # trace 3 hooks (HSY / HMV): answered (0x108D4E0's model -> character sync puts the runner back); off to free C4 space
    if TR3: C4 += [('L', 'HSY'), 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{SYo}', 'ldr w10,[x0,#0x288]', 'cmp w10,#1', 'b.ne {SYo}',
           'ldr x8,[x0,#0x58]', 'cbz x8,{SYo}', 'ldr x8,[x8,#8]', 'cbz x8,{SYo}', 'mov x15,x30', 'mov x10,x30', 'ldr w11,[x0,#0x28]', 'ldr w12,[x8,#0x130]', 'ldr w13,[x0,#0x288]', 'mov w9,#0x53', 'bl {LOG}', 'mov x30,x15',
           ('L', 'SYo'), 'ldr x8,[x0,#0x50]', 'b @0x1087444',
           ('L', 'HMV'), 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{MVo}', 'ldr w10,[x20,#0x28]', 'ldr w11,[x20,#0x2c]', 'fmov w12,s1', 'fmov w13,s0', 'mov w9,#0x56', 'mov x15,x30', 'bl {LOG}', 'mov x30,x15',
           ('L', 'MVo'), 'ldr w8,[x19,#0x2c]', 'b @0x1089728']
    chk(0x108da0c, 'b #0x108da14'); chk(0x108da78, 'b #0x108da80')
    TR4 = False   # trace 4 hooks (HW0 / HW1): answered (the model did take the character's position; the map put it back); off to free C4 space
    for _n, _r in (('W0', 0x108da14), ('W1', 0x108da80)) if TR4 else ():   # after the model <- character write of scene slot entries 0 / 1 (0x108d4e0)
        C4 += [('L', 'H' + _n), 'adrp x9,%#x' % (PLG & ~0xfff), 'ldr w10,[x9,#%#x]' % (PLG & 0xfff), 'cbz w10,{%so}' % _n, 'ldr w10,[x20,#0x288]', 'cmp w10,#1', 'b.ne {%so}' % _n,
               'ldr x8,[x20,#0x58]', 'cbz x8,{%so}' % _n, 'ldr x8,[x8,#8]', 'cbz x8,{%so}' % _n, 'ldr w10,[x20,#0x28]', 'ldr w11,[x8,#0x130]', 'ldr w12,[x8,#0x138]', 'ldr w13,[x20,#0x2c]', 'mov w9,#0x57', 'bl @%#x' % labels3['LOG'],
               ('L', _n + 'o'), 'b @%#x' % _r]
    C4 = [t.replace('{LOG}', '@%#x' % labels3['LOG']) if isinstance(t, str) else t for t in C4]   # 2026-12-13 eve: HD with its ORIG path did not fit in 0x1000000-0x1100000 (nor beside HAP): own window 0x800000-0x900000 (no script in the code ORDER uses it; 16 free gaps, 2026-12-13)
GA4 = fwsw.make_gaps2(gapasm)(0x1100000, 0x1400000); GA4.G = [g for g in GA4.G if not any(g <= x < g + 4 * GA4.cap[g] for x in code3)]
if LOGON: GA4.G = GA3.G[GA3.i:]; GA4.cap = GAL.cap; GA4.i = 0   # log build: C4 with HRL in the padding too
if not LOGON:
    split = C4.index("b @0x10aed1c") + 1
    C5 += C4[:split]
    C4 = C4[split:]
labels4, code4 = GA4.assemble(C4)
GA5 = fwsw.make_gaps2(gapasm)(0x800000, 0x900000); labels5, code5 = GA5.assemble(C5); assert not set(code5) & (set(code3) | set(code4) | set(code6))   # HAP: 0x1500000-0x1600000 is full; not 0x1600000-0x1a00000 (duel_code.py fills it, its stubs then ran out of branch range)
C2 = [t.replace('b {MPL}', 'b @%#x' % labels3['MPL']).replace('b {MA}', 'b @%#x' % labels3['MA']).replace('{ALLYS}', '@%#x' % labels3['ALLYS']).replace('{FFOES}', '@%#x' % labels3['FFOES']) if isinstance(t, str) else t for t in C2]
if LOGON:
    C = [t.replace('{LOG}', '@%#x' % labels3['LOG']) if isinstance(t, str) else t for t in C]
    C2 = [t.replace('{LOG}', '@%#x' % labels3['LOG']) if isinstance(t, str) else t for t in C2]
# 1086AFC updates movement, then 1086B40 or 1089B68 can overwrite
# the facing at character+30. Both paths join at 1086B50 with x19
# still the character and the caller's LR saved until 1086B58.
# Track the opposing main slot after the turn, not the countering ally.
chk(0x1086b40, 'stp s0, s1, [x8, #0x30]')
chk(0x1089b68, 'stp s0, s1, [x8, #0x30]')
chk(0x1086b50, 'add x0, x19, #0x1f0')
chk(0x1086b58, 'ldp x29, x30, [sp, #0x10]')
FACING = [('L','HoldFacing'),'ldr w9,[x19,#0x60]','sub w10,w9,#2',
         'cmp w10,#1','b.hi {FacingDone}'] + MK('FacingDone') + [
         'adrp x10,%#x' % (PLG & ~0xfff),'ldr w10,[x10,#%#x]' % (PLG & 0xfff),
         'cmp w10,#1','b.ne {FacingDone}','ldr s16,[x19,#0x2a4]',
         'fcmp s16,#0.0','b.le {FacingDone}',
         # Validate the enemy handle as in 1087A04 before using FFOES.
         'adrp x10,0x216b000','ldr x10,[x10,#0x488]','ldr x10,[x10]',
         'mov w11,#3','sub w11,w11,w9','mov w12,#0x18','umaddl x10,w11,w12,x10',
         'ldr x11,[x10,#0x20]','cbz x11,{FacingDone}','ldr x11,[x11,#8]',
         'cmn x11,#1','b.eq {FacingDone}','mov x16,x19','bl @%#x' % labels3['FFOES'],
         ('L','FacingDone'),'add x0,x19,#0x1f0','b @0x1086b54']
# Placement can precede the native zoom and map nodes can be shown
# again. Recheck from the active protector after the mover each frame,
# from the first frame in mode 3 on (before PLG and the step are done).
n = FACING.index('cmp w10,#1', FACING.index(MK('FacingDone')[-1])) - 2
FACING[n:n] = camera_hide(late=True) + ['ldr w9,[x19,#0x60]']
assert cover(0x1086b50) is None
face_labels, face_code = GA5.assemble(FACING)
assert face_code.keys().isdisjoint(code5)
code5.update(face_code)
# Store node identities only, never load through a cached pointer. HK
# cancels any unfinished blend. HZ arms the two counters in map mode.
# 22b3de8..dff is between HIDF and Repair's 22b3e00.
assert HIDF+4 == 0x22b3de8
chk(0x821158,'ldr q1, [x20, #0x130]')
chk(0x82117c,'str s4, [x20, #0x130]')
chk(0x821194,'mov v1.s[2], v6.s[0]')
RETURN = [('L','ReturnStart'),'mov x29,sp','adrp x9,0x2219000','ldr w9,[x9,#0x380]',
          'cmp w9,#1','b.ne {ReturnSkip}','adrp x9,0x2243000',
          'ldr x9,[x9,#0x630]','cbz x9,{ReturnSkip}','ldrb w9,[x9,#0x4b8]',
          'tst w9,#4','b.ne {ReturnSkip}','adrp x9,0x22b3000',
          'ldr x10,[x9,#0xde8]','cbz x10,{ReturnSkip}',
          'mov w10,#12','orr x10,x10,x10,lsl #32','str x10,[x9,#0xdf8]',
          ('L','ReturnSkip'),'b {Restore}',   # HZ: show the bystanders again, then back to HZ
          # Native v7 holds the map target. Ease out from the rendered
          # position. The final update always writes the exact map target.
          ('L','ReturnFrame'),'ldr q1,[x20,#0x130]','adrp x9,0x22b3000',
          'ldr x10,[x9,#0xdf8]','cbz x10,{ReturnNative}',
          'add x9,x9,#0xde8','ldp x10,x11,[x9]','cmp x20,x10','b.eq {ReturnTick}',
          'cmp x20,x11','b.ne {ReturnNative}','add x9,x9,#4',
          ('L','ReturnTick'),'ldr w10,[x9,#16]','cbz w10,{ReturnNative}',
          'sub w10,w10,#1','str w10,[x9,#16]','cbz w10,{ReturnNative}',
          'add w10,w10,#2','ucvtf s16,w10','fmov s17,#2.0','fdiv s16,s17,s16',
          'fsub v17.4s,v7.4s,v1.4s','fmul v17.4s,v17.4s,v16.s[0]',
          'fadd v7.4s,v1.4s,v17.4s','mov v7.s[3],wzr',
          'fmov s4,s7','mov s5,v7.s[1]','mov s6,v7.s[2]',
          ('L','ReturnNative'),'b @0x82115c',
          ('L','ReturnReset'),'adrp x16,0x22b3000','str xzr,[x16,#0xdf8]',
          'str xzr,[x16,#0xde8]','bl {Restore}',('L','ReturnResume'),'nop']
# Restore: x9-x17 only (0x1109898 needs w8). It walks the live army lists, so no node pointer is kept across frames.
RESTORE = [('L','Restore'),'adrp x9,%#x' % (HIDF & ~0xfff),'ldr w10,[x9,#%#x]' % (HIDF & 0xfff),'cbz w10,{RSr}','str wzr,[x9,#%#x]' % (HIDF & 0xfff),
           'adrp x9,0x220a000','ldr x9,[x9,#0x350]','cbz x9,{RSr}','ldr x9,[x9,#0x38]','cbz x9,{RSr}',
           'movz x10,#0x7be0','movk x10,#8,lsl #16','add x9,x9,x10','mov w10,#4','mov w13,#1','movz w17,#%#x' % HMAG,
           ('L','RSA'),'ldr x11,[x9]','add x9,x9,#0x18',
           ('L','RSU'),'cbz x11,{RSN}','ldr x12,[x11,#0xe8]','cbz x12,{RSX}','ldp x14,x15,[x11,#0xf0]',
           ('L','RSS'),'ldrh w16,[x12,#0x126]','cmp w16,w17','b.ne {RSK}','strh wzr,[x12,#0x126]','strb w13,[x12,#0x120]',
           ('L','RSK'),'cmp x14,x15','b.hs {RSX}','ldr x12,[x14],#8','b {RSS}',
           ('L','RSX'),'ldr x11,[x11,#0x1b0]','b {RSU}',
           ('L','RSN'),'subs w10,w10,#1','b.ne {RSA}',('L','RSr'),'ret']
from growth_hooks import assemble as dense_assemble
hold_labels,hold_code = dense_assemble(HOLD+RETURN+RESTORE+HIDEN,gapasm)
code6[labels6['HIDEW']] = b(labels6['HIDEW'],hold_labels['HideNodes'],False)

C = ['bl @%#x' % hold_labels['ReturnStart'] if t=='bl {ReturnStart}' else t for t in C]
assert cover(0x821158) is None
hold_code[0x821158] = b(0x821158,hold_labels['ReturnFrame'],False)
C2 = ['bl @%#x' % labels6['StepToBlock'] if t == 'bl {StepToBlock}' else t for t in C2]
C2 = ['b @%#x' % hold_labels['HoldMover'] if t == 'b {HoldMover}' else t for t in C2]
GA2 = fwsw.make_gaps2(gapasm)(0x1400000, 0x1500000); labels2, code2 = GA2.assemble(C2)
code3[labels3['OpenNow']] = b(labels3['OpenNow'],labels2['FinishOpening'],False)
C = ['b @%#x' % hold_labels['HoldGuard'] if t == 'b {HoldGuard}' else t for t in C]
GA = fwsw.make_gaps2(gapasm)(0x1000000, 0x1100000); labels, code = GA.assemble(C)   # 1 MB: conditional branches reach
assert all(hold_code.keys().isdisjoint(other) for other in (code, code2, code3, code4, code5, code6))
hold_code[hold_labels['ReturnResume']] = b(hold_labels['ReturnResume'],labels['HK'],False)
code.update(hold_code)
code[0x1086b50] = b(0x1086b50, face_labels["HoldFacing"], False)
assert not set(code) & set(code2) and not set(code) & set(code3) and not set(code2) & set(code3)
assert not set(code4) & (set(code) | set(code2) | set(code3))
assert not set(code5) & (set(code) | set(code2) | set(code3) | set(code4))
assert not set(code6) & (set(code) | set(code2) | set(code3) | set(code4))
for d in (code2, code3, code4, code5, code6): code.update(d)
for d in (labels2, labels3, labels4, labels5, labels6): labels.update(d)
assert cover(0x1109898) is None and cover(0x10f5490) is None and cover(0x11290fc) is None and cover(0x11295f0) is None
code[0x1109898] = b(0x1109898, hold_labels['ReturnReset'], False); code[0x10f5490] = b(0x10f5490, labels['HZ'], False); code[0x11290fc] = b(0x11290fc, labels['HS'], False); code[0x11295f0] = b(0x11295f0, labels['HW'], False); new = {}
assert cover(0x11297f8) is None; code[0x11297f8] = b(0x11297f8, labels['HD'], False)
for site, lb in ((0x11299a8, 'HC'), (0x1089540, 'HM'), (0x1128e34, 'HQ'), (0x1129124, 'HS2')):
    assert cover(site) is None, hex(site); code[site] = b(site, labels[lb], False)
if TRACE: assert cover(0x1129b08) is None; code[0x1129b08] = b(0x1129b08, labels['HT'], False)
assert cover(0x10aed18) is None; code[0x10aed18] = b(0x10aed18, labels['HAP'], False)
assert cover(0x1086ae8) is None; code[0x1086ae8] = b(0x1086ae8, labels['HG'], False)
assert cover(0x1120e0c) is None; code[0x1120e0c] = b(0x1120e0c, labels['HOB'], False)
for _s, _l in ((0x108dce4, 'HHU'), (0x108e458, 'HHS')): assert cover(_s) is None, hex(_s); code[_s] = b(_s, labels[_l], False)
if LOGON: assert cover(0x107eb1c) is None; code[0x107eb1c] = b(0x107eb1c, labels['HRL'], False)
if LOGON:
    for _s, _l in (((0x1087440, 'HSY'), (0x1089724, 'HMV')) if TR3 else ()) + (((0x108da0c, 'HW0'), (0x108da78, 'HW1')) if TR4 else ()): assert cover(_s) is None, hex(_s); code[_s] = b(_s, labels[_l], False)
for n, site in enumerate((0x10b2848, 0x10b28f4, 0x10b29ac)):
    assert cover(site) is None; code[site] = b(site, labels['HP%d' % n], False)
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
publish(BP, cur, RECS, WR, new, visibility={'HIDEW': labels6['HIDEW'], 'HZ': labels['HZ'], 'HideNodes': hold_labels['HideNodes'], 'Restore': hold_labels['Restore']})
print({k: hex(labels[k]) for k in ('HK', 'HZ', 'HS', 'HW', 'HP0', 'HD', 'HC', 'HM', 'HQ')}, 'words', len(code))
