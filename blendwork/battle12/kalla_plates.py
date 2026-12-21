"""Seat Kalla's hip plates at the class outfit's front position.

Later pass over kalla_hips.py. Moves the existing 853-vertex mesh, its skin
weights and the plates' glow mask. Nothing else in the scene changes.

  PYTHONPATH=native12 python3 -B kalla_hips.py --source hips.npz
  PYTHONPATH=native12 python3 -B kalla_plates.py --source hips.npz glow.npz
  blender ... -P kalla_plates.py -- in.blend hips.npz glow.npz CD_x07 kmotion2.npz out.blend
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
NAME = 'Kalla • Apsaras hip jewels'
DRESS = 'Kalla • CD_419a_Dress'
MARK = 'fw_class_front'
# Hip angles (degrees from the front) of the four hidden fasteners.
SEATS = [-89, -114, 92, 114]


def source(hips, output):
    """Class glow under the plate islands, in texture rows and columns."""
    from battle_fit12 import B, archive, bntx
    from PIL import Image, ImageDraw
    z = np.load(hips)
    tex, = [t for t in bntx(archive('419a'))['texs'] if t.name.endswith(b'_EM')]
    glow = B.astc_decode(B.level_blocks(tex, 0), tex.fmt == 0x3406)[:, :, :3]
    area = Image.new('L', (2048, 2048))
    draw = ImageDraw.Draw(area)
    for tri in z['uv'][z['f']]*2048:
        draw.polygon(tri.ravel().tolist(), 1, 1)
    row, col = np.nonzero(np.asarray(area))
    # Keep the full class strength, as bright on average as the chest flower.
    # Hold the brightest veins inside the compressed peak limit of the outfit.
    np.savez(output, row=row, col=col, value=glow[row, col].clip(max=190))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


class Outfit:
    """Exported pieces posed over every captured motion sample."""

    def __init__(self, root, motion):
        from mathutils.bvhtree import BVHTree
        from kalla_silhouette import shells
        self.tree = lambda p, f: BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)
        with np.load(motion) as m:
            self.bones = [str(b) for b in m['bones']]
            self.keys = [str(k) for k in m['keys']]
            self.M = m['M']
        self.groups = json.loads((root/'parts.json').read_text())[1]['groups']
        with np.load(root/'1.0.npz') as d:
            self.p, self.f, uv, i, w = (d[k] for k in ('p', 'f', 'uv', 'i', 'w'))
        self.W = np.zeros((len(self.p), len(self.bones)))
        ix = np.array([self.bones.index(n) if n in self.bones else -1 for n in self.groups])
        np.add.at(self.W, (np.arange(len(self.p))[:, None], ix[i]), w)
        self.W /= self.W.sum(1)[:, None]
        # The gathered ruffle hangs over the plates' top edge. It is a cover,
        # never a surface to climb over.
        ids = shells(self.p, self.f)[self.f[:, 0]]
        mid = self.p[self.f].mean(1)
        r = np.hypot(mid[:, 0], mid[:, 2])
        top = ids[(mid[:, 1] > .955) & (mid[:, 1] < 1.03) & (r > .17) & (abs(mid[:, 0]) < .25)]
        self.under = self.f[ids != np.bincount(top).argmax()]
        c = uv[self.f].mean(1)*2048
        self.belt = self.f[(c[:, 0] > 1000) & (c[:, 0] < 1195) & (c[:, 1] > 1210) & (c[:, 1] < 1360)]
        self.posed = self.pose(self.p, self.W)
        self.skirt = [self.tree(q, self.under) for q in self.posed]

    def pose(self, p, W):
        u = W.max(0) > 0
        return np.einsum('ekij,nk,nj->eni', self.M[:, u], W[:, u],
                         np.c_[p, np.ones(len(p))], optimize=True)[:, :, :3].astype('f')

    def weights(self, tri, point):
        a = np.vstack([self.p[tri].astype(float).T, np.ones(3)])
        b = np.linalg.lstsq(a, np.r_[np.array(point), 1], rcond=None)[0].clip(0)
        return b/b.sum() @ self.W[tri]


def layout(p):
    """Class position in angle, radius and height, eased at the borders only."""
    theta = np.arctan2(p[:, 0], p[:, 2])
    a, r, y = abs(theta), np.hypot(p[:, 0], p[:, 2]), p[:, 1].copy()
    deg = np.radians
    front = smooth((deg(75)-a)/deg(35))
    rear = smooth((a-deg(112))/deg(18))
    angle = np.pi/2 + deg(4.5) + .94*(a-np.pi/2) + deg(3)*np.clip((deg(46)-a)/deg(6.7), 0, 1)
    # Fold the plain leather above the gems below the ruffle.
    y = np.where(y > .95, .95+(y-.95)*.3, y)
    y = np.maximum(y, .838) - .012*front - .015*rear
    y = np.where(y > .94, .94+(y-.94)*(1-.3*front)*(1-.7*rear), y)
    r = r + .012 + .005*np.clip((a-deg(88))/deg(18), 0, 1)*np.clip((deg(150)-a)/deg(25), 0, 1)
    return np.c_[np.sign(theta)*angle, r, y]


def points(c):
    return np.c_[np.sin(c[:, 0])*c[:, 1], c[:, 2], np.cos(c[:, 0])*c[:, 1]]


def solve(z, fit):
    uniq, inv = np.unique(z['p'].round(5), axis=0, return_inverse=True)
    inv = inv.ravel()
    f = inv[z['f']]
    n = len(uniq)
    edges = np.unique(np.sort(f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
    edges = edges[edges[:, 0] != edges[:, 1]]
    count = np.bincount(edges.ravel(), minlength=n)[:, None].clip(1)
    c = layout(uniq)
    # Follow the skirt directly beneath each point.
    W = np.zeros((n, len(fit.bones)))
    for i, q in enumerate(points(c)):
        d = np.array([np.sin(c[i, 0]), 0, np.cos(c[i, 0])])
        h = fit.skirt[0].ray_cast(tuple(q+d*.004), tuple(-d), .05)
        if h[0] is None:
            h = fit.skirt[0].find_nearest(tuple(q))
        W[i] = fit.weights(fit.under[h[2]], h[0])
    for _ in range(6):
        s = np.zeros_like(W)
        np.add.at(s, edges[:, 0], W[edges[:, 1]])
        np.add.at(s, edges[:, 1], W[edges[:, 0]])
        W = .5*W + .5*s/count
    np.put_along_axis(W, np.argsort(-W, axis=1)[:, 4:], 0, 1)
    W /= W.sum(1)[:, None]
    # Lift the plate as one solid piece wherever a pleat reaches it.
    q = np.c_[c[:, 0]*.16, c[:, 2]]
    dist = np.linalg.norm(q[:, None]-q[None], axis=2)
    near = dist < .010
    blend = np.exp(-.5*(dist/.014)**2)*(dist < .042)
    blend /= blend.sum(1)[:, None]
    limit = .004 + .010*smooth((np.radians(95)-abs(c[:, 0]))/np.radians(30))
    base, lift = c[:, 1].copy(), np.zeros(n)
    out = np.c_[np.sin(c[:, 0]), np.zeros(n), np.cos(c[:, 0])]
    turn = np.einsum('ekij,nk->enij', fit.M[:, :, :3, :3], W)
    for _ in range(14):
        P = fit.pose(points(c), W)
        need = np.zeros(n)
        for e, skirt in enumerate(fit.skirt):
            plate = fit.tree(P[e], f)
            hits = skirt.overlap(plate)
            if not hits:
                continue
            d = np.einsum('nij,nj->ni', turn[e], out)
            d /= np.linalg.norm(d, axis=1)[:, None]
            for i in np.unique(f[[b for _, b in hits]]):
                h = skirt.ray_cast(tuple(P[e, i]), tuple(d[i]), .012)
                if h[0] is not None:
                    need[i] = max(need[i], h[3]+.0012)
            for i in np.unique(fit.under[[a for a, _ in hits]]):
                v = fit.posed[e, i]
                k = np.argmin(((P[e]-v)**2).sum(1))
                h = plate.ray_cast(tuple(v), tuple(-d[k]), .012)
                if h[0] is not None:
                    need[f[h[2]]] = np.maximum(need[f[h[2]]], h[3]+.0012)
        if not need.any():
            break
        lift = np.minimum(lift + .9*(blend @ np.array([need[m].max() for m in near])), limit)
        c[:, 1] = base+lift
    return points(c)[inv], W[inv]


def fasteners(z, p, W, fit):
    """Four hidden tenons. Each end follows the surface it is seated in."""
    panel = fit.tree(p, z['f'])
    belt = fit.tree(fit.p, fit.belt)
    posed_belt = [fit.tree(q, fit.belt) for q in fit.posed]
    rest = {tuple(t) for t in fit.belt.tolist()}
    solid = np.array([t for t in fit.f.tolist() if tuple(t) not in rest])
    other = [fit.tree(q, solid) for q in fit.posed]
    posed_panel = [fit.tree(q, z['f']) for q in fit.pose(p, W)]
    box = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]+[
        t for j in range(4) for k in [(j+1) % 4] for t in [(j, k, k+4), (j, k+4, j+4)]])
    result = []
    for angle in SEATS:
        found = None
        for turn in (0, 2, -2, 4, -4, 6, -6, 8, -8, 11, -11, 14, -14):
            for level in np.arange(.905, .958, .003):
                a = np.radians(angle+turn)
                d = np.array([np.sin(a), 0, np.cos(a)])
                back = panel.ray_cast((0, level, 0), tuple(d))
                if back[0] is None:
                    continue
                seat = belt.ray_cast(back[0], tuple(-d), .035)
                if seat[0] is None or seat[3] < .002:
                    continue
                across = np.array([np.cos(a), 0, -np.sin(a)])
                ends = [np.asarray(seat[0])-.002*d, np.asarray(back[0])+.0015*d]
                q = np.vstack([[c+.006*x*across+[0, .004*y, 0]
                                for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]] for c in ends])
                w = np.repeat([fit.weights(fit.belt[seat[2]], seat[0]),
                               W[z['f'][back[2]]].mean(0)], 4, axis=0)
                np.put_along_axis(w, np.argsort(-w, axis=1)[:, 4:], 0, 1)
                w /= w.sum(1)[:, None]
                trees = [fit.tree(v, box) for v in fit.pose(q, w)]
                if (all(t.overlap(b) for t, b in zip(trees, posed_belt)) and
                        all(t.overlap(b) for t, b in zip(trees, posed_panel)) and
                        not any(t.overlap(o) for t, o in zip(trees, other))):
                    found = q, w
                    print('Fastener', angle, 'at', angle+turn, 'level', round(float(level), 3),
                          'span mm', round(seat[3]*1000, 1), flush=True)
                    break
            if found:
                break
        assert found, ('no seat for the fastener', angle)
        result.append(found)
    return np.vstack([q for q, _ in result]), np.vstack([w for _, w in result])


def build(start, hips, glow, root, motion, output):
    import bpy
    from prepare import load, verify
    from kalla_silhouette import bake
    assert start.resolve() != output.resolve()
    load(start.resolve())
    obj = bpy.data.collections['Battle'].objects[NAME]
    assert not obj.get(MARK), 'already seated at the front'
    z = dict(np.load(hips))
    old = np.array([v.value for v in obj.data.attributes['fw_vertex'].data])
    assert len(old) == 853 and np.array_equal(old[:821], z['src'])
    fit = Outfit(root, motion)
    p, W = solve(z, fit)
    q, w = fasteners(z, p, W, fit)
    p, W = np.vstack([p, q]), np.vstack([W, w])
    faces = np.array([f.vertices[:] for f in obj.data.polygons])
    assert np.array_equal(faces[:1044], z['f'])
    obj.data.vertices.foreach_set('co', np.c_[p[:, 0], -p[:, 2], p[:, 1]].astype('f').ravel())
    obj.data.update()
    everyone = list(range(len(p)))
    for g in obj.vertex_groups:
        g.remove(everyone)
    for i, k in zip(*np.nonzero(W > 1e-5)):
        obj.vertex_groups[fit.bones[k]].add([int(i)], float(W[i, k]), 'REPLACE')
    for v in obj.data.vertices:
        total = sum(g.weight for g in v.groups)
        for g in v.groups:
            g.weight /= total
    e = np.load(glow)
    image = bpy.data.images['Kalla_EM.png']
    bake(image, e['row'], e['col'], e['value'])
    obj[MARK] = 1
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


if __name__ == '__main__':
    if '--source' in sys.argv:
        source(*sys.argv[sys.argv.index('--source')+1:])
    else:
        build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
