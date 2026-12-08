"""Owner 2026-12-08: "Can divine class particle effect take the unit's color like the mount". Option folder 'Divine Glow Follows Colors' (code patch + one particle file).
The divine classes' particles are Model_Legend_HandA / LineA / LineB / RoundA / RadialA / RadialB (AssetTable アセット情報, オーラ詳細), all in Effect/Particle/ModelSet.ptcl, coloured by three
constants (emitter data +0x3C0 / +0x3D0 / +0x3E0: green; the game's own _Red copies differ only there). File: those RGB -> white in the six green sets, alpha unchanged; the texture -> grey (see below; the _Red sets share it, so their red now follows its green channel instead of its red one).
Code: 0x1115304 (CharacterAura ChangeViewMode, makes each aura effect's handle) -> a stub that, for names 'Model_Legend...' of at most 20 characters (so not _Red), writes the emitters' tint
(+0xD0..0xD8, copied to the particle set's colour every frame at 0xBE16B0, 1,1,1 by default) = the unit's first colour: the object's root (+0x2E0) -> CharacterBuilder module (as 0x1114740)
-> appearance (+0x188) -> +0x38, gamma-converted and scaled so the brightest channel is 1, as in cavalier_glow.py. No builder / appearance / black colour: the game's green.
Armour glow (owner 2026-12-08: "Change the other divine classes glow to match the particle effect colors"): 0x10A7420 (last Mat_Acc colour call of 0x10A7320, which the game runs on each of a unit's 12 part objects)
-> a second stub: when the body model (appearance +0xB8, path, name after the last '/') is CD_412..CD_429 - the names that pick these particles in AssetTable アセット情報 - every Mat_Dress* / Mat_Acc* material of the part
gets EmissionColor and DissolveEdgeColor (owner, same day: "glow dissolve primary") = the same colour (material vtable +0x40, as the game's ChangeColor calls). Covers the Cavalier (rider, horse armour), helmets and Bertrand too; black colour: left green."""
import os, sys, glob, struct
sys.path[:0] = ['/home/claude/exefs', '/home/claude/p1rec']; os.chdir('/home/claude/exefs')
from gapasm import *
import gapasm, fwsw, zstandard
NAME = 'Divine Glow Follows Colors'
# ---- particle file (from the game update; base copy is identical)
raw = zstandard.ZstdDecompressor().decompressobj().decompress(open('/mnt/user-data/uploads/131072/romfs/Effect/Particle/ModelSet.ptcl.zst', 'rb').read()); P = bytearray(raw); o = 0x60; seen = []
while True:
    assert P[o:o + 4] == b'ESET'; child, nxt, _, data = struct.unpack_from('<4I', P, o + 8); n = P[o + data:].split(b'Model_', 1)[1].split(b'\0')[0].decode(); e = o + child; assert P[e:e + 4] == b'EMTR'
    d = e + struct.unpack_from('<I', P, e + 0x14)[0]
    if not n.endswith('_Red'):
        seen.append(n)
        for k, blue in ((0x3c0, .0787), (0x3d0, .1732), (0x3e0, .1732)):
            r, g, bl = struct.unpack_from('<3f', P, d + k); assert r == 0 and g == 1 and abs(bl - blue) < 1e-3, (n, r, g, bl); struct.pack_into('<3f', P, d + k, 1, 1, 1)
    if nxt == 0xffffffff: break
    o += nxt
assert sorted(seen) == ['Legend_HandA', 'Legend_LineA', 'Legend_LineB', 'Legend_RadialA', 'Legend_RadialB', 'Legend_RoundA'] and len(P) == len(raw)
# ---- its texture laser_smoke_noise_rainbow_00 (BC3): coloured fringes and blue faint areas, which the game's pure green hid -> grey = its green channel; alpha unchanged (owner 2026-12-08: "a bit of blueish green at the end of their glows")
import numpy as np, bfresw
q = P.find(b'BNTX'); x = bytes(P[q:q + struct.unpack_from('<I', P, q + 0x1c)[0]]); tx, = bfresw.bntx_parse(x)['texs']; assert tx.name == b'laser_smoke_noise_rainbow_00' and tx.fmt == 0x1c06 and x.count(tx.data) == 1
bl = np.frombuffer(tx.data, np.uint8).reshape(-1, 16).copy(); e6 = (bl[:, 8:12].copy().view('<u2').astype(int) >> 5 & 63) * 255 / 63; sh = 2 * np.arange(16)
pal = lambda e: np.stack([e[:, 0], e[:, 1], (2 * e[:, 0] + e[:, 1]) / 3, (e[:, 0] + 2 * e[:, 1]) / 3], -1)
g = np.take_along_axis(pal(e6), bl[:, 12:16].copy().view('<u4').astype(int) >> sh & 3, 1)          # the 16 green values of every block, tiling order doesn't matter
c5 = np.rint(np.stack([g.max(1), g.min(1)], -1) * 31 / 255).astype(int); c6 = c5 * 2 + (c5 >> 4); ix = np.abs(g[:, :, None] - pal(c6 * 255 / 63)[:, None]).argmin(-1)
bl[:, 8:12] = (c5 << 11 | c6 << 5 | c5).astype('<u2').view(np.uint8).reshape(-1, 4); bl[:, 12:16] = (ix << sh).sum(1).astype('<u4').view(np.uint8).reshape(-1, 4)
k = q + x.find(tx.data); P[k:k + len(tx.data)] = bl.tobytes(); assert len(P) == len(raw); print('texture grey, mean error %.2f / 255' % np.abs(np.take_along_axis(pal(c6 * 255 / 63), ix, 1) - g).mean())
D = R + NAME + '/romfs/Effect/Particle/'; os.makedirs(D, exist_ok=True); open(D + 'ModelSet.ptcl.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(P)))
print('ptcl', seen, 'bytes changed', sum(x != y for x, y in zip(raw, P)))
# ---- code
for f in glob.glob(R + NAME + '/exefs/*.ips'): os.remove(f)
def chk(a, t):
    i = next(md.disasm(bytes(mem[a:a + 4]), a)); assert (i.mnemonic + ' ' + i.op_str) == t, (hex(a), i.mnemonic, i.op_str)
SITE = 0x1115304
for a, t in ((SITE, 'bl #0x14cff90'), (0x11152f8, 'mov x1, x3'), (0x1115264, 'ldr x0, [x23, #8]'), (0x1115284, 'add x22, x24, #0x19'), (0x1115280, 'ldr x9, [x24, #0x28]'), (0x1114744, 'ldr x8, [x8, #0x2e0]'),
             (0x111475c, 'ldr x23, [x23, #0xef0]'), (0x1114768, 'ldp x11, x8, [x22, #0x1f8]'), (0x1113bc4, 'ldp x26, x20, [x0, #0x188]'), (0x10a73b0, 'add x3, x21, #0x38'), (0xbe16b0, 'ldr x8, [x19, #0xd0]'),
             (0xbdfc14, 'str q1, [x19, #0xd0]'), (0xbee770, 'ldr x8, [x8, #0xa70]'), (0xbee798, 'bl #0x1a428b0'), (0x14d071c, 'ldr w10, [x8, #0x24]'), (0x14d0728, 'add x11, x8, #0x28')): chk(a, t)
def const(reg, v): return ['movz x%d,#%#x' % (reg, v & 0xffff)] + ['movk x%d,#%#x,lsl #%d' % (reg, v >> k & 0xffff, k) for k in (16, 32, 48) if v >> k & 0xffff]
C = [('L', 'S'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp d8,d9,[sp,#0x30]', 'stp d10,d11,[sp,#0x40]', 'str x19,[sp,#0x50]', 'cbz x1,{out}',
     'ldrb w8,[x24,#0x18]', 'and w9,w8,#1', 'cbnz w9,{lg}', 'lsr w10,w8,#1', 'add x11,x24,#0x19', 'b {nm}', ('L', 'lg'), 'ldr x10,[x24,#0x20]', 'ldr x11,[x24,#0x28]', ('L', 'nm'),
     'cmp x10,#0x14', 'b.hi {out}', 'cmp x10,#0xc', 'b.lo {out}', 'ldr x8,[x11]'] + const(9, struct.unpack('<Q', b'Model_Le')[0]) + ['cmp x8,x9', 'b.ne {out}', 'ldr w8,[x11,#8]'] + \
    const(9, struct.unpack('<I', b'gend')[0]) + ['cmp w8,w9', 'b.ne {out}',
     'ldr x8,[x23,#8]', 'cbz x8,{green}', ('L', 'up'), 'mov x9,x8', 'ldr x8,[x8,#0x2e0]', 'cbnz x8,{up}',
     'adrp x10,0x216b000', 'ldr x10,[x10,#0xef0]', 'ldr w10,[x10]', 'ldr x11,[x9,#0x1f8]', 'ldr x12,[x9,#0x200]', ('L', 'ml'), 'cmp x11,x12', 'b.eq {green}', 'ldr w13,[x11]', 'cmp w13,w10', 'b.eq {mf}',
     'add x11,x11,#0x10', 'b {ml}', ('L', 'mf'), 'ldr x11,[x11,#8]', 'cbz x11,{green}', 'ldr x19,[x11,#0x188]', 'cbz x19,{green}', 'adrp x8,0x216c000', 'ldr x8,[x8,#0xa70]', 'ldr s11,[x8]']
for k, reg in enumerate(('s8', 's9', 's10')):
    C += ['ldrb w8,[x19,#%#x]' % (0x38 + k), 'ucvtf s0,w8', 'movz w9,#0x437f,lsl #16', 'fmov s1,w9', 'fdiv s0,s0,s1', 'fmov s1,s11', 'bl @0x1a428b0', 'fmov %s,s0' % reg]
C += ['fmaxnm s0,s8,s9', 'fmaxnm s0,s0,s10', 'fcmp s0,#0.0', 'b.le {green}', 'fdiv s8,s8,s0', 'fdiv s9,s9,s0', 'fdiv s10,s10,s0', 'b {set}',
      ('L', 'green'), 'fmov s8,wzr', 'fmov s9,#1.0', 'movz w8,#0x5810', 'movk w8,#0x3e31,lsl #16', 'fmov s10,w8', ('L', 'set'),
      'ldr x1,[sp,#0x18]', 'ldr w2,[sp,#0x20]', 'ldr w8,[x1,#0x10]', 'cmp w8,w2', 'b.ne {out}', 'ldr w8,[x1,#0x24]', 'add x9,x1,#0x28', ('L', 'el'), 'cbz w8,{out}', 'ldr x10,[x9]', 'cbz x10,{en}',
      'str s8,[x10,#0xd0]', 'str s9,[x10,#0xd4]', 'str s10,[x10,#0xd8]', ('L', 'en'), 'add x9,x9,#8', 'sub w8,w8,#1', 'b {el}',
      ('L', 'out'), 'ldr x19,[sp,#0x50]', 'ldp d10,d11,[sp,#0x40]', 'ldp d8,d9,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'b @0x14cff90']
SITE2 = 0x10a7420
for a, t in ((SITE2, 'bl #0xbee9e0'), (0x10a7410, 'add x3, x21, #0x40'), (0x10a7418, 'mov x0, x19'), (0x1113c0c, 'ldrb w8, [x26, #0xb8]'), (0x1113c10, 'ldp x11, x10, [x26, #0xc0]'), (0x1113c14, 'add x9, x26, #0xb9'),
             (0x109f474, 'stp x9, x25, [sp, #0x30]'), (0xbee6d8, 'ldp x21, x22, [x8, #0x138]'), (0xbee710, 'ldrb w9, [x8, #0x178]'), (0xbee730, 'ldr x8, [x8, #0x188]'), (0xbee7e0, 'ldr x3, [x8, #0x40]')): chk(a, t)
assert bytes(mem[0x1b14dd1:0x1b14dd1 + 14]) == b'EmissionColor\0'
C += [('L', 'T'), 'stp x29,x30,[sp,#-0x70]!', 'mov x29,sp', 'stp x22,x23,[sp,#0x10]', 'stp x24,x25,[sp,#0x20]', 'stp d8,d9,[sp,#0x30]', 'stp d10,d11,[sp,#0x40]', 'bl @0xbee9e0',
      'ldrb w8,[x21,#0xb8]', 'and w9,w8,#1', 'cbnz w9,{tl}', 'lsr w10,w8,#1', 'add x11,x21,#0xb9', 'b {tn}', ('L', 'tl'), 'ldr x10,[x21,#0xc0]', 'ldr x11,[x21,#0xc8]', ('L', 'tn'),
      'add x12,x11,x10', 'mov x13,x12', ('L', 'sl'), 'cmp x13,x11', 'b.eq {sd}', 'sub x14,x13,#1', 'ldrb w9,[x14]', 'cmp w9,#0x2f', 'b.eq {sd}', 'mov x13,x14', 'b {sl}', ('L', 'sd'),
      'sub x12,x12,x13', 'cmp x12,#6', 'b.lo {tout}', 'ldr w8,[x13]'] + const(9, struct.unpack('<I', b'CD_4')[0]) + ['cmp w8,w9', 'b.ne {tout}',
      'ldrb w8,[x13,#4]', 'ldrb w9,[x13,#5]', 'sub w9,w9,#0x30', 'cmp w9,#9', 'b.hi {tout}', 'cmp w8,#0x32', 'b.eq {tgo}', 'cmp w8,#0x31', 'b.ne {tout}', 'cmp w9,#2', 'b.lo {tout}', ('L', 'tgo'),
      'adrp x8,0x216c000', 'ldr x8,[x8,#0xa70]', 'ldr s11,[x8]']
for k, reg in enumerate(('s8', 's9', 's10')):
    C += ['ldrb w8,[x21,#%#x]' % (0x38 + k), 'ucvtf s0,w8', 'movz w9,#0x437f,lsl #16', 'fmov s1,w9', 'fdiv s0,s0,s1', 'fmov s1,s11', 'bl @0x1a428b0', 'fmov %s,s0' % reg]
C += ['fmaxnm s0,s8,s9', 'fmaxnm s0,s0,s10', 'fcmp s0,#0.0', 'b.le {tout}', 'fdiv s8,s8,s0', 'fdiv s9,s9,s0', 'fdiv s10,s10,s0',
      'ldr x8,[x19,#0xf0]', 'ldr x8,[x8,#0x18]', 'ldr x22,[x8,#0x138]', 'ldr x23,[x8,#0x140]', ('L', 'mt'), 'cmp x22,x23', 'b.eq {tout}', 'ldr x24,[x22]', 'add x22,x22,#0x10', 'cbz x24,{mt}',
      'ldrb w8,[x24,#0x178]', 'and w9,w8,#1', 'cbnz w9,{ul}', 'lsr w10,w8,#1', 'add x11,x24,#0x179', 'b {un}', ('L', 'ul'), 'ldr x10,[x24,#0x180]', 'ldr x11,[x24,#0x188]', ('L', 'un'), 'cmp x10,#7', 'b.lo {mt}', 'ldr x8,[x11]'] + \
     const(9, struct.unpack('<Q', b'Mat_Dres')[0]) + ['cmp x8,x9', 'b.eq {hit}', 'lsl x8,x8,#8'] + const(9, struct.unpack('<Q', b'\0Mat_Acc')[0]) + ['cmp x8,x9', 'b.ne {mt}', ('L', 'hit'),
      'fmov s0,s8', 'mov v0.s[1],v9.s[0]', 'mov v0.s[2],v10.s[0]', 'fmov s1,#1.0', 'mov v0.s[3],v1.s[0]', 'ldr x8,[x24]', 'ldr x8,[x8,#0x40]', 'mov x0,x24', 'adrp x1,0x1b14000', 'add x1,x1,#0xdd1', 'mov w2,#0xd', 'blr x8'] + const(9, struct.unpack('<Q', b'Dissolve')[0]) + ['str x9,[sp,#0x50]'] + const(9, struct.unpack('<Q', b'EdgeColo')[0]) + ['str x9,[sp,#0x58]', 'movz w9,#0x72', 'str w9,[sp,#0x60]',
      'fmov s0,s8', 'mov v0.s[1],v9.s[0]', 'mov v0.s[2],v10.s[0]', 'fmov s1,#1.0', 'mov v0.s[3],v1.s[0]', 'ldr x8,[x24]', 'ldr x8,[x8,#0x40]', 'mov x0,x24', 'add x1,sp,#0x50', 'mov w2,#0x11', 'blr x8', 'b {mt}',
      ('L', 'tout'), 'ldp d10,d11,[sp,#0x40]', 'ldp d8,d9,[sp,#0x30]', 'ldp x24,x25,[sp,#0x20]', 'ldp x22,x23,[sp,#0x10]', 'ldp x29,x30,[sp],#0x70', 'ret']
G = fwsw.make_gaps2(gapasm)(0x1200000, 0x12ff000); labels, code = G.assemble(C); code[SITE] = b(SITE, labels['S'], True); code[SITE2] = b(SITE2, labels['T'], True)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, stub', hex(labels['S']), 'gaps', G.i)
