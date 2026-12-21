"""Hang a second, lower string of leaves under each of Kalla's garlands.

Later pass over kalla_design.py. Each hip keeps its garland and gains a
copy of its two vines and eleven leaves, let down from the same clasps so
the leaves cover the step between the gold pleats and the train. Vines
follow the cloth under them point by point. Each leaf keeps its size and
moves as one piece. The first string and every other mesh are unchanged.

  blender ... -P kalla_tier.py -- in.blend out.blend [drop in mm, default 95]
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DRESS = 'Kalla • CD_419a_Dress'
NAME = 'Kalla • Leaf garlands'
MARK = 'fw_second_string'
VINE, LEAF = 486, 156
# The cloth is sampled on this grid of degrees and metres, then smoothed.
STEP = 1., .004
LOW, HIGH = .40, .96


def points(obj):
    co = np.empty(len(obj.data.vertices)*3, 'f')
    obj.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    return np.c_[co[:, 0], co[:, 2], -co[:, 1]].astype(float)


def faces(obj):
    f = np.empty(len(obj.data.polygons)*3, 'i')
    obj.data.polygons.foreach_get('vertices', f)
    return f.reshape(-1, 3)


def polar(p, axis):
    d = p[:, [0, 2]]-axis
    return np.degrees(np.arctan2(d[:, 0], d[:, 1])), np.hypot(d[:, 0], d[:, 1])


class Cloth:
    """Outermost radius of the dress by angle and height."""

    def __init__(self, p, f, axis):
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        from scipy.ndimage import gaussian_filter, distance_transform_edt
        self.axis, self.p, self.f = axis, p, f
        self.tree = BVHTree.FromPolygons(p.tolist(), f.tolist())
        self.a = np.arange(-180, 180, STEP[0])
        self.y = np.arange(LOW, HIGH, STEP[1])
        r = np.full((len(self.a), len(self.y)), np.nan)
        for i, a in enumerate(np.radians(self.a)):
            out = np.array([np.sin(a), 0, np.cos(a)])
            for j, y in enumerate(self.y):
                start = np.array([axis[0], y, axis[1]])+out*2
                at, _, _, _ = self.tree.ray_cast(Vector(start), Vector(-out))
                if at is not None:
                    r[i, j] = 2-np.linalg.norm(np.array(at)-start)
        # Fill the slit and anything above the waist from the nearest cloth.
        _, (ii, jj) = distance_transform_edt(np.isnan(r), return_indices=True)
        self.r = gaussian_filter(r[ii, jj], (2.5, 2.5), mode=('wrap', 'nearest'))

    def radius(self, a, y):
        from scipy.ndimage import map_coordinates
        a, y = np.broadcast_arrays(np.atleast_1d(a), np.atleast_1d(y))
        at = [(a+180)/STEP[0], (y-LOW)/STEP[1]]
        r = map_coordinates(self.r, at, order=1, mode='nearest')
        return r if len(r) > 1 else float(r[0])

    def weights(self, a, y, W):
        """Skin of the cloth face behind each point."""
        from mathutils import Vector
        from mathutils.geometry import barycentric_transform
        out = np.zeros((len(a), W.shape[1]))
        for k, (ang, h) in enumerate(zip(np.radians(a), y)):
            d = np.array([np.sin(ang), 0, np.cos(ang)])
            start = np.array([self.axis[0], h, self.axis[1]])+d*2
            at, _, i, _ = self.tree.ray_cast(Vector(start), Vector(-d))
            if at is None:
                at, _, i, _ = self.tree.find_nearest(Vector(start-d*(2-self.radius(np.degrees(ang), h))))
            tri = self.f[i]
            a_, b_, c_ = (Vector(self.p[t]) for t in tri)
            u = barycentric_transform(at, a_, b_, c_, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
            out[k] = np.clip(u, 0, 1) @ W[tri]
        np.put_along_axis(out, np.argsort(-out, axis=1)[:, 4:], 0, 1)
        return out/out.sum(1)[:, None]


def dense(obj):
    W = np.zeros((len(obj.data.vertices), len(obj.vertex_groups)))
    for v in obj.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return W


def build(start, output, drop=95.):
    import bmesh
    import bpy
    from kalla_silhouette import shells
    from prepare import load, verify
    assert start.resolve() != output.resolve()
    drop = float(drop)/1000
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    dress, vines = coll.objects[DRESS], coll.objects[NAME]
    assert dress.get('fw_design_pass') and not vines.get(MARK)
    p, f = points(dress), faces(dress)
    top = p[(p[:, 1] > .9) & (p[:, 1] < .94)]
    axis = (top[:, [0, 2]].max(0)+top[:, [0, 2]].min(0))/2
    cloth = Cloth(p, f, axis)
    names = [g.name for g in dress.vertex_groups]
    W = dense(dress)

    q, g = points(vines), faces(vines)
    ids = shells(q, g)
    size = np.bincount(ids[g[:, 0]], minlength=ids.max()+1)
    a, r = polar(q, axis)
    new = q.copy()
    skin_at = np.c_[a, q[:, 1]]
    chosen = np.zeros(len(q), bool)
    for side in (-1, 1):
        mine = [k for k in np.flatnonzero(np.isin(size, (VINE, LEAF))) if np.sign(a[ids == k].mean()) == side]
        assert sorted(size[mine]) == [LEAF]*11+[VINE]*2
        ends = np.abs(np.concatenate([a[ids == k] for k in mine if size[k] == VINE]))
        lo, hi = ends.min(), ends.max()

        def fall(angle):
            t = np.clip((np.abs(angle)-lo)/(hi-lo), 0, 1)
            return drop*np.sin(np.pi*t)**.75

        for k in mine:
            v = ids == k
            chosen |= v
            if size[k] == VINE:
                y = q[v, 1]-fall(a[v])
                ang = a[v]
            else:
                root = v & (q[:, 1] > q[v, 1].max()-.004)
                a0, r0, y0 = a[root].mean(), r[root].mean(), q[root, 1].mean()
                y = q[v, 1]-fall(a0)
                r1 = cloth.radius(a0, y0-fall(a0))+r0-cloth.radius(a0, y0)
                ang = a0+(a[v]-a0)*r0/r1
                skin_at[v, 0] = a0
            rad = cloth.radius(ang, y)+r[v]-cloth.radius(a[v], q[v, 1])
            t = np.radians(ang)
            new[v] = np.c_[axis[0]+rad*np.sin(t), y, axis[1]+rad*np.cos(t)]
            skin_at[v, 1] = y
            if size[k] == VINE:
                skin_at[v, 0] = ang
    pick = np.flatnonzero(chosen)
    skin = cloth.weights(skin_at[pick, 0], skin_at[pick, 1], W)
    moved = np.linalg.norm(new[pick]-q[pick], axis=1)
    print('Axis', axis.round(4), 'copied points', len(pick), 'lowered mm', (moved.min()*1000).round(1), 'to',
          (moved.max()*1000).round(1), flush=True)
    print('Second string heights', new[pick, 1].min().round(3), 'to', new[pick, 1].max().round(3),
          'first string', q[:, 1].min().round(3), 'to', q[:, 1].max().round(3), flush=True)

    for n in names:
        if n not in vines.vertex_groups:
            vines.vertex_groups.new(name=n)
    slot = [vines.vertex_groups[n].index for n in names]
    bm = bmesh.new()
    bm.from_mesh(vines.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    source = bm.verts.layers.int['fw_vertex']
    deform = bm.verts.layers.deform.active
    layer = bm.loops.layers.uv.active
    twin = {}
    for old, i, w in zip([bm.verts[int(i)] for i in pick], pick, skin):
        v = bm.verts.new((new[i, 0], -new[i, 2], new[i, 1]))
        v[source] = old[source]
        for k in np.flatnonzero(w > 1e-5):
            v[deform][slot[k]] = float(w[k])
        twin[old] = v
    for face in [x for x in bm.faces if x.verts[0] in twin]:
        made = bm.faces.new([twin[v] for v in face.verts])
        made.smooth, made.material_index = face.smooth, face.material_index
        for l0, l1 in zip(face.loops, made.loops):
            l1[layer].uv = l0[layer].uv
    bm.to_mesh(vines.data)
    bm.free()
    vines.data.update()
    vines['leaf_count'] = 44
    vines[MARK] = round(drop*1000, 1)
    print('Garland points', len(vines.data.vertices), 'faces', len(vines.data.polygons), flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


if __name__ == '__main__':
    build(*(Path(s) if i < 2 else s for i, s in enumerate(sys.argv[sys.argv.index('--')+1:])))
