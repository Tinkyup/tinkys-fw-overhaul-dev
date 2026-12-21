"""Hang a second, lower string of leaves under each of Kalla's garlands.

Later pass over kalla_design.py. Each hip keeps its garland and gains two
more vines and eleven leaves, let down from the same clasps so the leaves
cover the step between the gold pleats and the train. The string is built
like the first one in kalla_waist.py: mirrored, seated on the cloth and
moved outward until it clears the pleats, train and hip plates in motion.
The first string and every other mesh are unchanged.

  blender ... -P kalla_tier.py -- in.blend kmotion2.npz out.blend [drop in mm, default 95]
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MARK = 'fw_second_string'
# Stiffer than the first string, since the train below the hem swings further.
BEND = .25


def build(start, motion, output, drop=95.):
    import bmesh
    import bpy
    import kalla_waist as K
    from kalla_design import LENGTH
    from kalla_silhouette import shells
    from prepare import load, verify
    assert start.resolve() != output.resolve()
    drop = float(drop)/1000
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    dress, vines = coll.objects[K.DRESS], coll.objects[K.NAME]
    assert dress.get('fw_design_pass') and not vines.get(MARK)
    fit = K.Motion(motion)
    p, f, _, W = K.grab(dress, fit)
    body = f[:len(f)-323-2*K.HEM]
    ids = shells(p, body)[body[:, 0]]
    layer = {int((ids == g).sum()): body[ids == g] for g in np.unique(ids)}
    jewels = K.grab(coll.objects[K.JEWELS], fit)

    # Same clasps, lower in between. Finer knots carry the added fall.
    first = K.PATH
    angle = np.linspace(first[0, 0], first[-1, 0], 49)
    m = np.gradient(first[:, 1], first[:, 0])
    j = np.clip(np.searchsorted(first[:, 0], angle)-1, 0, len(first)-2)
    d = np.diff(first[:, 0])[j]
    t = (angle-first[j, 0])/d
    y = ((1+2*t)*(1-t)**2*first[j, 1]+t*(1-t)**2*d*m[j]
         + t*t*(3-2*t)*first[j+1, 1]+t*t*(t-1)*d*m[j+1])
    along = np.clip((angle-angle[0])/np.ptp(angle), 0, 1)
    K.PATH = np.c_[angle, y-drop*np.sin(np.pi*along).clip(0)**.75]
    K.LENGTH, K.FULL, K.BEND = LENGTH, .8, BEND
    q, g, uv, w, parts = K.garlands(p, (layer[323], layer[3307]), W, jewels, fit, low=True)

    # The clasps of the first string hold both.
    take = np.concatenate([np.arange(s, e) for tag, s, e in parts if tag[0] in ('vine', 'leaf')])
    assert len(take) == 2*(2*486+11*156)
    kind = np.zeros(len(q), int)
    for tag, s, e in parts:
        kind[np.unique(g[s:e])] = {'leaf': 9045}.get(tag[0], 9651)
    used = np.unique(g[take])
    print('Second string heights', q[used, 1].min().round(3), 'to', q[used, 1].max().round(3), flush=True)

    for k in np.flatnonzero(w[used].max(0) > 0):
        if fit.bones[k] not in vines.vertex_groups:
            vines.vertex_groups.new(name=fit.bones[k])
    slot = {k: vines.vertex_groups[b].index for k, b in enumerate(fit.bones) if b in vines.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(vines.data)
    before = len(bm.faces)
    source = bm.verts.layers.int['fw_vertex']
    deform = bm.verts.layers.deform.active
    layer = bm.loops.layers.uv.active
    made = {}
    for i in used:
        v = made[i] = bm.verts.new((q[i, 0], -q[i, 2], q[i, 1]))
        v[source] = int(kind[i])
        for k in np.flatnonzero(w[i] > 1e-5):
            v[deform][slot[k]] = float(w[i, k])
    for n in take:
        face = bm.faces.new([made[i] for i in g[n]])
        face.smooth, face.material_index = True, 0
        for loop, (a, b) in zip(face.loops, uv[n]):
            loop[layer].uv = (float(a), 1-float(b))
    assert before == 5856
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
    build(*(Path(s) if i < 3 else s for i, s in enumerate(sys.argv[sys.argv.index('--')+1:])))
