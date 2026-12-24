"""Mars's special outfit CD_x04: the inner wrap stays inside the long coat, and the coat moves more freely (owner,
2026-12-23: "mars back inside fabric is glitching a bit? also back cape looks stiff and is not flowing").

What the game's cloth code (131072: reader 0xA67080, step 0xA68640, limits 0xA69240) does with this model:
- The wrap comes from the class outfit CD_420a, which has no coat. Its rear cloth (Sk_3x, Sk_4x, Sk_5x) swings out
  through the coat, because the coat only collides with narrow capsules on the bare hips and legs.
- The coat's centre strip (Mt) may bend only within 10 to 35 degrees at each joint, and its default damping removes
  half of its speed at every step. Both are the settings of the original CD_004.

fit():
- Draws the rear wrap in toward the legs: a vertex more than RMIN from the leg line (x -0.1..0.1, z -0.02) loses
  TUCK x (its weight on SOFT) of the excess. The order of the layers is kept. Dress and shadow, all detail levels.
- Widens the leg capsules toward the size of the class outfit's own trouser capsules (0.16 and 0.18).
- Wider bend range, less damping, slightly lighter side strips, larger cloth radius for the coat's three strips.
  Mt had no cloth_param. The unused cloth_z_angle of Mt_01 (cloth_z_limited is 0) becomes that record.
No size or offset changes. A model already fitted comes back unchanged. Skeleton, weights, textures, materials and
index buffers are untouched."""
import re
import struct

import numpy as np

import armour as A
from braids import skl
from capework import resdic   # not the byte-key resdic of the table tools

TUCK, RMIN = .75, .11
SOFT = re.compile('__Sk_[345]|Skirt[CDEF]')
COAT = re.compile(r'__(Mt|Rl|Rr)_0(\d)$')
RADIUS = .09
LIMITS = {'Mt': {1: (5, 70), 2: (-10, 55), 3: (-10, 55)},
          'Rl': {1: (0, 70), 2: (-20, 60), 3: (-10, 60)},
          'Rr': {1: (0, 70), 2: (-20, 60), 3: (-10, 60)}}
DAMPING, STIFFNESS, GRAVITY = .2, .03, .85
# The sword's sheath hangs over the left thigh. A wider capsule there pushes the coat into the sheath while he idles.
LEGS = {'Loc_L_Leg2Col': .16, 'Loc_R_Leg2Col': .16, 'Jnt_R_Leg1': .16, 'Jnt_L_Leg1': .125}


def records(d):
    """{bone: {name: (record offset, type, count, data offset)}} and {bone: skeleton entry offset}."""
    out, off = {}, {}
    for b in skl.bones(d)[0]:
        o = off[b['name']] = b['off']
        base = A.Q(d, o+8)
        r = out[b['name']] = {}
        for k in range(A.H(d, o+0x32)):
            e = base+0x40*k
            r[skl.sstr(d, A.Q(d, e))] = (e, d[e+0x14], A.I(d, e+0x10), A.Q(d, e+8))
    return out, off


def floats(d, r):
    assert r[1] == 1, r
    return struct.unpack_from('<%df' % r[2], d, r[3])


def fitted(d):
    return 'cloth_param' in records(d)[0]['Jnt_C_ClothCD1__Mt_01']


def garments(d):
    """Indices of the dress and its shadow model."""
    return [i for i, s in enumerate(A.bfres_shapes(d)) if '_Dress__' in s[0] or s[0].startswith('ShadowModel__')]


def soft(d, i, shape):
    """Weight of every vertex on the wrap's rear bones."""
    a = shape[4]
    n = d[A.sh(d, i)+90]
    hit = np.array([bool(SOFT.search(s)) for s in A.slots(bytes(d))])
    w = np.ascontiguousarray(a['_w0'][1][:, :4*n]).view('<f4')
    return (w*hit[a['_i0'][1][:, :n].astype(int)]).sum(1)


def positions(d, i, shape):
    """Writable view of a shape's vertex buffer and its position field."""
    stride = shape[4]['_p0'][1].strides[0]
    v = A.Q(d, A.sh(d, i)+16)
    buf = np.ndarray((len(shape[1]), stride), 'u1', d, A.pool(d)+A.I(d, v+72))
    o = stride-shape[4]['_p0'][1].shape[1]
    pos = buf[:, o:o+12].view('<f4')
    assert np.array_equal(pos, shape[1])
    return buf, pos


def faces(d, i):
    out = []
    o = A.sh(d, i)
    for l in range(d[o+91]):
        m = A.Q(d, o+24)+56*l
        assert A.H(d, m+52) == 1 and A.I(d, m+40) == 1
        f = np.frombuffer(d, '<u2', A.I(d, m+44), A.pool(d)+A.I(d, m+32)).astype(int).reshape(-1, 3)
        out.append(f+A.I(d, m+48))
    return np.vstack(out)


def tucked(xyz, amount):
    p = xyz.astype(float)
    dx, dz = p[:, 0]-p[:, 0].clip(-.1, .1), p[:, 2]+.02
    r = np.hypot(dx, dz)
    k = 1-TUCK*amount*np.maximum(r-RMIN, 0)/np.maximum(r, 1e-6)
    p[:, 0] += dx*(k-1)
    p[:, 2] += dz*(k-1)
    return p


def fit(raw):
    if fitted(raw):
        return raw
    d = bytearray(raw)
    shapes = A.bfres_shapes(raw)
    for i in garments(raw):
        buf, pos = positions(d, i, shapes[i])
        old = pos.copy()
        amount = soft(raw, i, shapes[i])
        m = amount > 0
        pos[m] = tucked(old, amount)[m]
        if '_Dress__' in shapes[i][0]:
            f = faces(d, i)
            live = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
            A.refit_frames(buf, old, f[live])
    rec, off = records(raw)
    for bone, r in rec.items():
        m = COAT.search(bone)
        if m and int(m[2]):
            assert struct.unpack_from('<i', raw, r['cloth_y_limited'][3])[0] == 1
            assert r['cloth_y_angle'][2] == 2 and r['cloth_radius'][2] == 1
            struct.pack_into('<2f', d, r['cloth_y_angle'][3], *LIMITS[m[1]][int(m[2])])
            struct.pack_into('<f', d, r['cloth_radius'][3], RADIUS)
        elif m and m[1] != 'Mt':
            assert r['cloth_param'][2] == 3
            struct.pack_into('<3f', d, r['cloth_param'][3], DAMPING, STIFFNESS, GRAVITY)
    for bone, radius in LEGS.items():
        assert rec[bone]['col'][1] == 1
        struct.pack_into('<f', d, rec[bone]['col'][3], radius)
    # Mt: turn the unused cloth_z_angle into cloth_param and rebuild that joint's dictionary.
    bone = 'Jnt_C_ClothCD1__Mt_01'
    r = rec[bone]
    e, kind, count, data = r['cloth_z_angle']
    assert (kind, count) == (1, 2) and struct.unpack_from('<i', raw, r['cloth_z_limited'][3])[0] == 0
    name = A.Q(raw, rec['Jnt_L_ClothCD1__Rl_00']['cloth_param'][0])
    struct.pack_into('<Q', d, e, name)
    struct.pack_into('<2f', d, data, DAMPING, STIFFNESS)
    dic = A.Q(raw, off[bone]+0x10)
    names = [A.Q(d, A.Q(d, off[bone]+8)+0x40*k) for k in range(len(r))]
    assert [n[3] for n in resdic.read(raw, dic)[1:]] == list(r)
    root = A.Q(raw, dic+16)
    for k, node in enumerate(resdic.build([skl.sstr(d, n) for n in names])):
        struct.pack_into('<IHHQ', d, dic+8+16*k, *node, root if k == 0 else names[k-1])
    return bytes(d)


def check(before, after):
    """Asserts that only what fit() names has changed. Returns the largest vertex move in metres."""
    assert len(before) == len(after) and not fitted(before) and fitted(after)
    allowed = np.zeros(len(before), bool)
    sa, sb = A.bfres_shapes(before), A.bfres_shapes(after)
    assert [s[0] for s in sa] == [s[0] for s in sb]
    move = 0
    for i in garments(before):
        a, b = sa[i], sb[i]
        delta = np.linalg.norm(b[1].astype(float)-a[1], axis=1)
        s = soft(before, i, a)
        assert not delta[s == 0].any() and np.isfinite(b[1]).all()
        # Drawn in only, so the original bounding boxes still hold.
        assert (np.abs(b[1][:, 0]) <= np.abs(a[1][:, 0])+1e-6).all()
        assert (np.abs(b[1][:, 2]+.02) <= np.abs(a[1][:, 2]+.02)+1e-6).all()
        move = max(move, delta.max())
        stride = a[4]['_p0'][1].strides[0]
        v = A.Q(before, A.sh(before, i)+16)
        o = stride-a[4]['_p0'][1].shape[1]
        start = A.pool(before)+A.I(before, v+72)
        rows = np.zeros((len(a[1]), stride), bool)
        rows[:, o:o+12] = (s > 0)[:, None]
        if '_Dress__' in a[0]:
            rows[:, 28:36] = True
        allowed[start:start+rows.size] |= rows.ravel()
    ra, off = records(before)
    rb, _ = records(after)
    data = [(bone, n, r[3]) for bone, x in ra.items() for n, r in x.items()]
    edited = {}
    for bone, x in ra.items():
        m = COAT.search(bone)
        names = []
        if m and int(m[2]):
            names = ['cloth_y_angle', 'cloth_radius']
        elif m and m[1] != 'Mt':
            names = ['cloth_param']
        if bone in LEGS:
            names = ['col']
        if bone.endswith('Mt_01'):
            names.append('cloth_z_angle')
            allowed[x['cloth_z_angle'][0]:x['cloth_z_angle'][0]+8] = True
            dic = A.Q(before, off[bone]+0x10)
            allowed[dic+8:dic+24+16*len(x)] = True
            nodes = resdic.read(after, dic)
            assert [n[3] for n in nodes[1:]] == list(rb[bone])
            assert [n[:3] for n in nodes] == resdic.build(list(rb[bone]))
        for n in names:
            edited[x[n][3]] = bone, n
            allowed[x[n][3]:x[n][3]+4*(1 if n == 'col' else x[n][2])] = True
    # No edited value is shared with another record.
    assert all(p not in edited or edited[p] == (bone, n) for bone, n, p in data)
    diff = np.frombuffer(before, 'u1') != np.frombuffer(after, 'u1')
    assert not (diff & ~allowed).any(), 'bytes outside the fit changed'
    assert fit(after) == after
    return move
