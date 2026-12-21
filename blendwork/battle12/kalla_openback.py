"""Open Kalla's back: remove the jade plate and the four back laces of her original dress.

Later pass over kalla_hemtrim.py. The owner chose "a: nothing" of the back options
previewed in kalla_backopt_preview.py: the collar keeps its centre piece and gold
heart, and nothing joins it to the bodice. The plate (283 faces) and the laces
(2 x 72 and 2 x 44 faces, all in the lace purple) are separate pieces of the
'Kalla • Original • CD_007_Dress' mesh; nothing else is moved.

  python3 kalla_openback.py data <export CD_x07> kalla_openback.json
  blender ... -P kalla_openback.py -- apply in.blend kalla_openback.json out.blend
  blender ... -P kalla_openback.py -- check before.blend after.blend kalla_openback.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MARK = 'fw_open_back'
DRESS = 'Kalla • Original • CD_007_Dress'
FACES = 283+2*72+2*44


def data(src, out):
    from PIL import Image
    from kalla_silhouette import shells
    z = np.load(src/'4.0.npz'); p, f, uv, sv = z['p'], z['f'], z['uv'], z['src']
    g = shells(p, f)[f[:, 0]]
    tex = np.asarray(Image.open(src/'Kalla_Base.png').convert('RGB')).astype(int)
    u = (uv[f].mean(1) % 1*tex.shape[0]).astype(int)
    lace = (abs(tex[u[:, 1], u[:, 0]]-[48, 40, 64]).sum(1) < 40) & (p[f].mean(1)[:, 2] < -.03)
    take, sizes = [], []
    for s in np.unique(g):
        m = g == s; c = p[f[m]].reshape(-1, 3).mean(0)
        if lace[m].mean() > .9 or (m.sum() == 283 and abs(c[0]) < .01 and 1.2 < c[1] < 1.27 and c[2] < -.08):
            take.append(np.flatnonzero(m)); sizes.append(int(m.sum()))
    assert sorted(sizes) == [44, 44, 72, 72, 283], sizes
    faces = np.concatenate(take)
    ids = np.unique(sv[f[faces]])
    rest = np.setdiff1d(np.arange(len(f)), faces)
    # The pieces share no vertex with what stays.
    assert not np.isin(sv[f[rest]], ids).any()
    Path(out).write_text(json.dumps({'faces': int(len(faces)), 'src': ids.tolist()}))
    print('Open back: faces', len(faces), 'source vertices', len(ids), flush=True)


def apply(start, plan, output):
    import bmesh
    import bpy
    from prepare import load
    assert start.resolve() != output.resolve()
    load(start.resolve())
    obj = bpy.data.collections['Battle'].objects[DRESS]
    assert not obj.get(MARK)
    ids = set(json.loads(Path(plan).read_text())['src'])
    bm = bmesh.new(); bm.from_mesh(obj.data)
    tag = bm.verts.layers.int['fw_vertex']
    gone = [v for v in bm.verts if v[tag] in ids]
    faces = {fc for v in gone for fc in v.link_faces}
    assert all(all(v[tag] in ids for v in fc.verts) for fc in faces)
    assert len(faces) == FACES, len(faces)
    nv, nf = len(bm.verts), len(bm.faces)
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    print('Dress vertices', nv, 'to', len(bm.verts), 'faces', nf, 'to', len(bm.faces), flush=True)
    bm.to_mesh(obj.data); bm.free(); obj.data.update()
    obj[MARK] = FACES
    meshes = [o for o in bpy.data.collections['Battle'].objects if o.type == 'MESH']
    print('Scene vertices', sum(len(o.data.vertices) for o in meshes), 'triangles', sum(len(o.data.polygons) for o in meshes), flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)


def check(before, after, plan):
    """Only the plate and laces left; every other face, vertex and texel is unchanged."""
    import bpy
    from prepare import load, verify
    ids = set(json.loads(Path(plan).read_text())['src'])
    def grab(path):
        load(path.resolve()); out = {}
        for o in bpy.data.collections['Battle'].objects:
            if o.type != 'MESH': continue
            me = o.data; tag = [a.value for a in me.attributes['fw_vertex'].data]
            co = [tuple(round(c, 6) for c in v.co) for v in me.vertices]
            uvl = me.uv_layers.active.data
            out[o.name] = sorted((tuple(sorted(co[i] for i in fc.vertices)), tuple(sorted(tuple(round(x, 6) for x in uvl[l].uv) for l in fc.loop_indices)),
                                  all(tag[i] in ids for i in fc.vertices)) for fc in me.polygons)
        im = {i.name: np.array(i.pixels[:]) for i in bpy.data.images if i.source == 'FILE'}
        return out, im
    m0, i0 = grab(before); m1, i1 = grab(after)
    assert m0.keys() == m1.keys()
    for n in m0:
        if n == DRESS:
            keep = [x for x in m0[n] if not x[2]]
            assert len(m0[n])-len(keep) == FACES and keep == m1[n], n
        else:
            assert m0[n] == m1[n], n
    assert i0.keys() == i1.keys() and all(np.array_equal(i0[k], i1[k]) for k in i0)
    print('Only the plate and the four back laces were removed', flush=True)
    verify('Kalla', after.resolve())


if __name__ == '__main__':
    mode, *a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    {'data': data, 'apply': apply, 'check': check}[mode](*(Path(s) for s in a))
