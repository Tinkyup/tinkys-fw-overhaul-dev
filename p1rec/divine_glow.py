"""Owner 2026-12-08: "Can divine class particle effect take the unit's color like the mount". Option folder 'Divine Glow Follows Colors' (code patch + one particle file).
The divine classes' particles are Model_Legend_HandA / LineA / LineB / RoundA / RadialA / RadialB (AssetTable アセット情報, オーラ詳細), all in Effect/Particle/ModelSet.ptcl, coloured by three
constants (emitter data +0x3C0 / +0x3D0 / +0x3E0: green; the game's own _Red copies differ only there). File: those RGB -> white in the six green sets, alpha unchanged; the texture -> grey (see below; the _Red sets share it, so their red now follows its green channel instead of its red one).
Code: 0x1115304 (CharacterAura ChangeViewMode, makes each aura effect's handle) -> a stub that, for names 'Model_Legend...' of at most 20 characters (so not _Red), writes the emitters' tint
(+0xD0..0xD8, copied to the particle set's colour every frame at 0xBE16B0, 1,1,1 by default) = the unit's first colour: the object's root (+0x2E0) -> CharacterBuilder module (as 0x1114740)
-> appearance (+0x188) -> +0x38, gamma-converted and scaled so the brightest channel is 1, as in cavalier_glow.py. No builder / appearance / black colour: the game's green.
Armour glow (owner 2026-12-08: "Change the other divine classes glow to match the particle effect colors"): 0x10A7420 (last Mat_Acc colour call of 0x10A7320, which the game runs on each of a unit's 12 part objects)
-> a second stub: when the body model (appearance +0xB8, path, name after the last '/') is CD_412..CD_429 - the names that pick these particles in AssetTable アセット情報 - every Mat_Dress* / Mat_Acc* material of the part
gets EmissionColor and DissolveEdgeColor (owner, same day: "glow dissolve primary") = the same colour (material vtable +0x40, as the game's ChangeColor calls). Covers the Cavalier (rider, horse armour), helmets and Bertrand too; black colour: left green.
Critical attacks (owner 2026-12-08: "Divine class crit animation still takes particle effects that are green ish , can you make it match unit's primary color?"): the 39 effects AB_412..AB_428 in the nine CombatBtlAttack[S/M]C4xx.ptcl,
all started by the AttackC / AttackSC / AttackMC clips (Signal_Particle -> 0x10EDBF0 -> CharacterEffect create 0x10ABB70). File: every green colour (keys +0x3C0 / +0x4C0, constants +0x9A0 / +0x9B0) -> grey of its brightest channel,
almost-white greens (under 30% saturation) -> grey and not tinted, brown rocks / dust / cracks unchanged and not tinted; green light colours (CADP) -> grey; coloured textures -> grey = their green channel, as above.
Marker in each emitter = last byte of its 64-byte name (+0x4F; 0 in all emitters of the game's 738 particle files): 1 = colour 0 not tinted, 2 = colour 1 not tinted, 4 = its light takes the tint.
Code: 0x10ABCF8 keeps the CharacterEffect in a free stack slot; 0x10AC118 -> stub V: name AB_412..AB_429 -> tint as above (builder = CharacterEffect +0x28), no channel under 0.05; no builder / black colour: the game's green.
0x5BBFA8 (per emitter and frame, colour 0 / 1 x tint) -> stub W: markers 1 / 2 -> the same products without the tint. 0xBEB248 (a particle light's update) -> stub X: marker 4 -> the light's colour = its own x the tint."""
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
sh = 2 * np.arange(16); pal = lambda e: np.stack([e[:, 0], e[:, 1], (2 * e[:, 0] + e[:, 1]) / 3, (e[:, 0] + 2 * e[:, 1]) / 3], -1)
def grey(data):          # BC3; works on every block of the data, tiling order and mips don't matter
    bl = np.frombuffer(data, np.uint8).reshape(-1, 16).copy(); e6 = (bl[:, 8:12].copy().view('<u2').astype(int) >> 5 & 63) * 255 / 63
    g = np.take_along_axis(pal(e6), bl[:, 12:16].copy().view('<u4').astype(int) >> sh & 3, 1)          # the 16 green values
    c5 = np.rint(np.stack([g.max(1), g.min(1)], -1) * 31 / 255).astype(int); c6 = c5 * 2 + (c5 >> 4); p6 = pal(c6 * 255 / 63); ix = np.zeros(g.shape, int); best = np.abs(g - p6[:, :1])
    for j in (1, 2, 3): e = np.abs(g - p6[:, j:j + 1]); m = e < best; ix[m] = j; best[m] = e[m]
    bl[:, 8:12] = (c5 << 11 | c6 << 5 | c5).astype('<u2').view(np.uint8).reshape(-1, 4); bl[:, 12:16] = (ix << sh).sum(1).astype('<u4').view(np.uint8).reshape(-1, 4)
    return bl.tobytes(), best.mean()
new, err = grey(tx.data)
k = q + x.find(tx.data); P[k:k + len(tx.data)] = new; assert len(P) == len(raw); print('texture grey, mean error %.2f / 255' % err)
D = R + NAME + '/romfs/Effect/Particle/'; os.makedirs(D, exist_ok=True); open(D + 'ModelSet.ptcl.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(P)))
print('ptcl', seen, 'bytes changed', sum(x != y for x, y in zip(raw, P)))
# ---- critical attacks: particle files
GREY = set('splash_side_00 eff_hitsmoke_noise_02 eff_slash_06 attackc_flare_00 attackc_flare_01 attackc_flare_02 laser_smoke_noise_rainbow_00 eff_magic_ribbon_silky_smoke_03 eff_magic_ribbon_silky_smoke_06 rest_light_shine_00 eff_attackc_slashcircle 200_magic_0011 silence_smoke_02 laser_dust_00 dynamics_fire_sheet heel_light_round_aura_00 heel_light_round_01 laser_star_00 eff_flare_02 eff_lensflare_line_00'.split())
def emitters(P, e):
    while True:
        assert P[e:e + 4] == b'EMTR'; _, ch, nx, at, da = struct.unpack_from('<5I', P, e + 4); q = e + at; cad = None
        while at != 0xffffffff:
            m = P[q:q + 4]; assert m not in (b'EAC0', b'EAC1')
            if m == b'CADP': cad = q + struct.unpack_from('<I', P, q + 0x14)[0]
            n = struct.unpack_from('<I', P, q + 12)[0]
            if n == 0xffffffff: break
            q += n
        yield e + da, cad
        if ch != 0xffffffff: yield from emitters(P, e + ch)
        if nx == 0xffffffff: return
        e += nx
sat = lambda c: (max(c) - min(c)) / max(c) if max(c) > 0 else 0
tot = [0] * 5; names = []; files = sorted(glob.glob('/mnt/user-data/uploads/131072/romfs/Effect/Particle/CombatBtlAttack*C4[12]?.ptcl.zst')); assert len(files) == 9
for f in files:
    raw = zstandard.ZstdDecompressor().decompressobj().decompress(open(f, 'rb').read()); P = bytearray(raw); o = 0x60
    while True:
        assert P[o:o + 4] == b'ESET'; _, ch, nx, _, da = struct.unpack_from('<5I', P, o + 4); names.append(bytes(P[o + da + 16:o + da + 80]).split(b'\0')[0].decode())
        for d, cad in emitters(P, o + ch):
            assert P[d + 0x4f] == 0; mark = 0
            for bit, ty, keys, const0 in ((1, 0x99c, 0x3c0, 0x9a0), (2, 0x99d, 0x4c0, 0x9b0)):
                at = [const0] if P[d + ty] == 0 else [keys + 16 * k for k in range(8) if any(P[d + keys + 16 * k:d + keys + 16 * k + 12])]          # type 0 = constant, else the key table
                cs = [struct.unpack_from('<3f', P, d + k) for k in at]; green = [c for c in cs if sat(c) > .1 and c[0] < .95 * max(c)]
                if not green: mark |= bit; continue                                  # white, black or brown
                if max(map(sat, cs)) < .3: mark |= bit
                for k, c in zip(at, cs): struct.pack_into('<3f', P, d + k, *[max(c)] * 3)
                tot[0] += 1
            if cad:
                assert struct.unpack_from('<I', P, cad)[0] == 0x66; c = struct.unpack_from('<3f', P, cad + 12); assert c[1] == max(c) and sat(c) > .5; struct.pack_into('<3f', P, cad + 12, *[max(c)] * 3); mark |= 4; tot[1] += 1
            P[d + 0x4f] = mark; tot[2] += 1; tot[3] += mark & 3 == 3
        if nx == 0xffffffff: break
        o += nx
    q = P.find(b'BNTX'); x = bytes(P[q:q + struct.unpack_from('<I', P, q + 0x1c)[0]])
    for tx in bfresw.bntx_parse(x)['texs']:
        if tx.name.decode() in GREY:
            assert tx.fmt == 0x1c06 and x.count(tx.data) == 1; k = q + x.find(tx.data); P[k:k + len(tx.data)] = grey(tx.data)[0]; tot[4] += 1
    assert len(P) == len(raw); open(D + os.path.basename(f), 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(P)))
assert len(names) == 39 and all(n[:4] == 'AB_4' and '12' <= n[4:6] <= '28' for n in names)
print('crit: colours greyed %d, lights %d, emitters %d (untinted %d), textures %d' % tuple(tot))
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
# ---- critical attacks: code
SAVE, SITE3, SITE4, SITE5 = 0x10abcf8, 0x10ac118, 0x5bbfa8, 0xbeb248
for a, t in ((SAVE, 'ldr x23, [x23, #0x38]'), (0x10abcd4, 'mov x23, x0'), (SITE3, 'bl #0x14cff90'), (0x10ac0d0, 'str x21, [sp, #0x40]'), (0x10ac114, 'mov x1, x4'), (0x10acb74, 'ldr x8, [x0, #0x28]'), (0x10acb70, 'ldr x10, [x9, #8]'),
             (SITE4, 'stp q2, q3, [x8]'), (0x5bbee0, 'ldr q5, [x9, #0x100]'), (0x5bbed4, 'ldr q3, [x1, #0x420]'), (0x5bbf10, 'ldr q6, [x1, #0x430]'), (0x5bbfb0, 'ldr x10, [x1, #0x238]'), (0x5bbfb4, 'ldp s3, s2, [x1, #0x70]'),
             (0x5bbfb8, 'ldr s4, [x9, #0x10c]'), (SITE5, 'ldr w8, [x22, #4]'), (0xbeb24c, 'tbz w8, #1, #0xbeb2cc'), (0xbeb250, 'ldr x0, [sp, #0x78]'), (0xbeb258, 'ldr q0, [sp, #0x50]')): chk(a, t)
assert not any('[sp, #0x10]' in i.op_str for i in md.disasm(bytes(mem[0x10abcf8:0x10ac158]), 0x10abcf8))          # the slot is free
C += [('L', 'U'), 'str x23,[sp,#0x10]', 'ldr x23,[x23,#0x38]', 'b @%#x' % (SAVE + 4),
      ('L', 'V'), 'stp x29,x30,[sp,#-0x60]!', 'mov x29,sp', 'stp x0,x1,[sp,#0x10]', 'stp x2,x3,[sp,#0x20]', 'stp d8,d9,[sp,#0x30]', 'stp d10,d11,[sp,#0x40]', 'str x19,[sp,#0x50]', 'cbz x1,{vout}', 'ldr w8,[x21]'] + \
     const(9, struct.unpack('<I', b'AB_4')[0]) + ['cmp w8,w9', 'b.ne {vout}', 'ldrb w8,[x21,#4]', 'cmp w8,#0x32', 'b.eq {vgo}', 'cmp w8,#0x31', 'b.ne {vout}', 'ldrb w9,[x21,#5]', 'cmp w9,#0x32', 'b.lo {vout}', ('L', 'vgo'),
      'ldr x9,[sp,#0x70]', 'ldr x8,[x9,#0x20]', 'cbz x8,{vgreen}', 'ldr x8,[x8,#8]', 'cmn x8,#1', 'b.eq {vgreen}', 'ldr x8,[x9,#0x28]', 'cbz x8,{vgreen}', 'ldr x19,[x8,#0x188]', 'cbz x19,{vgreen}', 'adrp x8,0x216c000', 'ldr x8,[x8,#0xa70]', 'ldr s11,[x8]']
for k, reg in enumerate(('s8', 's9', 's10')):
    C += ['ldrb w8,[x19,#%#x]' % (0x38 + k), 'ucvtf s0,w8', 'movz w9,#0x437f,lsl #16', 'fmov s1,w9', 'fdiv s0,s0,s1', 'fmov s1,s11', 'bl @0x1a428b0', 'fmov %s,s0' % reg]
C += ['fmaxnm s0,s8,s9', 'fmaxnm s0,s0,s10', 'fcmp s0,#0.0', 'b.le {vgreen}', 'fdiv s8,s8,s0', 'fdiv s9,s9,s0', 'fdiv s10,s10,s0'] + const(8, struct.unpack('<I', struct.pack('<f', .05))[0]) + \
     ['fmov s0,w8', 'fmaxnm s8,s8,s0', 'fmaxnm s9,s9,s0', 'fmaxnm s10,s10,s0', 'b {vset}', ('L', 'vgreen')] + const(8, struct.unpack('<I', struct.pack('<f', .05))[0]) + ['fmov s8,w8', 'fmov s9,#1.0'] + \
     const(8, struct.unpack('<I', struct.pack('<f', .43))[0]) + ['fmov s10,w8', ('L', 'vset'),
      'ldr x1,[sp,#0x18]', 'ldr w2,[sp,#0x20]', 'ldr w8,[x1,#0x10]', 'cmp w8,w2', 'b.ne {vout}', 'ldr w8,[x1,#0x24]', 'add x9,x1,#0x28', ('L', 'vl'), 'cbz w8,{vout}', 'ldr x10,[x9]', 'cbz x10,{vn}',
      'str s8,[x10,#0xd0]', 'str s9,[x10,#0xd4]', 'str s10,[x10,#0xd8]', ('L', 'vn'), 'add x9,x9,#8', 'sub w8,w8,#1', 'b {vl}',
      ('L', 'vout'), 'ldr x19,[sp,#0x50]', 'ldp d10,d11,[sp,#0x40]', 'ldp d8,d9,[sp,#0x30]', 'ldp x2,x3,[sp,#0x20]', 'ldp x0,x1,[sp,#0x10]', 'ldp x29,x30,[sp],#0x60', 'b @0x14cff90',
      ('L', 'X'), 'ldr w8,[x22,#4]', 'ldr x9,[x20,#0x10]', 'ldr x10,[x9,#0x238]', 'ldr x10,[x10,#0x10]', 'ldrb w10,[x10,#0x4f]', 'and w10,w10,#4', 'cbnz w10,{xt}', 'b @%#x' % (SITE5 + 4), ('L', 'xt'),
      'ldr x9,[x9,#0x78]', 'ldr d0,[x9,#0x100]', 'str d0,[sp,#0x50]', 'ldr s0,[x9,#0x108]', 'str s0,[sp,#0x58]', 'b @%#x' % (SITE5 + 8)]
C += [('L', 'W'), 'ldr x10,[x1,#0x238]', 'ldr x10,[x10,#0x10]', 'ldrb w10,[x10,#0x4f]', 'and w11,w10,#1', 'cbz w11,{w1}', 'add x11,x1,#0x624', 'ldr q4,[x11]', 'ldr q5,[x1,#0x420]', 'fmul v4.4s,v4.4s,v5.4s', 'mov v4.s[3],v2.s[3]', 'mov v2.16b,v4.16b',
      ('L', 'w1'), 'and w11,w10,#2', 'cbz w11,{w2}', 'add x11,x1,#0x630', 'ldr q4,[x11]', 'ldr q5,[x1,#0x430]', 'fmul v4.4s,v4.4s,v5.4s', 'mov v4.s[3],v3.s[3]', 'mov v3.16b,v4.16b', ('L', 'w2'), 'stp q2,q3,[x8]', 'b @%#x' % (SITE4 + 4)]
G = fwsw.make_gaps2(gapasm)(0x1200000, 0x12ff000); labels, code = G.assemble(C); code[SITE] = b(SITE, labels['S'], True); code[SITE2] = b(SITE2, labels['T'], True)
for a, l, k in ((SAVE, 'U', False), (SITE3, 'V', True), (SITE4, 'W', False), (SITE5, 'X', False)): code[a] = b(a, labels[l], k)
U = used(); assert not any((a + k) in U for a in code for k in range(4)), 'overlap'
write_ips(NAME, code); print(len(code), 'records, stub', hex(labels['S']), 'gaps', G.i)
