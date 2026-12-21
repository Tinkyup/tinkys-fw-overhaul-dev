"""Give Kalla's feathered train a bell shape below the pleats.

Later pass over kalla_design.py. The train left the waist as a straight
cone once the layers over it were removed. This moves it outward from the
body's axis by a smooth amount that depends on height only: nothing at
the waist seam, most at hip-to-thigh height, nothing at the petal tips.
Pieces lying on or outside the train ride out with it. Points, faces,
UVs, weights and fw_vertex are unchanged, so only positions differ.

  blender ... -P kalla_puff.py -- in.blend out.blend [peak in mm, default 45]
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DRESS = 'Kalla • CD_419a_Dress'
RIDE = ('Kalla • Rear ribbon and gold drops', 'Kalla • Apsaras hip jewels', 'Kalla • Leaf garlands')
MARK = 'fw_train_puff'
TRAIN = 3307
# Heights in metres: where the bell starts, where it is fullest, where it ends.
TOP, FULL, END = .87, .64, .19
# A piece this far inside the train stays with the body.
INSIDE = .02


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def bell(y):
    return smooth((TOP-y)/(TOP-FULL))*(1-smooth((FULL-y)/(FULL-END)))


def points(obj):
    co = np.empty(len(obj.data.vertices)*3, 'f')
    obj.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    return np.c_[co[:, 0], co[:, 2], -co[:, 1]].astype(float)


def store(obj, p):
    obj.data.vertices.foreach_set('co', np.c_[p[:, 0], -p[:, 2], p[:, 1]].astype('f').ravel())
    obj.data.update()


def faces(obj):
    f = np.empty(len(obj.data.polygons)*3, 'i')
    obj.data.polygons.foreach_get('vertices', f)
    return f.reshape(-1, 3)


def push(p, axis, peak, share=1):
    out = p[:, [0, 2]]-axis
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    q = p.copy()
    q[:, [0, 2]] += out*(peak*bell(p[:, 1])*share)[:, None]
    return q


def depth(p, tree, axis):
    """Distance outside the train surface. Negative is toward the body."""
    from mathutils import Vector
    d = np.zeros(len(p))
    for i, v in enumerate(p):
        at, _, _, _ = tree.find_nearest(Vector(v))
        step = v-np.array(at)
        out = np.array(at)[[0, 2]]-axis
        d[i] = np.linalg.norm(step)*(1 if step[[0, 2]] @ out >= 0 else -1)
    return d


def build(start, output, peak=45.):
    import bpy
    from mathutils.bvhtree import BVHTree
    from kalla_silhouette import shells
    from prepare import load, verify
    assert start.resolve() != output.resolve()
    peak = float(peak)/1000
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    dress = coll.objects[DRESS]
    assert not dress.get(MARK), 'the train already has its bell'
    assert not dress.data.has_custom_normals
    p, f = points(dress), faces(dress)
    ids = shells(p, f)
    train = np.zeros(len(p), bool)
    part, = [g for g in np.unique(ids[f[:, 0]]) if (ids[f[:, 0]] == g).sum() == TRAIN]
    train[ids == part] = True
    top = p[train & (p[:, 1] > .9)]
    axis = (top[:, [0, 2]].max(0)+top[:, [0, 2]].min(0))/2
    tree = BVHTree.FromPolygons(p.tolist(), f[train[f[:, 0]]].tolist())

    def carry(q):
        # Full travel on or outside the train, none well inside it.
        return smooth((depth(q, tree, axis)+INSIDE)/INSIDE)

    moved = {}
    share = np.where(train, 1., 0.)
    rest = ~train & (p[:, 1] < TOP)
    share[rest] = carry(p[rest])
    moved[dress] = push(p, axis, peak, share)
    for name in RIDE:
        obj = coll.objects[name]
        assert not obj.data.has_custom_normals
        q = points(obj)
        w = np.zeros(len(q))
        low = q[:, 1] < TOP
        w[low] = carry(q[low])
        moved[obj] = push(q, axis, peak, w)
        print(name, 'moved', int((np.linalg.norm(moved[obj]-q, axis=1) > 1e-4).sum()), 'of', len(q),
              'most mm', round(float(np.linalg.norm(moved[obj]-q, axis=1).max()*1000), 1), flush=True)
    q = moved[dress]
    step = np.linalg.norm(q-p, axis=1)
    print('Axis', axis.round(4), 'train points', int(train.sum()), 'most mm', round(float(step[train].max()*1000), 1),
          'other dress points moved', int((step[~train] > 1e-4).sum()), flush=True)
    for y in (.85, .75, .65, .55, .45, .35, .25):
        k = train & (abs(p[:, 1]-y) < .025)
        r0, r1 = (np.linalg.norm(a[k][:, [0, 2]]-axis, axis=1).mean() for a in (p, q))
        print(f'height {y:.2f} mean radius mm {r0*1000:.0f} -> {r1*1000:.0f}', flush=True)
    for obj, q in moved.items():
        store(obj, q)
    dress[MARK] = round(peak*1000, 1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


if __name__ == '__main__':
    build(*(Path(s) if i < 2 else s for i, s in enumerate(sys.argv[sys.argv.index('--')+1:])))
