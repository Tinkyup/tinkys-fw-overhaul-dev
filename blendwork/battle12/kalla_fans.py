"""Put Kalla's shoulder leaves and collar scrolls back to their CD_007 form and paint the heart mark on the leaves.

data   EXPORT/CD_x07 kmotion2.npz petalseat/tie.npz backfit/back.npz fans.npz   (python)
apply  before.blend fans.npz after.blend                                        (Blender)
check  before.blend after.blend fans.npz                                        (Blender)

kalla_arms.py and kalla_seat.py had pulled the leaves in towards the arms, and kalla_back.py had
flattened the scrolls. Both outfits share the same upper-body bones, so every vertex of the two pieces
goes back to its CD_007 position with its CD_007 weights. The two stems that tied the moved leaves
to the arm vines are not on CD_007 and go.
"""
from pathlib import Path
import json
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))

DRESS = 'Kalla • Original • CD_007_Dress'
MARK = 'fw_original_fans'
PLAN = Path(__file__).resolve().parent/'kalla_fans.json'    # source ids, read by check_summer.py
TAGS = (1408, 1245, 1075, 2513, 2659, 3113)     # order used by kalla_seat.py for the stems' source ids
STEM = 132
# Leaf tips on the outer side of the fan, in 2048 texels. The mark points at the tip like on the CD_007 hearts.
TIPS = [(452, 421), (245, 481), (661, 481), (13, 626), (894, 626), (67, 866), (839, 866), (186, 1013), (720, 1013), (450, 977), (454, 977)]
CENTER, WIDTH = 69, 64         # texels from tip to the middle of the mark, and width of the mark


def joint(name):
    # x07 has no Ba-Bk leaf chains or cape helpers. The twist joint already drives the same leaves.
    if '__B' in name or 'Cape' in name or 'Mant' in name:
        return 'Jnt_C_Spine2' if name[4] == 'C' else f'Jnt_{name[4]}_Arm1Twist'
    return 'Jnt_C_Spine2' if '__C' in name else name


def heart(raw):
    """The painted mark of the CD_007 heart leaf: RGB, coverage, both cropped to the mark."""
    from battle_fit12 import B, bntx
    from scipy.ndimage import gaussian_filter, label, binary_closing
    t = next(t for t in bntx(raw)['texs'] if t.name.endswith(b'_BC'))
    im = B.astc_decode(B.level_blocks(t, 0), t.fmt == 0x3406)[:, :, :3].astype('f4')
    part = im[0:210, 1050:1235]
    ink = part[:, :, 0]-part[:, :, 1] > 22
    ink = binary_closing(ink, iterations=2)
    lab, n = label(ink)
    ink = lab == np.bincount(lab.ravel())[1:].argmax()+1
    y, x = np.nonzero(ink)
    sl = np.s_[y.min()-3:y.max()+4, x.min()-3:x.max()+4]
    return part[sl], np.clip(gaussian_filter(ink.astype('f4'), .8), 0, 1)[sl]


def paint(raw, uv, faces):
    """Texels of Kalla_Base with the mark. Only texels inside the outer leaf faces are touched."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import map_coordinates
    front = uv[faces].mean(1)
    cv = Image.new('L', (2048, 2048)); d = ImageDraw.Draw(cv)
    # The outer side is the lower of the two islands. They share no vertex.
    from kalla_silhouette import shells
    g = shells(np.c_[uv, np.zeros(len(uv))], faces)[faces[:, 0]]
    outer = max(np.unique(g), key=lambda k: front[g == k, 1].mean())
    for tri in uv[faces[g == outer]]*2048: d.polygon([tuple(q) for q in tri], fill=1)
    mask = np.asarray(cv) > 0
    Y, X = np.nonzero(mask); P = np.c_[X, Y]+.5
    rim = uv[np.unique(faces[g == outer])]*2048
    rgb, cover = heart(raw); h, w = cover.shape
    out = np.zeros((2048, 2048, 3), 'f4'); alpha = np.zeros((2048, 2048), 'f4'); info = []
    for k, tip in enumerate(TIPS):
        q = rim[np.linalg.norm(rim-tip, axis=1).argmin()]
        assert np.linalg.norm(q-tip) < 14, (k, tip, q)
        own = np.ones(len(P), bool)
        if k == 9: own = P[:, 0] < 452
        if k == 10: own = P[:, 0] > 452
        r = np.linalg.norm(P-q, axis=1)
        def across(a, b):
            ring = P[own & (r > a) & (r < b)]
            u = ring[0]*0+ring.mean(0); return u
        axis = across(CENTER-30, CENTER+30)-q; axis /= np.linalg.norm(axis)
        c = q+axis*CENTER; side = np.array([axis[1], -axis[0]])
        s = (P-c)@axis; t = (P-c)@side; scale = w/WIDTH
        # The mark's point is at its bottom row, so rows run from the leaf's base to its tip.
        m = own & (abs(s) < h/scale/2+2) & (abs(t) < WIDTH/2+2)
        at = [h/2-s[m]*scale-.5, w/2+t[m]*scale-.5]
        a = map_coordinates(cover, at, order=1); col = np.stack([map_coordinates(rgb[:, :, j], at, order=1, mode='nearest') for j in range(3)], 1)
        y, x = Y[m], X[m]; alpha[y, x] = a; out[y, x] = col
        info.append((h/scale, axis.round(2).tolist()))
    y, x = np.nonzero(alpha > .004)
    return y, x, out[y, x], alpha[y, x], info


def data(root, motion, tie, back, output):
    from battle_fit12 import archive, B, armour
    raw = archive('007'); _, p, uv, f, _ = B.bfres_shapes(raw)[1]
    v = armour.vert(raw, 1); slots = np.array(armour.slots(raw))
    tie, back = np.load(tie), np.load(back)
    bones = [str(b) for b in np.load(motion)['bones']]
    a = np.load(root/'4.0.npz'); have = set(a['src'].tolist())
    fan = tie['src']; assert len(fan) == 1554 and set(fan.tolist()) <= have
    scroll = np.array([s for s in back['src'] if s in have]); assert len(scroll) == 1636, len(scroll)
    stem = np.concatenate([tie[f'ids{k}'] for k in TAGS])[:STEM]; assert set(stem.tolist()) <= have
    src = np.r_[fan, scroll]; assert len(set(src.tolist())) == len(src)
    w = v[src, :16].copy().view('<f4'); names = slots[v[src, 36:40]]
    wt = np.zeros((len(src), len(bones)))
    for n in np.unique(names[w > 0]): wt[:, bones.index(joint(str(n)))] += np.where(names == n, w, 0).sum(1)
    assert (wt > 0).sum(1).max() <= 4
    wt /= wt.sum(1)[:, None]
    y, x, rgb, alpha, info = paint(raw, uv[fan], tie['faces'])
    idx = {s: i for i, s in enumerate(a['src'])}
    d = np.linalg.norm(a['p'][[idx[s] for s in src]]-p[src], axis=1)*1000
    print('Moved back, mm: leaves mean %.1f max %.1f, scrolls mean %.1f max %.1f' % (d[:1554].mean(), d[:1554].max(), d[1554:].mean(), d[1554:].max()))
    print('Marks', len(info), 'length', round(info[0][0]), 'texels', len(y))
    PLAN.write_text(json.dumps({'faces': 256, 'src': sorted(src.tolist()), 'stem': sorted(stem.tolist())}))
    np.savez(output, src=src, fan=fan, p=p[src], w=wt, bones=bones, stem=stem, y=y, x=x, rgb=rgb, alpha=alpha)


def preview(root, plan, out):
    """Apply the plan to a copy of the level 0 export, for renders."""
    from PIL import Image
    import shutil
    out.mkdir(parents=True, exist_ok=True)
    for q in list(root.glob('*.0.npz'))+list(root.glob('*.png'))+[root/'parts.json']: shutil.copyfile(q, out/q.name)
    z = np.load(plan); a = dict(np.load(root/'4.0.npz')); at = {s: i for i, s in enumerate(z['src'])}
    for i, s in enumerate(a['src']):
        if s in at: a['p'][i] = z['p'][at[s]]
    a['f'] = a['f'][~np.isin(a['src'], z['stem'])[a['f']].any(1)]
    np.savez(out/'4.0.npz', **a)
    im = np.array(Image.open(root/'Kalla_Base.png').convert('RGB')).astype('f4'); k = z['alpha'][:, None]
    im[z['y'], z['x']] = im[z['y'], z['x']]*(1-k)+z['rgb']*k
    Image.fromarray(im.round().clip(0, 255).astype('u1')).save(out/'Kalla_Base.png')


def pixels(image):
    q = np.empty((2048, 2048, 4), 'f4'); space = image.colorspace_settings.name
    image.colorspace_settings.name = 'Non-Color'; image.pixels.foreach_get(q.ravel()); image.colorspace_settings.name = space
    return q[::-1, :, :3]*255


def apply(start, plan, output):
    import bmesh
    import bpy
    from kalla_silhouette import bake
    from prepare import load
    assert start.resolve() != output.resolve()
    load(start.resolve())
    obj = bpy.data.collections['Battle'].objects[DRESS]
    assert not obj.get(MARK)
    z = np.load(plan); bones = [str(b) for b in z['bones']]
    bm = bmesh.new(); bm.from_mesh(obj.data)
    tag = bm.verts.layers.int['fw_vertex']; deform = bm.verts.layers.deform.verify()
    vs = {v[tag]: v for v in bm.verts}; assert len(vs) == len(bm.verts)
    for s, p, w in zip(z['src'], z['p'], z['w']):
        v = vs[s]; v.co = (float(p[0]), -float(p[2]), float(p[1])); v[deform].clear()
        for k in np.flatnonzero(w):
            group = obj.vertex_groups.get(bones[k]) or obj.vertex_groups.new(name=bones[k])
            v[deform][group.index] = float(w[k])
    gone = [vs[s] for s in z['stem']]; ids = set(gone)
    faces = {f for v in gone for f in v.link_faces}
    assert len(faces) == 256 and all(v in ids for f in faces for v in f.verts)
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.normal_update(); bm.to_mesh(obj.data); bm.free(); obj.data.update()
    assert not obj.data.validate()
    image = bpy.data.images['Kalla_Base.png']; k = z['alpha'][:, None]
    bake(image, z['y'], z['x'], pixels(image)[z['y'], z['x']]*(1-k)+z['rgb']*k)
    obj[MARK] = 1
    meshes = [o for o in bpy.data.collections['Battle'].objects if o.type == 'MESH']
    print('Scene vertices', sum(len(o.data.vertices) for o in meshes), 'triangles', sum(len(o.data.polygons) for o in meshes), flush=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)


def check(before, after, plan):
    """The two pieces match CD_007, the stems left, the marks are on, and nothing else changed."""
    import bpy
    from battle_fit12 import archive, B
    from prepare import load, verify
    z = np.load(plan); own = set(z['src'].tolist()); stem = set(z['stem'].tolist())
    p0 = B.bfres_shapes(archive('007'))[1][1]
    def grab(path):
        load(path.resolve()); out = {}
        for o in bpy.data.collections['Battle'].objects:
            if o.type != 'MESH': continue
            me = o.data; tag = [a.value for a in me.attributes['fw_vertex'].data]; uv = me.uv_layers.active.data
            names = [g.name for g in o.vertex_groups]
            verts = [(t, tuple(v.co), tuple(sorted((names[g.group], g.weight) for g in v.groups))) for t, v in zip(tag, me.vertices)]
            polys = [(tuple(tag[i] for i in f.vertices), tuple(tuple(uv[l].uv) for l in f.loop_indices)) for f in me.polygons]
            out[o.name] = verts, polys
        return out, {i.name: pixels(i).copy() if tuple(i.size) == (2048, 2048) else np.array(i.pixels[:]) for i in bpy.data.images if i.packed_file}
    (m0, i0), (m1, i1) = grab(before), grab(after)
    assert m0.keys() == m1.keys() and i0.keys() == i1.keys()
    for name in m0:
        if name != DRESS: assert m0[name] == m1[name], name
    assert [v for v in m0[DRESS][0] if v[0] not in own | stem] == [v for v in m1[DRESS][0] if v[0] not in own]
    assert [f for f in m0[DRESS][1] if f[0][0] not in stem] == m1[DRESS][1]
    moved = [v for v in m1[DRESS][0] if v[0] in own]; assert len(moved) == len(own)
    far = max(np.linalg.norm(np.array([c[0], c[2], -c[1]])-p0[s]) for s, c, _ in moved)
    assert far < 1e-6, far
    for name in i0:
        diff = np.abs(i0[name]-i1[name])
        if name != 'Kalla_Base.png': assert diff.max() == 0, name; continue
        hit = diff.max(2) > .5; allow = np.zeros_like(hit); allow[z['y'], z['x']] = True
        assert hit.any() and not (hit & ~allow).any()
        print('Marked texels', int(hit.sum()))
    print('Same as CD_007 on', len(moved), 'vertices, largest difference %.7f mm' % (far*1000), '- all else unchanged', flush=True)
    verify('Kalla', after.resolve())


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    {'data': data, 'preview': preview, 'apply': apply, 'check': check}[argv[0]](*(Path(s) for s in argv[1:]))
