"""Install the gold hem trim (B) and the stronger skirt fade (C) on Kalla's battle outfit.

Later pass over kalla_tier.py. The owner chose these two of the A B C E previews
("Fade and gold trim"); the laces (A) and the bodice veins (E) are not installed.

B  a thin round gold cord along the visible hem of the back ruffle, as previewed in
   kalla_abce2.py. It is appended to the leaf garland mesh, after both strings, and
   takes the gold of her belt fittings from that mesh's texture. Each ring of the
   cord is pinned to the closest point of the ruffle, so it follows the cloth.
C  the skirt fade of kalla_abce.py, deeper and stronger (FADE .24 m, .9), baked into
   Kalla_BC. No other texel changes.

  python3 kalla_hemtrim.py data <export CD_x07> kmotion2.npz data.npz
  blender ... -P kalla_hemtrim.py -- apply in.blend kmotion2.npz data.npz out.blend
  blender ... -P kalla_hemtrim.py -- check before.blend after.blend data.npz
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MARK = 'fw_hem_trim'
GARLAND = 'Kalla • Leaf garlands'
# Faces of the garland mesh before the trim: both strings of kalla_waist.py and kalla_tier.py.
STRINGS = 5856+5376
# The garland mesh's vine tag: the cord is a cord like the vines.
VINE = 9651


def data(src, motion, out):
    from PIL import Image
    import kalla_abce as A
    import kalla_abce2 as A2
    A.SRC = src
    m, parts = A.load(src, motion)
    T, n = A2.trim(parts, m, src)
    P, W = A2.tube.rest
    assert len(P) == T['p'].shape[1] and np.isfinite(P).all()
    A.FADE[:] = [.24, .9]
    img, log = A.paint(parts, src, 'c')
    old = np.asarray(Image.open(src/'Kalla_BC.png').convert('RGB'))
    y, x = np.nonzero((img != old).any(2))
    print('Trim triangles', len(T['f']), 'vertices', len(P), 'hem points', n, 'fade texels', len(y), log, flush=True)
    np.savez_compressed(out, p=P, f=T['f'], uv=T['uv'], w=W, bones=np.array(m['bones']),
                        y=y, x=x, rgb=img[y, x], keys=T['keys'], posed=T['p'])


def apply(start, motion, data_path, output):
    import bmesh
    import bpy
    from prepare import load, verify
    from kalla_silhouette import bake
    assert start.resolve() != output.resolve()
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    vines = coll.objects[GARLAND]
    assert vines.get('fw_second_string') and not vines.get(MARK)
    assert len(vines.data.polygons) == STRINGS
    z = np.load(data_path)
    q, f, uv, w, bones = z['p'], z['f'], z['uv'], z['w'], list(z['bones'])
    # At most four bones per vertex, as the game keeps them.
    top = np.argsort(-w, 1)[:, 4:]
    np.put_along_axis(w, top, 0, 1)
    w /= w.sum(1)[:, None]
    for k in np.flatnonzero(w.max(0) > 1e-5):
        if bones[k] not in vines.vertex_groups:
            vines.vertex_groups.new(name=bones[k])
    slot = {b: vines.vertex_groups[b].index for b in bones if b in vines.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(vines.data)
    source = bm.verts.layers.int['fw_vertex']
    deform = bm.verts.layers.deform.active
    layer = bm.loops.layers.uv.active
    made = []
    for i in range(len(q)):
        v = bm.verts.new((q[i, 0], -q[i, 2], q[i, 1]))
        v[source] = VINE
        for k in np.flatnonzero(w[i] > 1e-5):
            v[deform][slot[bones[k]]] = float(w[i, k])
        made.append(v)
    for tri in f:
        face = bm.faces.new([made[i] for i in tri])
        face.smooth, face.material_index = True, 0
        for loop, i in zip(face.loops, tri):
            loop[layer].uv = (float(uv[i, 0]), 1-float(uv[i, 1]))
    bm.to_mesh(vines.data)
    bm.free()
    vines.data.update()
    vines[MARK] = len(f)
    bake(bpy.data.images['Kalla_BC.png'], z['y'], z['x'], z['rgb'])
    print('Garland faces', len(vines.data.polygons), 'trim', len(f), 'fade texels', len(z['y']), flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


def check(before, after, data_path):
    """Only the planned texels and the trim faces changed."""
    import bpy
    from prepare import load
    z = np.load(data_path)
    def grab(path):
        load(path.resolve())
        meshes = {}
        for o in bpy.data.collections['Battle'].objects:
            if o.type == 'MESH':
                co = np.empty(len(o.data.vertices)*3, 'f4'); o.data.vertices.foreach_get('co', co)
                fv = np.empty(len(o.data.polygons)*3, 'i4'); o.data.polygons.foreach_get('vertices', fv)
                meshes[o.name] = (co.reshape(-1, 3), fv.reshape(-1, 3))
        im = {}
        for i in bpy.data.images:
            if i.source == 'FILE':
                px = np.empty(i.size[0]*i.size[1]*4, 'f4'); i.pixels.foreach_get(px)
                im[i.name] = (px.reshape(i.size[1], i.size[0], 4)[::-1]*255).round().astype(int)
        return meshes, im
    m0, i0 = grab(before)
    m1, i1 = grab(after)
    assert m0.keys() == m1.keys() and i0.keys() == i1.keys()
    for n in m0:
        (p0, f0), (p1, f1) = m0[n], m1[n]
        if n == GARLAND:
            assert np.array_equal(p0, p1[:len(p0)]) and np.array_equal(f0, f1[:len(f0)])
            assert len(f1)-len(f0) == len(z['f']) and len(p1)-len(p0) == len(z['p'])
        else:
            assert np.array_equal(p0, p1) and np.array_equal(f0, f1), n
    for n in i0:
        d = np.nonzero((i0[n] != i1[n]).any(2))
        if n == 'Kalla_BC.png':
            got = set(zip(*d)); want = set(zip(z['y'].tolist(), z['x'].tolist()))
            assert got <= want, len(got-want)
            assert np.abs(i1[n][z['y'], z['x'], :3]-z['rgb']).max() <= 1
            print('Kalla_BC texels changed', len(got), 'of', len(want), 'planned', flush=True)
        else:
            assert not len(d[0]), (n, len(d[0]))
    print('Only the trim faces and the fade texels changed', flush=True)


if __name__ == '__main__':
    if '--' in sys.argv:
        mode, *a = sys.argv[sys.argv.index('--')+1:]
    else:
        mode, *a = sys.argv[1:]
    {'data': data, 'apply': apply, 'check': check}[mode](*(Path(s) for s in a))
