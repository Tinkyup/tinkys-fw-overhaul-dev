"""Give the gold heart on Kalla's back collar the look of the heart on her waist clasp.

apply  before.blend after.blend     (Blender)
check  before.blend after.blend     (Blender)

Both are the same CD_007 piece and shared one 40 texel patch of the personal sheet. kalla_train.py moved
the waist clasp to a larger patch, which now holds its pink and white inlay. The back heart moves to that
patch with the same formula, so the two always match. No texel changes.
"""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))

DRESS = 'Kalla • Original • CD_007_Dress'
MARK = 'fw_back_heart'
HEART = range(6065, 6103)       # the same 38 vertices as 6229 to 6266 on the waist


def moved(uv):
    """kalla_train.py's move, for UVs with V pointing down."""
    return np.stack([256+(uv[..., 0]*2048-1026.25)*6, 1328+(uv[..., 1]*2048-1388)*6], -1)/2048


def apply(start, output):
    import bpy
    from prepare import load
    assert start.resolve() != output.resolve()
    load(start.resolve())
    obj = bpy.data.collections['Battle'].objects[DRESS]
    assert obj.get('fw_original_fans') and not obj.get(MARK)
    mesh = obj.data; ids = mesh.attributes['fw_vertex'].data; uv = mesh.uv_layers.active.data
    spots = {}; mine = []
    for loop in mesh.loops:
        src = ids[loop.vertex_index].value
        if 6229 <= src <= 6266: spots[src-164] = tuple(uv[loop.index].uv)
        if src in HEART: mine.append((src, loop.index))
    assert {s for s, _ in mine} == set(HEART) == set(spots)
    for src, i in mine:
        u, v = uv[i].uv
        assert 1006 < u*2048 < 1047 and 1370 < (1-v)*2048 < 1407
        u, v = moved(np.array([u, 1-v]))
        assert np.allclose((u, 1-v), spots[src], atol=2e-4), (src, u, 1-v, spots[src])
        uv[i].uv = u, 1-v
    obj[MARK] = 1
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)


def check(before, after):
    """Only the UVs of the back heart changed. Every position, face, weight and texel is the same."""
    import bpy
    from prepare import load, verify
    def grab(path):
        load(path.resolve()); out = {}
        for o in bpy.data.collections['Battle'].objects:
            if o.type != 'MESH': continue
            me = o.data; tag = [a.value for a in me.attributes['fw_vertex'].data]; uv = me.uv_layers.active.data; names = [g.name for g in o.vertex_groups]
            out[o.name] = ([(t, tuple(v.co), tuple(sorted((names[g.group], g.weight) for g in v.groups))) for t, v in zip(tag, me.vertices)],
                           [tuple(tag[i] for i in f.vertices) for f in me.polygons],
                           [(tag[l.vertex_index], tuple(uv[l.index].uv)) for l in me.loops])
        return out, {i.name: np.array(i.pixels[:]) for i in bpy.data.images if i.packed_file}
    (m0, i0), (m1, i1) = grab(before), grab(after)
    assert m0.keys() == m1.keys() and i0.keys() == i1.keys() and all(np.array_equal(i0[k], i1[k]) for k in i0)
    changed = set()
    for name in m0:
        assert m0[name][:2] == m1[name][:2], name
        hit = {a[0] for a, b in zip(m0[name][2], m1[name][2]) if a != b}
        assert not hit or name == DRESS, name
        changed |= hit
    assert changed == set(HEART)
    print('Moved the UVs of', len(changed), 'back heart vertices, all else unchanged', flush=True)
    verify('Kalla', after.resolve())


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--')+1:]
    {'apply': apply, 'check': check}[argv[0]](*(Path(s) for s in argv[1:]))
