"""Owner 2026-12-12: "you can change the camera to be farther away (like ranged attacks) ONLY when a unit is guarding?".
Read (main.mem): 0x10B51C0(cam, preset, flag) switches the combat camera to a preset record (0x68 bytes each, from
GameData/Combat/CombatCamera.bprop, list at [[0x216CEA8]]+8, same order as the file: 0 Auto, 1 Behind, ...); it keeps the record
pointer (0x10DEE00 'str x20, [x19, #0x60]'), so the record is read while the camera runs. Record +0x18 = name hash (Auto 0x1F51CF,
Behind 0x765FFD5A, as logged), +0x38 = 40.0 (likely FOV), +0x4C = 4.0 Auto / 4.5 Behind (the bprop's sixth float; read as the
camera distance: a guess, tested only by looking).
Measured in Eden (cam_log.py, a logging build, 2026-12-12): a Shield Ally guard fight sets Behind then Auto, with the guard marker
(bit 31 of scene info [[0x222C860]+8]+0x74, set by shield_scene_code.py) set; a 2-tile javelin attack also uses Behind (it looks
wider because the units stand farther apart, not because of another preset).
Patch: hook at 0x10B51DC ('cbz x1' after the prologue): when the marker is set, the Auto and Behind records' +0x4C are saved once
(CG, bss after the end, 0x22B3F60) and multiplied by DIST; on the first preset change without the marker they are put back.
Only fights with the guard marker see the farther camera. Base IPS in place, records bak_guardcam/written.json.
Run after warcry_hit_code.py, then skill_limit_code.py."""
import os, sys, json, struct, shutil
R = '/home/claude/out143/04007EF01F8AE000/'; bid = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000'
BP = R + 'Mods/exefs/%s.ips' % bid; BK = '/home/claude/p1rec/bak_guardcam/'; os.makedirs(BK, exist_ok=True)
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
for a, t in ((0x10b51dc, 'cbz x1, #0x10b5388'), (0x10b51e0, 'ldr s0, [x1, #0x38]'), (0x10dee00, 'str x20, [x19, #0x60]'),
             (0x10b6a4c, 'ldr x8, [x8, #0xea8]'), (0x10b6a44, 'adrp x8, #0x216c000'), (0x10b651c, 'ldr x8, [x8]'), (0x10b6514, 'adrp x8, #0x222c000')):
    chk(a, t)
_mo = struct.unpack_from('<I', mem, 4)[0]; assert _mo + struct.unpack_from('<I', mem, _mo + 12)[0] == 0x22b3d08
CG = 0x22b3f60; assert 0x22b3f44 <= CG and CG + 0x10 < 0x22b3fa8   # after shield_scene_code.py's ARCG (0x22B3F40), same page
DIST = 1.5
C = [('L', 'CH'), 'stp x29,x30,[sp,#-0x30]!', 'stp x9,x10,[sp,#0x10]', 'stp x11,x12,[sp,#0x20]', 'str x13,[sp,#0x28]',
     'adrp x9,0x216c000', 'ldr x9,[x9,#0xea8]', 'cbz x9,{out}', 'ldr x9,[x9]', 'cbz x9,{out}', 'ldr x9,[x9,#8]', 'cbz x9,{out}',
     'ldr w12,[x9,#0x18]', 'movz w13,#0x51cf', 'movk w13,#0x1f,lsl #16', 'cmp w12,w13', 'b.ne {out}',
     'ldr w12,[x9,#0x80]', 'movz w13,#0xfd5a', 'movk w13,#0x765f,lsl #16', 'cmp w12,w13', 'b.ne {out}',
     'mov w10,#0', 'adrp x12,0x222c000', 'ldr x12,[x12,#0x860]', 'cbz x12,{mk}', 'ldr x12,[x12,#8]', 'cbz x12,{mk}', 'ldr w10,[x12,#0x74]',
     'lsr w10,w10,#31', ('L', 'mk'),
     'adrp x11,%#x' % (CG & ~0xfff), 'add x11,x11,#%#x' % (CG & 0xfff), 'ldr w12,[x11]', 'cmp w10,w12', 'b.eq {out}', 'cbz w10,{rst}',
     'ldr w12,[x9,#0x4c]', 'str w12,[x11,#4]', 'ldr w12,[x9,#0xb4]', 'str w12,[x11,#8]',
     'fmov s17,#%s' % DIST, 'ldr s16,[x9,#0x4c]', 'fmul s16,s16,s17', 'str s16,[x9,#0x4c]', 'ldr s16,[x9,#0xb4]', 'fmul s16,s16,s17', 'str s16,[x9,#0xb4]',
     'mov w12,#1', 'str w12,[x11]', 'b {out}',
     ('L', 'rst'), 'ldr w12,[x11,#4]', 'str w12,[x9,#0x4c]', 'ldr w12,[x11,#8]', 'str w12,[x9,#0xb4]', 'str wzr,[x11]',
     ('L', 'out'), 'ldr x13,[sp,#0x28]', 'ldp x11,x12,[sp,#0x20]', 'ldp x9,x10,[sp,#0x10]', 'ldp x29,x30,[sp],#0x30',
     'cbz x1,{z}', 'b @0x10b51e0', ('L', 'z'), 'b @0x10b5388']
G = fwsw.make_gaps2(gapasm)(0x1400000, 0x1600000); labels, code = G.assemble(C)
assert cover(0x10b51dc) is None; code[0x10b51dc] = b(0x10b51dc, labels['CH'], False)
new = {}
for a, x in code.items():
    assert cover(a) is None, hex(a); new[a + 0x100] = bytearray(struct.pack('<I', x))
RECS.update(new); wr(RECS); json.dump(sorted(new), open(WR, 'w'))
print({k: hex(labels[k]) for k in ('CH',)}, 'words', len(code))
