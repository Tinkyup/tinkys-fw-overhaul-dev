"""Remove Kalla's middle skirt layers and hang the garlands from the waistband.

Later pass over kalla_plates.py. Drops the mint flounce, the pink scallops
under the gold pleats and the teal middle skirt, so only the feathered train
remains below the pleats. Lines the pleats, widens the top of the train
around the hips and rebuilds both garlands as a mirrored pair.

  blender ... -P kalla_waist.py -- in.blend kmotion2.npz out.blend
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DRESS = 'Kalla • CD_419a_Dress'
TIER = 'Kalla • Apsaras middle skirt'
NAME = 'Kalla • Leaf garlands'
JEWELS = 'Kalla • Apsaras hip jewels'
PERSONAL = 'Kalla • Original • CD_007_Dress'
MARK = 'fw_waist_garlands'
HEM = 57
SHADE, GREEN, SAGE, PALE = (87, 1025), (1875, 70), (898, 290), (1600, 559)
# Angle from the front and height of each garland, in degrees and metres.
# Both ends reach the waistband. The middle hangs under the hip plate.
PATH = np.array([(30, .918), (33, .898), (37, .874), (43, .857), (52, .845),
                 (63, .832), (76, .821), (90, .815), (104, .819), (117, .829),
                 (128, .843), (137, .857), (143, .873), (147, .896), (150, .918)])
ROOTS = np.linspace(47, 133, 11)
# Leaf width follows its length by this power. 0 keeps every leaf the same.
FULL = 0
# How far a leaf tip follows the cloth behind it instead of its root.
BEND = 1
LENGTH = [.086, .096, .106, .113, .118, .120, .118, .113, .106, .096, .086]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def unit(x):
    return x/np.linalg.norm(x, axis=-1, keepdims=True)


def tree(p, f):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)


class Motion:
    def __init__(self, path):
        with np.load(path) as m:
            self.bones = [str(b) for b in m['bones']]
            self.keys = [str(k) for k in m['keys']]
            self.M = m['M']

    def pose(self, p, W):
        u = W.max(0) > 0
        return np.einsum('ekij,nk,nj->eni', self.M[:, u], W[:, u],
                         np.c_[p, np.ones(len(p))], optimize=True)[:, :, :3].astype('f')


def grab(obj, fit):
    """Vertices, triangles, face UVs in pixels and dense skin weights."""
    mesh = obj.data
    p = np.array([(v.co.x, v.co.z, -v.co.y) for v in mesh.vertices])
    f = np.array([t.vertices[:] for t in mesh.polygons])
    uv = np.array([u.uv[:] for u in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    uv = np.stack([uv[:, :, 0], 1-uv[:, :, 1]], 2)*2048
    ix = [fit.bones.index(g.name) if g.name in fit.bones else -1 for g in obj.vertex_groups]
    W = np.zeros((len(p), len(fit.bones)))
    for v in mesh.vertices:
        for g in v.groups:
            if g.weight > 0:
                assert ix[g.group] >= 0, obj.vertex_groups[g.group].name
                W[v.index, ix[g.group]] += g.weight
    return p, f, uv, W/W.sum(1)[:, None]


def dress_parts(p, f, uv):
    """Face masks: train, flounce, gold pleats, pink scallops."""
    from kalla_silhouette import shells
    ids = shells(p, f)[f[:, 0]]
    size = {n: ids == g for g in np.unique(ids) for n in [(ids == g).sum()] if n in (3307, 1172, 1635)}
    assert set(size) == {3307, 1172, 1635}
    # The pleats end on a common row of the sheet, where the scallops start.
    v = uv[:, :, 1].max(1)
    fan = size[1635]
    row = np.flatnonzero(fan & (v <= 474))
    # A few scallop tips also reach this row. Keep the one connected ring.
    ring = shells(p, f[row])[f[row][:, 0]]
    pleats = np.zeros(len(f), bool)
    pleats[row[ring == np.bincount(ring).argmax()]] = True
    pink = fan & ~pleats
    assert pleats.sum() == 323, pleats.sum()
    print('Pink', pink.sum(), 'gold', pleats.sum(), flush=True)
    return size[3307], size[1172], pleats, pink


def limit(W, n=4):
    W = W.copy()
    np.put_along_axis(W, np.argsort(-W, axis=1)[:, n:], 0, 1)
    return W/W.sum(1)[:, None]


def exposed(fit, body, cloth):
    """Hip points outside the cloth, as (sample, cloth face, depth) rows.

    A point counts when nothing covers it outward but cloth lies behind it.
    Contact with the hidden lining does not count.
    """
    p, faces, W = body
    tri = p[faces]
    q = np.vstack([p[np.unique(faces)], tri.mean(1)]+[tri[:, [j, (j+1) % 3]].mean(1) for j in range(3)])
    w = np.vstack([W[np.unique(faces)], W[faces].mean(1)]+[W[faces[:, [j, (j+1) % 3]]].mean(1) for j in range(3)])
    out = unit(q*[1, 0, 1])
    P = fit.pose(q, w)
    d = unit(np.einsum('ekij,nk,nj->eni', fit.M[:, :, :3, :3], w, out, optimize=True))
    rows = []
    for e, (points, f) in enumerate(cloth):
        t = tree(points, f)
        for i in range(len(q)):
            if t.ray_cast(tuple(P[e, i]+d[e, i]*.0002), tuple(d[e, i]), .12)[0] is not None:
                continue
            h = t.ray_cast(tuple(P[e, i]), tuple(-d[e, i]), .045)
            if h[0] is not None:
                rows.append((e, h[2], h[3]))
    return rows


def widen(p, W, faces, body, fit):
    """Push the train's narrow top outside the hips over the motion samples."""
    top = np.unique(faces[(p[faces][:, :, 1] > .56).any(1)])
    local = np.full(len(p), -1)
    local[top] = np.arange(len(top))
    f = local[faces[np.isin(faces, top).all(1)]]
    q0, w = p[top], W[top]
    out = unit(q0*[1, 0, 1])
    # Hold the waist seam and let the widening die out down the petals.
    allow = .034*smooth((q0[:, 1]-.58)/.09)*smooth((.935-q0[:, 1])/.03)
    c = np.c_[np.arctan2(q0[:, 0], q0[:, 2])*.16, q0[:, 1]]
    d = np.linalg.norm(c[:, None]-c[None], axis=2)
    near = d < .016
    blend = np.exp(-.5*(d/.018)**2)*(d < .055)
    blend /= blend.sum(1)[:, None]
    lift = np.zeros(len(top))
    for step in range(12):
        P = fit.pose(q0+out*lift[:, None], w)
        rows = exposed(fit, body, [(x, f) for x in P])
        need = np.zeros(len(top))
        for _, k, depth in rows:
            need[f[k]] = np.maximum(need[f[k]], depth+.003)
        count = np.bincount([e for e, _, _ in rows], minlength=len(P))
        print('Hip points outside the train, pass', step, count.sum(), 'in', (count > 0).sum(),
              'samples, at rest', count[0], 'max lift mm', round(lift.max()*1000, 1), flush=True)
        more = np.minimum(lift+.8*(blend @ np.array([need[m].max() for m in near])), allow)
        if np.abs(more-lift).max() < 1e-4:
            break
        lift = more
    print('Left over', [(fit.keys[e], int(count[e])) for e in np.argsort(-count)[:12] if count[e]], flush=True)
    q = p.copy()
    q[top] = q0+out*lift[:, None]
    return q


class Shape:
    def __init__(self):
        self.p, self.w, self.f, self.uv, self.parts = [], [], [], [], []

    def point(self, p, w):
        self.p.append(p)
        self.w.append(w)
        return len(self.p)-1

    def sweep(self, rings, colors, label, stem=0):
        start = len(self.f)
        n = len(colors)

        def add(face, color, coords):
            self.f.append(face)
            self.uv.append((np.array(coords)*[6, 11]+color)/2048)
        for j, (r, s) in enumerate(zip(rings, rings[1:])):
            x, y = (1, -1) if j % 2 else (-1, 1)
            for h, color in enumerate(colors):
                if j < stem:
                    color = GREEN
                k = (h+1) % n
                add((r[h], r[k], s[k]), color, [(-1, x), (1, x), (1, y)])
                add((r[h], s[k], s[h]), color, [(-1, x), (1, y), (-1, y)])
        for ids in [rings[0][::-1], rings[-1]]:
            for h in range(1, n-1):
                add((ids[0], ids[h], ids[h+1]), GREEN, [(-1, 0), (1, 1), (1, -1)])
        self.parts.append((label, start, len(self.f)))


def garlands(p, f, W, jewels, fit, low=False):
    """One garland from the left side's surfaces, mirrored with mirrored skin.

    With low the parts below the pleat hem rest on the train and follow it.
    """
    pleats, train = f
    cover = tree(p, pleats)
    under = tree(p, train)
    mirror = [fit.bones.index(swap(b)) if swap(b) in fit.bones else k for k, b in enumerate(fit.bones)]

    def cast(t, a, y):
        d = np.array([np.sin(a), 0, np.cos(a)])
        o = np.array([0, y, 0])+d*.6
        h = t.ray_cast(tuple(o), tuple(-d), .55)
        return (.6-h[3], h[2], np.asarray(h[0])) if h[0] is not None else None

    def skin(faces, hit):
        tri = faces[hit[1]]
        a = np.vstack([p[tri].T, np.ones(3)])
        b = np.linalg.lstsq(a, np.r_[hit[2], 1], rcond=None)[0].clip(0)
        return (b/b.sum()) @ W[tri]

    def both(a, y, t, faces):
        """Outermost radius of the two sides, with their averaged skin."""
        one, two = cast(t, a, y), cast(t, -a, y)
        have = [h for h in (one, two) if h]
        assert have, (np.degrees(a), y)
        w = []
        if one:
            w.append(skin(faces, one))
        if two:
            w.append(skin(faces, two)[mirror])
        return max(h[0] for h in have), np.mean(w, 0)

    hem = {}

    def seat(deg, y):
        """Radius and skin just outside the pleats, continued below the hem."""
        a = np.radians(deg)
        key = round(float(deg), 2)
        if key not in hem:
            rows = []
            for h in np.arange(.800, .932, .004):
                if cast(cover, a, h) or cast(cover, -a, h):
                    rows.append((h,)+both(a, h, cover, pleats))
            hem[key] = rows
        rows = hem[key]
        h = np.array([r[0] for r in rows])
        r = np.interp(y, h, [q[1] for q in rows])
        if y < h[0]:
            r += (h[0]-y)*.9
        k = np.argmin(abs(h-y))
        w = rows[k][2]
        if low and y < h[0]:
            deep = both(a, y, under, train)
            r = max(deep[0], rows[0][1])
            t = smooth((h[0]-y)/.03)
            w = w*(1-t)+deep[1]*t
        return r, w

    from numpy import interp
    span = np.linspace(PATH[0, 0], PATH[-1, 0], 49)

    def spline(x, xs, ys):
        m = np.gradient(ys, xs)
        j = np.clip(np.searchsorted(xs, x)-1, 0, len(xs)-2)
        d = xs[j+1]-xs[j]
        t = (x-xs[j])/d
        return ((1+2*t)*(1-t)**2*ys[j]+t*(1-t)**2*d*m[j]+t*t*(3-2*t)*ys[j+1]+t*t*(t-1)*d*m[j+1])

    def line(drop, gap):
        """Sampled path: positions, weights, outward directions."""
        height = np.array([spline(a, PATH[:, 0], PATH[:, 1]) for a in span])
        fall = np.sin(np.pi*(span-span[0])/(span[-1]-span[0]))**.5
        height -= drop*fall
        got = [seat(a, y) for a, y in zip(span, height)]
        r = np.array([g[0] for g in got])
        w = np.array([g[1] for g in got])
        # Bridge the pleat valleys, then even out the curve and the skin.
        env = np.array([r[max(0, k-1):k+2].max() for k in range(len(r))])
        for _ in range(3):
            env[1:-1] = np.maximum(r[1:-1], .25*env[:-2]+.5*env[1:-1]+.25*env[2:])
            w[1:-1] = .25*w[:-2]+.5*w[1:-1]+.25*w[2:]
        env += gap*fall+.002
        a = np.radians(span)
        out = np.c_[np.sin(a), np.zeros(len(a)), np.cos(a)]
        return out*env[:, None]+np.c_[0*a, height, 0*a], limit(w), out

    upper, lower = line(0, .006), line(.013, .007)
    shape = Shape()

    def wire(row, label, r):
        q, w, out = row
        rings = []
        for j in range(len(q)):
            t = unit(q[min(j+1, len(q)-1)]-q[max(0, j-1)])
            axis = unit(np.cross(out[j], t))
            nose = np.cross(t, axis)
            rings.append([shape.point(q[j]+r*(v*nose+u*axis), w[j])
                          for u, v in [(1, 0), (.55, .83), (-.55, .83), (-1, 0), (0, -.8)]])
        shape.sweep(rings, [GREEN, SAGE, SAGE, GREEN, SHADE], label)

    wire(upper, ('vine', 1, True), .0042)
    wire(lower, ('vine', 1, False), .0042)
    section = [(1, 0), (.66, .18), (.07, .23), (-.07, .23), (-.66, .18), (-1, 0), (-.52, -.14), (.52, -.14)]
    for j, (deg, size) in enumerate(zip(ROOTS, LENGTH)):
        a = np.radians(deg)
        root = np.array([interp(deg, span, lower[0][:, k]) for k in range(3)])
        w0 = np.array([interp(deg, span, lower[1][:, k]) for k in range(len(fit.bones))])
        out = np.array([np.sin(a), 0, np.cos(a)])
        side = np.array([np.cos(a), 0, -np.sin(a)])
        r0 = np.hypot(root[0], root[2])
        # Lie just over the train below the hem.
        y1 = root[1]-size*.86
        r1, w1 = both(a, y1, under, train)
        tip = out*max(r1+.016, r0+size*.18)+[0, y1, 0]
        tip = root+unit(tip-root)*size
        down = unit(tip-root)
        face = unit(np.cross(down, side))
        if face @ out < 0:
            face = -face
        rings = []
        for t, r, notch in [(0, .18, 0), (.13, .16, 0), (.18, .17, 0), (.294, .32, .038),
                            (.366, .79, .091), (.446, 1, .112), (.54, .88, .065),
                            (.71, .58, .02), (.9, .25, 0), (1, .045, 0)]:
            c = root+(tip-root)*t+face*.007*np.sin(np.pi*t)
            w = limit((w0*(1-t*BEND)+w1*t*BEND)[None])[0]
            rings.append([shape.point(c+.0165*(size/.106)**FULL*r*(u*side+v*face)-notch*.090*abs(u)*down, w)
                          for u, v in section])
        # Ring order follows the outward side of the blade.
        flip = np.dot(np.cross(side, face), down) < 0
        if flip:
            rings = [r[::-1] for r in rings]
            rings = [r[-1:]+r[:-1] for r in rings]
        shape.sweep(rings, [GREEN, GREEN, SAGE, GREEN, GREEN, SHADE, SHADE, SHADE] if not flip else
                    [SHADE, SHADE, SHADE, GREEN, GREEN, SAGE, GREEN, GREEN], ('leaf', 1, j), stem=3)
    outline = [(0., 1.3), (-.68, .46), (-.82, 0), (-.64, -.68), (0, -1.45), (.64, -.68), (.82, 0), (.68, .46)]
    for end, k in ((0, 0), (1, -1)):
        q, w, out = upper[0][k], upper[1][k], upper[2][k]
        side = np.array([out[2], 0, -out[0]])
        up = np.array([0, 1., 0])
        rings = [[shape.point(q+h*out+s*(x*side+y*up), w) for x, y in outline]
                 for h, s in [(-.012, .003), (0, .004), (.0005, .0095), (.004, .011), (.006, .0075)]]
        shape.sweep(rings, [GREEN]*8, ('clasp', 1, end))
        rings = [[shape.point(q+h*out+s*(x*side+y*up), w) for x, y in outline]
                 for h, s in [(.0058, .0055), (.0075, .0056), (.0100, .001)]]
        shape.sweep(rings, [SAGE]*4+[PALE]*4, ('bud', 1, end))

    q, w, f, uv = (np.array(a) for a in (shape.p, shape.w, shape.f, shape.uv))
    # Turn every closed shell outward before mirroring.
    for _, a, b in shape.parts:
        t = q[f[a:b]]-q[f[a:b]].mean((0, 1))
        if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) < 0:
            f[a:b] = f[a:b, ::-1]
            uv[a:b] = uv[a:b, ::-1]
    n, m = len(q), len(f)
    q = np.vstack([q, q*[-1, 1, 1]])
    w = np.vstack([w, w[:, mirror]])
    f = np.vstack([f, f[:, ::-1]+n])
    uv = np.concatenate([uv, uv[:, ::-1]])
    parts = shape.parts+[((t[0], -1)+t[2:], a+m, b+m) for t, a, b in shape.parts]
    return clear(q, w, f, parts, p, W, pleats, train, jewels, fit), f, uv, w, parts


def swap(name):
    """The bone on the other side. Skirt panels A to D face H to E."""
    if name.startswith('Jnt_C_Skirt'):
        return name[:-2]+'HGFEDCBA'['ABCDEFGH'.index(name[-2])]+name[-1]
    if '_L_' in name:
        name = name.replace('_L_', '_R_')
        return name.replace('Sl_', 'Sr_').replace('Tl_', 'Tr_')
    if '_R_' in name:
        name = name.replace('_R_', '_L_')
        return name.replace('Sr_', 'Sl_').replace('Tr_', 'Tl_')
    return name


def clear(q, w, f, parts, p, W, pleats, train, jewels, fit):
    """Move vines and leaves outward where the cloth reaches them in motion."""
    base = np.vstack([pleats, train])
    use = np.unique(base)
    ix = np.full(len(p), -1)
    ix[use] = np.arange(len(use))
    # The hip plates count as cloth. The vines pass below or in front of them.
    solid = np.vstack([ix[base], jewels[1][:1044]+len(use)])
    cloth = np.concatenate([fit.pose(p[use], W[use]), fit.pose(jewels[0], jewels[3])], 1)
    trees = [tree(c, solid) for c in cloth]
    a = np.arctan2(q[:, 0], q[:, 2])
    out = np.c_[np.sin(a), 0*a, np.cos(a)]
    turn = np.einsum('ekij,nk->enij', fit.M[:, :, :3, :3], w)
    kind = [t for t, s, e in parts for _ in range(e-s)]
    move = np.array([t[0] in ('vine', 'leaf') for t in kind])
    group = np.zeros(len(q), int)
    for k, (_, s, e) in enumerate(parts):
        group[np.unique(f[s:e])] = k
    lift = np.zeros(len(q))
    hang = smooth((.93-q[:, 1])/.05)
    for step in range(14):
        P = fit.pose(q+out*lift[:, None], w)
        need = np.zeros(len(q))
        count = 0
        for e, t in enumerate(trees):
            hits = t.overlap(tree(P[e], f[move]))
            count += len(hits)
            if not hits:
                continue
            d = unit(np.einsum('nij,nj->ni', turn[e], out))
            for i in np.unique(f[move][[b for _, b in hits]]):
                # Crossing edges can miss every corner ray.
                need[i] = max(need[i], .0008)
                h = t.ray_cast(tuple(P[e, i]), tuple(d[i]), .03)
                if h[0] is not None:
                    need[i] = max(need[i], h[3]+.001)
        print('Garlands against cloth, pass', step, count, 'face pairs, max lift mm', round(lift.max()*1000, 1), flush=True)
        if not need.any():
            break
        # Whole leaves and neighbouring stretches of vine move together.
        for side in (-1, 1):
            m = q[:, 0]*side > 0
            c = np.c_[a[m]*.24, q[m, 1]*.6]
            dist = np.linalg.norm(c[:, None]-c[None], axis=2)
            n = need[m]
            field = np.max(n[None]*np.exp(-.5*(dist/.022)**2), axis=1)
            lift[m] += .7*field*hang[m]
        lift = np.minimum(lift, .030)
    return q+out*lift[:, None]


def assign(obj, W, bones, start=0):
    names = {g.name: g for g in obj.vertex_groups}
    for i, k in zip(*np.nonzero(W > 1e-5)):
        names[bones[k]].add([int(i)+start], float(W[i, k]), 'REPLACE')


def build(start, motion, output):
    import bmesh
    import bpy
    from prepare import load, verify
    assert start.resolve() != output.resolve()
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    dress, tier, vines = (coll.objects[n] for n in (DRESS, TIER, NAME))
    assert not dress.get(MARK), 'already hung from the waistband'
    fit = Motion(motion)
    p, f, uv, W = grab(dress, fit)
    train, flounce, pleats, pink = dress_parts(p, f, uv)
    keep = ~(flounce | pink)
    q, g, _, w = grab(coll.objects['Kalla • CD_419a_Body1'], fit)
    hips = q, g[(q[g][:, :, 1].max(1) < .93) & (q[g][:, :, 1].min(1) > .64)], w
    p = widen(p, W, f[train], hips, fit)
    jewels = grab(coll.objects[JEWELS], fit)
    gp, gf, guv, gw, parts = garlands(p, (f[pleats], f[train]), W, jewels, fit)

    # Edit the dress. Points used only by the removed layers go with them.
    mesh = dress.data
    mesh.vertices.foreach_set('co', np.c_[p[:, 0], -p[:, 2], p[:, 1]].astype('f').ravel())
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    gold = [bm.faces[int(i)] for i in np.flatnonzero(pleats)]
    gone = [bm.faces[int(i)] for i in np.flatnonzero(~keep)]
    stay = [bm.faces[int(i)] for i in np.flatnonzero(keep)]
    added = []
    source = bm.verts.layers.int['fw_vertex']
    skin = bm.verts.layers.deform.active
    layer = bm.loops.layers.uv.active
    bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY')
    # Line the pleats from the cut hem up, so the hem has a closed edge.
    inner = {}
    rim = [e for f_ in gold for e in f_.edges if e.is_boundary]
    for v in {v for f_ in gold for v in f_.verts}:
        n = v.co.copy()
        n.z = 0
        c = v.co-n.normalized()*.0016
        k = bm.verts.new(c)
        k[source] = v[source]
        for g, x in v[skin].items():
            k[skin][g] = x
        inner[v] = k

    def add(verts, coords):
        face = bm.faces.new(verts)
        face.smooth = True
        face.material_index = 0
        added.append(face)
        for l, c in zip(face.loops, coords):
            l[layer].uv = c
    for f_ in gold:
        loops = list(f_.loops)[::-1]
        add([inner[l.vert] for l in loops], [l[layer].uv.copy() for l in loops])
    hem = 0
    weld = {}
    for v in inner:
        weld.setdefault(tuple(np.round(v.co[:], 5)), []).append(v)
    edges = {}
    for e in rim:
        k = frozenset(tuple(np.round(v.co[:], 5)) for v in e.verts)
        edges.setdefault(k, []).append(e)
    for e, in (v for v in edges.values() if len(v) == 1):
        l, = [l for l in e.link_loops if l.face in gold]
        a, b = l.vert, l.link_loop_next.vert
        if max(a.co.z, b.co.z) > .90:
            continue
        ua, ub = l[layer].uv.copy(), l.link_loop_next[layer].uv.copy()
        add([b, a, inner[a]], [ub, ua, ua])
        add([b, inner[a], inner[b]], [ub, ua, ub])
        hem += 1
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # Blender reuses the freed slots. Keep the lining after the old faces.
    for k, face in enumerate(stay+added):
        face.index = k
    bm.faces.sort(key=lambda face: face.index)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    assert hem == HEM, hem
    print('Dress faces', len(f), 'to', len(mesh.polygons), 'hem edges', hem, flush=True)
    assert len(mesh.polygons) == keep.sum()+pleats.sum()+2*hem

    # Replace the garlands in place, on the dress rig.
    new = bpy.data.meshes.new(NAME)
    new.from_pydata(np.c_[gp[:, 0], -gp[:, 2], gp[:, 1]].tolist(), [], gf.tolist())
    new.update()
    assert not new.validate()
    bm = bmesh.new()
    bm.from_mesh(new)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.free()
    for poly in new.polygons:
        poly.use_smooth = True
    uvs = new.uv_layers.new(name='UVMap')
    for loop, (u, v) in zip(uvs.data, guv.reshape(-1, 2), strict=True):
        loop.uv = (float(u), 1-float(v))
    attr = new.attributes.new(name='fw_vertex', type='INT', domain='POINT')
    for tag, s, e in parts:
        for v in np.unique(gf[s:e]):
            attr.data[int(v)].value = 9045 if tag[0] == 'leaf' else 9651
    new.materials.append(coll.objects[PERSONAL].active_material)
    old = vines.data
    vines.data = new
    if not old.users:
        bpy.data.meshes.remove(old)
    used = {fit.bones[k] for k in np.flatnonzero(gw.max(0) > 0)}
    for n in sorted(used-set(vines.vertex_groups.keys())):
        vines.vertex_groups.new(name=n)
    assign(vines, gw, fit.bones)
    vines['fitted_to'] = DRESS
    vines['leaf_count'] = sum(t[0] == 'leaf' for t, _, _ in parts)
    cloth = tier.data
    bpy.data.objects.remove(tier, do_unlink=True)
    if not cloth.users:
        bpy.data.meshes.remove(cloth)
    dress[MARK] = 1
    print('Totals', sum(len(o.data.vertices) for o in coll.objects if o.type == 'MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type == 'MESH'), flush=True)
    print('Garland faces', len(gf), 'leaves', vines['leaf_count'], flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


if __name__ == '__main__':
    build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
