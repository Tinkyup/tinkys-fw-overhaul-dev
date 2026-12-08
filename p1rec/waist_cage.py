"""Owner 2026-12-08: "potential clipping of the models like olympia and mu's waist metal cage on top of their skirt train".
Mu's CD_048y, Olympia's CD_050 and CD_050y, and the same hoops on Noctula's CD_090y and the Battle Monk bodies CD_376a-d / 377a, b, x: the metal hoops at the waist hang from the hips / spine (cloth chains Ql / Qr, which only
collide with the legs), while the game's clips lift the skirt itself with the bones Jnt_C_SkirtA0..H0. The skirt goes through the metal.
Change: the metal follows the skirt. Hoop vertices move from Ql_* / Qr_* to the side-back skirt bones Jnt_C_SkirtC0 / F0; on CD_050y the
long side blade's lower links (Ql_02, 03) go to the skirt cloth joint next to them (Sk_20 / Sk_50). The metal is also turned out 6 degrees
around its top and moved out 1.5 cm (below y 0.72 only shifted, so the blade stays near the skirt). The hoops therefore no longer swing on their own. Index, position, normal and tangent of those
vertices only, plus the shape's bone list where it lacked the new bones. All LODs share the vertices. The same models are used
in story scenes. Built from the game dump each time (idempotent)."""
import sys, struct, numpy as np
sys.path[:0] = ['/home/claude/p1rec', '/home/claude/capework']
from bfresw import zread, zwrite, bfres_shapes, sstr, Q, I, H
import skl, bindpose
def unpack(u):
    v = np.stack([(u >> s) & 0x3ff for s in (0, 10, 20)], -1).astype(int); v[v > 511] -= 1024; return np.maximum(v / 511., -1)
def pack(v, u):
    v = np.round(v / np.linalg.norm(v, axis=1, keepdims=True) * 511).astype(int) & 0x3ff
    return (v[:, 0] | v[:, 1] << 10 | v[:, 2] << 20).astype(np.uint32) | (u & 0xc0000000)
SRC = '/mnt/user-data/uploads/131072/romfs/Character/CD/%s/CD_%s.bfres.zst'
DST = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/%s/CD_%s.bfres.zst'
DEG, OUT, LOW = 6., .015, .72
W4 = {0x519: 4, 0x518: 3, 0x517: 2}; I4 = {0x30b: 4, 0x309: 2}
def build(m):
    d0 = zread(SRC % (m, m)); d = bytearray(d0); bs, _, _ = skl.bones(bytearray(d0)); NM = [b['name'] for b in bs]
    o = d0.find(b'FSKL'); mt = Q(d, o + 0x18); ns = H(d, o + 0x3a); mtb = struct.unpack_from('<%dH' % ns, d, mt); pal = {NM[x]: k for k, x in enumerate(mtb)}
    new = {}
    for side, c, s0 in (('Jnt_L_ClothCD1__Ql_0', 'Jnt_C_SkirtC0', 'Jnt_C_ClothCD1__Sk_20'), ('Jnt_R_ClothCD1__Qr_0', 'Jnt_C_SkirtF0', 'Jnt_C_ClothCD1__Sk_50')):
        for k in range(5):
            if side + str(k) in pal: new[side + str(k)] = s0 if m == '050y' and k in (2, 3) else c
    rm = {pal[a]: pal[b] for a, b in new.items()}; gone = {NM.index(a): NM.index(b) for a, b in new.items()}
    px, py = bindpose.world(d0)['Jnt_L_ClothCD1__Ql_00'][:2, 3]
    base = Q(d, Q(d, 0xb0) + 8); md = Q(d, 0x28); log = []; touched = set()
    for si in range(H(d, md + 0x6a)):
        o = Q(d, md + 0x28) + 0x60 * si; name = sstr(d, Q(d, o + 8)).decode(); v = Q(d, o + 0x10); nb = d[v + 0x4d]; nv = I(d, v + 0x50); starts = []; p = base + I(d, v + 0x48)
        st = [I(d, Q(d, v + 0x38) + 0x10 * k) for k in range(nb)]
        for k in range(nb): starts.append(p); p = (p + I(d, Q(d, v + 0x30) + 0x10 * k) + 7) & ~7
        at = {}
        for k in range(d[v + 0x4c]):
            a = Q(d, v + 8) + 0x10 * k; at[sstr(d, Q(d, a)).decode()] = (struct.unpack_from('>H', d, a + 8)[0], starts[d[a + 0xe]] + H(d, a + 0xc), st[d[a + 0xe]])
        if '_w0' not in at or at['_w0'][0] not in W4 or at['_i0'][0] not in I4: assert 'PartsB' not in name and '_Dress__' not in name, (name, at); log.append((name, 'skipped', hex(at.get('_i0', (0,))[0]))); continue
        get = lambda n, c, t: np.array([np.frombuffer(d0, t, c, at[n][1] + at[n][2] * i) for i in range(nv)])
        ni = I4[at['_i0'][0]]; nw = W4[at['_w0'][0]]; X = get('_i0', ni, 'u1').astype(int); w = get('_w0', nw, '<f4').astype(float); k = min(ni, nw)
        on = np.isin(X[:, :k], list(rm)) & (w[:, :k] > 0); cw = (w[:, :k] * on).sum(1); hit = np.nonzero(on.any(1))[0]
        if not len(hit): continue
        assert at['_p0'][0] == 0x518 and at['_n0'][0] == at['_t0'][0] == 0x20e, (name, at)
        P = get('_p0', 3, '<f4').astype(float)[hit]; nN, nT = get('_n0', 1, '<u4')[hit, 0], get('_t0', 1, '<u4')[hit, 0]
        left = np.array([any(NM[mtb[X[i, j]]].startswith('Jnt_L_') for j in range(k) if on[i, j]) for i in hit]); s = np.where(left, 1., -1.); a = np.radians(DEG) * s * cw[hit]
        ca, sa = np.cos(a), np.sin(a); x, y = P[:, 0] - s * px, P[:, 1] - py
        R = lambda V: np.c_[ca * V[:, 0] - sa * V[:, 1], sa * V[:, 0] + ca * V[:, 1], V[:, 2]]
        yc = np.maximum(y, LOW - py); low = y < LOW - py                  # below the hoop's bar (Olympia's blade): shift only, no further turn
        Pn = P.copy(); Pn[:, 0] += ca * x - sa * yc + s * OUT * cw[hit] - x; Pn[:, 1] += sa * x + ca * yc - yc
        ca, sa = np.where(low, 1., ca), np.where(low, 0., sa)
        N, T = pack(R(unpack(nN)), nN), pack(R(unpack(nT)), nT)
        for j, i in enumerate(hit):
            for n, b in (('_p0', struct.pack('<3f', *Pn[j])), ('_n0', struct.pack('<I', N[j])), ('_t0', struct.pack('<I', T[j])), ('_i0', bytes(rm.get(int(z), int(z)) if q < k and on[i, q] else int(z) for q, z in enumerate(X[i])))):
                z = at[n][1] + at[n][2] * int(i); d[z:z + len(b)] = b; touched.update(range(z, z + len(b)))
        log.append((name, '%d of %d' % (len(hit), nv), 'max move %.3f' % np.linalg.norm(Pn - P, axis=1).max(), 'partly metal', int((cw[hit] < .99).sum())))
        lp, ln = Q(d, o + 0x20), H(d, o + 0x58); L = list(struct.unpack_from('<%dH' % ln, d, lp)); assert all(x in L for x in (NM.index('Jnt_L_ClothCD1__Ql_00'), NM.index('Jnt_R_ClothCD1__Qr_00'))), L
        miss = [b for a, b in gone.items() if a in L and b not in L]
        if miss:                               # the shape's own bone list: the old roots' entries become the new bones
            assert 'PartsB' in name or 'Shadow' in name, (name, [NM[x] for x in miss]); L2 = [gone.get(x, x) for x in L]; struct.pack_into('<%dH' % ln, d, lp, *L2); touched.update(range(lp, lp + 2 * ln)); log.append(('bone list', [NM[x] for x in L], [NM[x] for x in L2]))
    df = np.nonzero(np.frombuffer(bytes(d), np.uint8) != np.frombuffer(d0, np.uint8))[0]; assert set(df.tolist()) <= touched and len(d) == len(d0)
    for a, b in zip(bfres_shapes(d0), bfres_shapes(bytes(d))): assert a[0] == b[0] and (a[3] == b[3]).all()
    zwrite(DST % (m, m), d); print(m, log, 'palette', {a[-5:]: b[6:] for a, b in new.items()}, 'bytes changed', len(df))
for m in ('048y', '050', '050y', '090y', '376a', '376b', '376c', '376d', '377a', '377b', '377x'): build(m)
