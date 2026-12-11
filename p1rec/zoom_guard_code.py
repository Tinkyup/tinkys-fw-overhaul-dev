"""NOT APPLIED, DO NOT RUN AS IS: tested on the owner's PC 2026-12-11, no visible change (see CHANGES.md).
Owner 2026-12-11: "you did not fix riposte animation in free cam zoom" (Riposte: the R3 / right-stick-up close-up shows the
regular idle, not the guarding idle).
Reproduced on the owner's PC 2026-12-11 (Mazu, Riposte, then right stick up): regular idle in the close-up.
Traced (main.mem, read only):
  0xFCE280(viewer, on) switches the map's close-up view (game::map::ProcMapSeqZoomViewer, the soldiers-around-the-unit view)
  on or off for one unit. Unit = [[viewer+0xF0]+0xA8] (its status list +0x6D0 is read at 0xFCE3A8); motion controller
  x19 = [[[[viewer+0xF0]+8]+0xE8]+0x48], the same layout as the map's [[unit+0x108]+0x48] (+0x58 flag, +0x70 idle-after-motion).
  On: 0xFCE3CC..0xFCE3E4 saves +0x70 in viewer+0x118 (flag +0x11C) and sets +0x70 = 0 (IdleLoop). Off: 0xFCE460..0xFCE49C puts
  the saved value back. So the close-up always idles in IdleLoop, whatever the map chose (GuardLoop from stance_idle_code.py).
  Inferred, not traced: the model picks up +0x70 when its current loop ends.
Patch (main IPS, in place, records bak_zoomguard/written.json): 0xFCE3DC 'ldr w8, [x19, #0x70]' -> b ZG. ZG asks the idle chooser
  0x81F560(unit) (stance_idle_code.py makes it answer GuardLoop for the stance statuses); GuardLoop -> +0x70 = GuardLoop,
  anything else (or no unit) -> +0x70 = 0 as the game does; then back to 0xFCE3E8. Leaving the close-up is unchanged.
  The caller 0xFCC500 then starts IdleStart (or 0xBE524B72) on that controller at 0xFCC7C0 (bl 0x1097FC0(ctrl, hash, -1, -1, 1)).
  0xFCC7C0 -> bl HZ: same call, but GuardLoop instead when the chooser answers GuardLoop for that unit.
  Tested on the owner's PC 2026-12-11: ZG alone (and ZG playing GuardLoop itself, overridden by that start motion) changed nothing.
  Only x0..x18 and the flags are clobbered; after 0xFCE3E8 the function reloads everything it uses except x19 / x20.
Run after stance_idle_code.py and the other in-place code scripts, then skill_limit_code.py. Not tested in game."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_zoomguard/'; os.makedirs(BK, exist_ok=True)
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
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
chk(0xfce3a0, 'cbz x8, #0xfce3cc'); chk(0xfce3a8, 'add x0, x8, #0x6d0')
chk(0xfce3cc, 'ldr w8, [x19, #0x70]'); chk(0xfce3d0, 'str w8, [x20, #0x118]'); chk(0xfce3d8, 'strb w8, [x20, #0x11c]')
chk(0xfce3dc, 'ldr w8, [x19, #0x70]'); chk(0xfce3e0, 'cbz w8, #0xfce3e8'); chk(0xfce3e4, 'str wzr, [x19, #0x70]')
chk(0xfce3e8, 'ldrb w8, [x19, #0x9e]')
chk(0xfcc780, 'mov x0, x19'); chk(0xfcc79c, 'bl #0xfce280'); chk(0xfcc7ac, 'mov w1, w22'); chk(0xfcc7bc, 'ldr x0, [x8, #0x48]')
chk(0xfcc7c0, 'bl #0x1097fc0')
h = 0
for ch in b'GuardLoop': h = (h * 31 + ch) & 0xffffffff
assert h == 0x6c4e9ec9
DMG = 0
for ch in os.environ.get('ZOOM_GUARD_CLIP', 'DamageB').encode(): DMG = (DMG * 31 + ch) & 0xffffffff
C = [('L', 'ZG'), 'ldr x8,[x20,#0xf0]', 'cbz x8,{z}', 'ldr x0,[x8,#0xa8]', 'cbz x0,{z}', 'bl @0x81f560',
     'movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16', 'cmp w0,w9', 'b.ne {z}', 'str w9,[x19,#0x70]', 'b @0xfce3e8',
     ('L', 'z'), 'str wzr,[x19,#0x70]', 'b @0xfce3e8']
if os.environ.get('ZOOM_GUARD_ALWAYS'):   # TEMPORARY diagnostic: every close-up keeps +0x70 = GuardLoop
    C = [('L', 'ZG'), 'movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16', 'str w9,[x19,#0x70]', 'b @0xfce3e8']
# HZ: the caller's start motion right after 0xFCE280(viewer, 1): x19 = viewer, x0 = controller, w1 = IdleStart / 0xBE524B72
if os.environ.get('ZOOM_GUARD_TEST2'):   # TEMPORARY diagnostic: every close-up starts DamageB
    C += [('L', 'HZ'), 'movz w1,#%#x' % (DMG & 0xffff), 'movk w1,#%#x,lsl #16' % (DMG >> 16), 'b @0x1097fc0']
else:
  C += [('L', 'HZ'), 'stp x29,x30,[sp,#-0x30]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp s0,s1,[sp,#0x20]', 'str s2,[sp,#0x28]',
      'ldr x8,[x19,#0xf0]', 'cbz x8,{h}', 'ldr x0,[x8,#0xa8]', 'cbz x0,{h}', 'bl @0x81f560',
      'movz w9,#0x9ec9', 'movk w9,#0x6c4e,lsl #16', 'cmp w0,w9'] + ([] if os.environ.get('ZOOM_GUARD_TEST') else ['b.ne {h}']) + ['str x9,[sp,#0x18]',
      ('L', 'h'), 'ldp x0,x1,[sp,#0x10]', 'ldp s0,s1,[sp,#0x20]', 'ldr s2,[sp,#0x28]', 'ldp x29,x30,[sp],#0x30', 'b @0x1097fc0']
G = fwsw.make_gaps2(gapasm)(0xf00000, 0xfff000); labels, code = G.assemble(C)
assert cover(0xfce3dc) is None; code[0xfce3dc] = b(0xfce3dc, labels['ZG'], False)
assert cover(0xfcc7c0) is None; code[0xfcc7c0] = b(0xfcc7c0, labels['HZ'], True)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new)
sys.path.insert(0, '/home/claude/p1rec'); from oc_sites_check import site_addrs
_hit = [hex(s) for s in site_addrs() if any(cover(s + k) is not None for k in range(4))]
assert not _hit, ('records on ObeliskChamber sites', _hit)
wr(RECS); json.dump(sorted(new), open(WR, 'w')); print({k: hex(labels[k]) for k in ('ZG', 'HZ')}, 'words', len(code))
