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
Traced (main.mem, read only): the scene's sequence picker 0x110BBF0 (called from 0x10F4488) reads scene flags [[0x222C860]+8]
+0x70 and with bit 6 (0x40) builds the command-battle camera sequence 0x110CCC0 ("CmdBtlZoomIn") instead of the map one
0x110BC60 ("BMapZoomIn"), so our flag sent the battle through the dungeon camera and back. Fix: HK also sets a marker, bit 31 of
scene info +0x74 (zeroed with +0x70 at 0x1109638; the game's reads of [[0x222C860]+8]+0x74 found use bits 10-12 and the low
byte only, not a proof that bit 31 is free); HE at 0x110BC04 'ldr w9, [x8, #0x70]' clears bit 6 in the loaded value when the
marker is set, so our guard battles take the map camera; the other bit-6 checks in the scene still see it. Previous version:
shield_scene_code.before_zoom.py.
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
chk(0xef7b90, 'strb w8, [x19, #0x612]'); chk(0x110bc04, 'ldr w9, [x8, #0x70]'); chk(0x110bc08, 'tbnz w9, #6, #0x110bc2c'); chk(0x1109a7c, 'bl #0x1109370')
C = [('L', 'HK'), 'ldr w9,[x20,#0x2c0c]', 'ldrb w16,[x20,#0x612]', 'cmp w16,#3', 'b.ne {C3}', 'ldr x16,[x20,#0x618]', 'cbnz x16,{SET}',
     ('L', 'C3'), 'ldrb w16,[x20,#0x90a]', 'cmp w16,#3', 'b.ne {BK}', 'ldr x16,[x20,#0x910]', 'cbz x16,{BK}',
     ('L', 'SET'), 'orr w9,w9,#0x10000', 'ldr w16,[x19,#0x74]', 'orr w16,w16,#0x80000000', 'str w16,[x19,#0x74]',
     ('L', 'BK'), 'b @0x110989c',
     ('L', 'HE'), 'ldr w9,[x8,#0x70]', 'ldr w16,[x8,#0x74]', 'and w16,w16,#0x80000000', 'cbz w16,{E1}', 'and w9,w9,#0xffffffbf',
     ('L', 'E1'), 'b @0x110bc08']
GA = fwsw.make_gaps2(gapasm)(0x1000000, 0x1400000); labels, code = GA.assemble(C)
assert cover(0x1109898) is None and cover(0x110bc04) is None
code[0x1109898] = b(0x1109898, labels['HK'], False); code[0x110bc04] = b(0x110bc04, labels['HE'], False); new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('HK', 'HE')}, 'words', len(code))
