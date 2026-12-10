"""Owner 2026-12-09: "fix lysandre clipping in great knight" and "fix fianna ribbons in Badhbh Cath (make it closer to each other to avoid
clipping with flapping wings of the pegasus, make it sit floating a bit on the hip of the pegasus like cai on caladrius)".
Changing the outfit files themselves would change the cloth on foot too (checked in the cloth model: Fianna's ribbons would stand out
behind her), so each gets a copy used only on that mount (AssetTable rows: mount_variant_rows.py):
  CD_037q = Fianna's Part 3 outfit CD_037y, ribbon chains Rl_ / Rr_: root turned to point back, left 85 / right 75 degrees from straight down (70 hung onto the feathers in game; 80 / 80 looked uneven, left lower, owner 2026-12-09) (they hung
            down and out into the wing roots), stiffness (cloth_param[1]) 0.07 -> 0.25. (First try 2026-12-09: 90 degrees and 0.4 stood out
            flat and too high in game, owner.) Cloth model, Badhbh Cath idle: tips 34-41 cm apart (game 64), at the pegasus back.
  CD_045q = Lysander's Part 3 outfit CD_045y, cape chains Ml_ / Mt_ / Mr_: root turned back to 50 degrees from vertical, heading x 0.3
            of the game's, stiffness 0.05 -> 0.1. Cloth model, Great Knight (unicorn armour) idle: cape vertices inside horse + armour
            10 % -> 3-5 %; with Gilchris's cape collision on top (radius 0.06): 0 %. Second round (owner: left side twitching, right side clipping the lance):
            collision on the middle chain Mt_ only and the left chain Ml_ not turned; model: 0 % inside, the lance clear of the cape.
            Third round (owner: left arm and elbow clip into the cape): collision back on Ml_ (still not turned); model: Ml_ vertices more than
            1 cm inside his own body 14-18 % -> 1-3 %, but the twitch came back in game (owner). Fourth round: Ml_ without collision again;
            instead his left arm colliders Jnt_L_Arm1 / Arm2 radius 0.055 -> 0.12 (length 0.24 kept); model: 2-5 %.
            Blender pass (owner: "blender a model so its cape and cloth do not clip with anything"; blendwork/, 30 poses: idle, run, guard,
            Attack1/2/C, damage, charge): the 50-degree turn put the cape where the lance rests in the idle (25 cm behind his back), and the
            armour can't be met by the cape at all (game code, see CHANGES.md). Now: Mt_10 / Mr_20 turned to 35 degrees (Qs3), stiffness the
            game's (0.05), collision on Mt_, thicker left arm, and the cape's side corners shortened in the mesh (meshedit.corner: below 1.1 m,
            at |x| >= 0.20 the height above the hem x 0.4, fading to unchanged at |x| <= 0.05). Model: idle lance 0 crossings, cape in the
            armour idle 0-2 %, all 30 poses mean 0.6 % (max 11 %, AttackC end); lance still crosses in 3 attack poses.
Both first copies showed white in game (owner 2026-12-09): only the model name had changed, while the .matb still keyed the textures to the
old file (see texkey). Now every CD_xxxy string is renamed, as in the game's own copy CD_290m, and the .matb keys are recomputed.
  CD_027q = Ultand's Part 3 outfit CD_027y as Sentinel (owner 2026-12-09: lance poking through the cape, picked "A": the lance lies on top
            of the cape). In the Sentinel lance idle (AB_386FA_W2_IdleLoop) the shaft runs from her right hand up behind her and crossed the
            cape's right edge (chain Mt_3x, which drapes over her right arm). Root Mt_30 turned 15 degrees from straight down, heading in toward her back's centre
            (first try, straight down, still clipped a little in game). Cloth model: shaft crossings 2 -> 0, also none for a shaft 5 cm thick.
            Stiffness unchanged.
  CD_017q = Cai's Part 3 outfit CD_017y on Caladrius and the Ornius classes (owner 2026-12-09: "front train" clipping with the saddle). The front
            tunic panel is skinned to skirt chains Sk_0x / Sk_7x and sat inside the saddle (model: 38-65 % of their vertices more than 2 cm
            inside bird + armour). Roots Sk_00 / Sk_70 turned 90 degrees from straight down (pointing forward over the saddle), skirt stiffness
            (cloth_param[1] on Sk_00, the whole skirt) 0.05 -> 0.8. Model, armoured Ornius idle W1 / W2: 0 %.
            Blender pass (blendwork/fixer.py): the hip ribbons Rb_ sat in his hip / left thigh; body colliders Jnt_C_Hip, Jnt_C_Spine1,
            Jnt_L_Leg1, Loc_L_Leg2Col radius x1.5 (0.13 / 0.13 / 0.085 / 0.064 -> 0.195 / 0.195 / 0.1275 / 0.096). Model: Rb_ score 354 -> 0.
Only bone rotations (3 floats per root), one stiffness float per chain and the model's name string (+ its dictionary) change; the
stored inverse bind matrices stay, so the cloth mesh turns with its root bone. Source: the update's romfs (read-only)."""
import sys, os, struct, zstandard, shutil, numpy as np
sys.path[:0] = ['/home/claude/capework', '/mnt/c/Users/cheng/AppData/Local/Temp']
import skl, ud, resdic, re
re_escape = lambda b: re.escape(b)
SRC = '/mnt/user-data/uploads/131072/romfs/Character/CD/'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/'
def eul(R):
    y = np.arcsin(-np.clip(R[2, 0], -1, 1)); return [float(np.arctan2(R[2, 1], R[2, 2])), float(y), float(np.arctan2(R[1, 0], R[0, 0]))]
def mat(r):
    cx, cy, cz = np.cos(r[:3]); sx, sy, sz = np.sin(r[:3])
    return np.array([[cz*cy, cz*sy*sx - sz*cx, cz*sy*cx + sz*sx], [sz*cy, sz*sy*sx + cz*cx, sz*sy*cx - cz*sx], [-sy, cy*sx, cy*cx]])
import zlib
def texkey(name):
    """8-byte key after each texture name in a .matb (checked on the game's files): low 4 bytes = the model file's key, the same for every
    texture of the file (CDAcc_ ones too); high 4 bytes = CRC32 of the texture name without its _BC/_MU/_NM suffix (CD_037y_BC -> CRC32
    'CD_037y'; CDAcc_037y_BC -> CRC32 'CDAcc_037y'). The low word is a CRC32 of a string holding the model name followed by 13 fixed bytes
    (prefix unknown). Shown on 394 game matb files: for any two
    names of the same length the low words differ by the CRC's linear part of (name1 XOR name2) + 13 zero bytes (1108 pairs, 0 misses).
    So a renamed copy's low word is derived from its source's (same name length only)."""
    lo = LO[name] if name in LO else None
    if lo is None:
        s = SRCNAME[name]; L = lambda v: zlib.crc32(v) ^ zlib.crc32(bytes(len(v)))
        assert len(s) == len(name); lo = LO[s] ^ L(bytes(x ^ y for x, y in zip(s.encode(), name.encode())) + bytes(13))
    return struct.pack('<II', lo, zlib.crc32(name.encode()))
LO, SRCNAME = {}, {}
def learn(src):
    m = zstandard.ZstdDecompressor().decompress(open(SRC + src[3:] + '/' + src + '.matb.zst', 'rb').read(), max_output_size=1 << 20)
    i = m.find(struct.pack('<I', zlib.crc32(src.encode()))); assert i >= 4; LO[src] = struct.unpack_from('<I', m, i - 4)[0]
def rename(d, old, new):
    """Every string 'old...' in the bfres (model, shape, material names, the embedded CD_xxx.bntx file and its texture names) -> 'new...',
    same length, as the game's own copy CD_290m has it; then every dictionary holding one of them is rebuilt."""
    assert len(old) == len(new); bx = d.find(b'BNTX'); hits = [m.start() for m in re.finditer(re.escape(old), d)]
    for h in hits: d[h:h + len(new)] = new
    starts = set()
    for h in hits:   # length-prefixed strings: pointers go to the 2-byte length
        s0 = h - 2
        for base, lim in ((0, bx), (bx, len(d))):
            for i in range(base, lim - 8, 8):
                if struct.unpack_from('<Q', d, i)[0] == s0 - base:
                    for k in range(1, 400):
                        p = i - 16 - 16 * k
                        if p < base: break
                        if d[p:p + 4] not in (b'_DIC', bytes(4)): continue
                        n = struct.unpack_from('<i', d, p + 4)[0]
                        if k <= n < 4000 and struct.unpack_from('<I', d, p + 8)[0] == 0xFFFFFFFF: starts.add((p, base)); break   # root node ref = -1
    for p, base in sorted(starts):
        n = struct.unpack_from('<i', d, p + 4)[0]; keys = []
        for k in range(1, n + 1):
            q = struct.unpack_from('<Q', d, p + 16 + 16 * k)[0] + base; ln = struct.unpack_from('<H', d, q)[0]; keys.append(bytes(d[q + 2:q + 2 + ln]).decode('utf8'))
        t = resdic.build(keys)
        for j, (ref, l, rr) in enumerate(t): struct.pack_into('<IHH', d, p + 8 + 16 * j, ref, l, rr)
        print('  dictionary at', hex(p), keys[:6], '...' if len(keys) > 6 else '')
    print('  renamed', len(hits), 'strings,', len(starts), 'dictionaries rebuilt')
def collide(d, pat, R):
    """Gilchris's cape collision in place (cape_eshmel_grow.py finds no room in CD_045y): on every joint matching pat, the record
    cloth_z_limited [0] (z bend limit off, same as no record) becomes cloth_radius [R] (float) and cloth_z_angle (then unused) becomes
    cloth_use_capsule [1]; a joint that already has cloth_use_capsule keeps its cloth_z_angle. The two names are existing strings of the
    file; every record has its own data (checked); each joint's user-data dictionary is rebuilt."""
    bx = d.find(b'BNTX')
    def sp(t):
        h = [m.start() for m in re.finditer(re.escape(struct.pack('<H', len(t)) + t + b'\0'), d) if m.start() < bx]; assert len(h) == 1, t; return h[0]
    s_rad, s_cap = sp(b'cloth_radius'), sp(b'cloth_use_capsule'); B, _, _ = skl.bones(d); n = 0
    for bn in B:
        if not re.search(pat, bn['name']): continue
        o = bn['off']; udp, dic = struct.unpack_from('<QQ', d, o + 8); cnt = struct.unpack_from('<H', d, o + 0x32)[0]
        names = [skl.sstr(d, struct.unpack_from('<Q', d, udp + 0x40 * k)[0]) for k in range(cnt)]
        for k, nm in enumerate(names):
            e = udp + 0x40 * k; dp = struct.unpack_from('<Q', d, e + 8)[0]
            if nm == 'cloth_z_limited':
                struct.pack_into('<QQI', d, e, s_rad, dp, 1); d[e + 0x14] = 1; struct.pack_into('<f', d, dp, R)
            if nm == 'cloth_z_angle' and 'cloth_use_capsule' not in names:
                struct.pack_into('<QQI', d, e, s_cap, dp, 1); d[e + 0x14] = 0; struct.pack_into('<i', d, dp, 1)
        ptrs = [struct.unpack_from('<Q', d, udp + 0x40 * k)[0] for k in range(cnt)]; keys = [skl.sstr(d, q) for q in ptrs]
        assert len(set(keys)) == len(keys), keys; root = struct.unpack_from('<Q', d, dic + 16)[0]
        for k, (ref, l, r) in enumerate(resdic.build(keys)): struct.pack_into('<IHHQ', d, dic + 8 + 16 * k, ref, l, r, root if k == 0 else ptrs[k - 1])
        v = ud.userdata(d, o); assert [x[3] for x in resdic.read(d, dic)[1:]] == [x[0] for x in v]; n += 1
        print('  ', bn['name'], [(x[0], x[2]) for x in v if x[0] in ('cloth_radius', 'cloth_use_capsule', 'cloth_param')])
    assert n
def make(src, new, Q, stiff, coll=None, cols=None, mesh=None, stiffs=None, mount=None):
    learn(src); SRCNAME[new] = src
    d = skl.load(SRC + src[3:] + '/' + src + '.bfres.zst'); d0 = bytes(d); B, _, _ = skl.bones(d); bn = {b['name']: b for b in B}
    nt = 0
    for r, q in Q.items():
        b = bn[r]; R = mat(np.array(b['r'])) @ q; e = eul(R); assert np.allclose(mat(np.array(e)), R, atol=1e-5)
        struct.pack_into('<3f', d, b['srt_off'] + 12, *e); print(new, r, [round(x, 4) for x in b['r'][:3]], '->', [round(x, 4) for x in e])
        n = 0
        for name, ty, v, dp in ud.userdata(d, b['off']):
            if name == 'cloth_param' and stiff is not None: struct.pack_into('<f', d, dp + 4, stiff); n += 1; print('  cloth_param', [round(x, 3) for x in v], '-> stiffness', stiff)
        assert n <= (0 if stiff is None else 1), (r, n); nt += n
    assert stiff is None or nt >= 1, nt   # cloth_param sits on the group's first root only (Cai's Sk_70 has none)
    rename(d, src.encode(), new.encode())
    if coll: collide(d, *coll)
    for bname, rl in (cols or {}).items():   # body collider radius / length (bone user data 'col')
        k = 0
        for name, ty, v, dp in ud.userdata(d, bn[bname]['off']):
            if name == 'col': print('  col', bname, [round(x, 3) for x in v[:2]], '->', rl); struct.pack_into('<2f', d, dp, *rl); k += 1
        assert k == 1, (bname, k)
    for bname, sv in (stiffs or {}).items():   # cloth_param[1] (stiffness) on another chain root
        k = 0
        for name, ty, v, dp in ud.userdata(d, bn[bname]['off']):
            if name == 'cloth_param': print('  cloth_param', bname, [round(x, 3) for x in v], '-> stiffness', sv); struct.pack_into('<f', d, dp + 4, sv); k += 1
        assert k == 1, (bname, k)
    for bname in (mount or ()):   # cloth_param2[2] > 0: the chain group collides with the mount
        k = 0
        for name, ty, v, dp in ud.userdata(d, bn[bname]['off']):
            if name == 'cloth_param2': assert len(v) == 3, v; print('  cloth_param2', bname, [round(x, 3) for x in v], '-> mount 1.0'); struct.pack_into('<f', d, dp + 8, 1.); k += 1
        assert k == 1, (bname, k)
    if mesh:   # bind-pose mesh edit (blendwork/meshedit.py)
        sys.path.insert(0, '/home/claude/blendwork'); import meshedit
        print('  mesh', mesh[0], mesh[1:], 'vertices moved', getattr(meshedit, mesh[0])(d, *mesh[1:]))
    diff = sum(1 for i in range(len(d)) if d[i] != d0[i]); print(new, 'bytes changed', diff)
    os.makedirs(OUT + new[3:], exist_ok=True); open(OUT + new[3:] + '/' + new + '.bfres.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    m = bytearray(zstandard.ZstdDecompressor().decompress(open(SRC + src[3:] + '/' + src + '.matb.zst', 'rb').read(), max_output_size=1 << 20)); m0 = bytes(m)
    ho, hn = texkey(src), texkey(new); nlo = m.count(ho[:4]); nhi = m.count(ho)
    m[:] = m.replace(ho[:4], hn[:4]).replace(struct.pack('<I', zlib.crc32(src.encode())), hn[4:])
    n_ = m.count(src.encode() + b'_'); m[:] = m.replace(src.encode() + b'_', new.encode() + b'_')
    assert nlo >= nhi >= 1 and m.count(hn[:4]) == nlo and m.count(hn) == nhi
    assert len(m) == len(m0); print('  matb: file key', ho[:4].hex(), '->', hn[:4].hex(), 'x', nlo, '(every texture); name key', ho[4:].hex(), '->', hn[4:].hex(), 'x', nhi, '; texture names renamed', n_)
    open(OUT + new[3:] + '/' + new + '.matb.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(m)))
if __name__ == '__main__':
    import pickle
    Q = pickle.load(open('/home/claude/capework/mvQ.pkl', 'rb'))   # copy of Temp/mvQ.pkl + 'CD_017y_tuck' (blendwork/cai_tuck.py)
    make('CD_037y', 'CD_037q', Q['CD_037y'], 0.25)
    make('CD_045y', 'CD_045q', Q['CD_045y'], None, ('__Mt_', 0.06), {'Jnt_L_Arm1': (0.10, 0.24), 'Jnt_L_Arm2': (0.10, 0.24)},
         ('corner', '__M[ltr]_', 0.05, 0.20, 1.1, 0.4), {'Jnt_C_ClothCD1__Ml_00': 0.02})   # Blender pass: cape turned 35 degrees, side corners shortened; 2026-12-09: left arm 0.12 -> 0.10 + left flap stiffness 0.02 (it puffed out)
    make('CD_027y', 'CD_027q', Q['CD_027y'], None)   # Ultand as Sentinel
    make('CD_017y', 'CD_017q', Q['CD_017y_hang20'], 0.3, None, {'Jnt_C_Hip': (0.195, 0.06), 'Jnt_C_Spine1': (0.195, 0.05), 'Jnt_L_Leg1': (0.1275, 0.34),
         'Loc_L_Leg2Col': (0.096, 0.38)}, ('shorten_wrap', '__Sk_[057]|__Sz_', 0.90, 0.10), mount=['Jnt_C_ClothCD1__Sk_00'])   # 2026-12-10: even hem (owner: "trim the front train so they are even length"): no taper, and the side strips (right Sk_5, left Sz_) shortened with the panel. 2026-12-10: shorten_wrap (owner: "still weird folding on his front train (right side)": the part wrapping round his right side had been pulled forward over itself; hem now slants into the full-length right side strip). 2026-12-10: depth compressed with the height (shorten_flat; owner: "some weird wrinkling"). 2026-12-10: shortened again, x0.35 -> x0.10 (owner: "still clipping, either make it shorter"; model: panel inside the saddle 22 % -> 0). 2026-12-09: front panel hangs 20 deg forward behind the saddle front, shortened in the mesh (below y 0.90 x0.35), skirt stiffness 0.3, skirt collides with the bird (the 90 deg fold back was rejected); Cai on Caladrius and the Ornius classes; Blender pass: hip ribbons Rb_ kept off his hip / left thigh

