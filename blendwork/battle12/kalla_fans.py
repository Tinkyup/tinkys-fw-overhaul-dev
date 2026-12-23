"""Put Kalla's shoulder leaves and collar scrolls back to their CD_007 form and paint the leaves like the train.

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
# Leaf tips on the outer side of the fan, in 2048 texels.
TIPS = [(452, 421), (245, 481), (661, 481), (13, 626), (894, 626), (67, 866), (839, 866), (186, 1013), (720, 1013), (450, 977), (454, 977)]
LENGTH = [255, 250, 250, 290, 290, 195, 195, 200, 200, 200, 200]     # texels from each tip to the collar
# Shares of the length: where the pink ends and how soft its edge is.
# POINT makes the pink reach further along the middle of the leaf. MARGIN texels past the edge keep the old colour from bleeding in.
TIP, SOFT, POINT, MARGIN = .34, .12, .35, 6


def joint(name):
    # x07 has no Ba-Bk leaf chains or cape helpers. The twist joint already drives the same leaves.
    if '__B' in name or 'Cape' in name or 'Mant' in name:
        return 'Jnt_C_Spine2' if name[4] == 'C' else f'Jnt_{name[4]}_Arm1Twist'
    return 'Jnt_C_Spine2' if '__C' in name else name


def fade(root):
    """Colours of the train cloth from the waist to the hem, and the pink of its tips."""
    from PIL import Image
    im = np.asarray(Image.open(root/'Kalla_BC.png').convert('RGB'))[:, 360:1240].astype('f4')
    def median(rows, pink=False):
        q = im[rows].reshape(-1, 3); r, g, b = q.T
        own = (r > 225) & (b > 225) & (g < 230) if pink else (b > r+15) & (g > r) & (abs(q-[25, 64, 70]).max(1) > 6)
        return np.median(q[own], axis=0)
    # Hem first: teal above the tips, aqua, the pale middle, the dark waist.
    return np.array([median(np.s_[y:y+16]) for y in (1916, 1868, 1804, 1724, 1660, 1628)]), median(np.s_[1964:1996], True)


def paint(root, uv, faces):
    """Texels of Kalla_Base in the train's colours. Only the outer leaf faces and a margin of empty texels are touched."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import binary_dilation, gaussian_filter1d
    from kalla_silhouette import shells
    front = uv[faces].mean(1)
    cv = Image.new('L', (2048, 2048)); d = ImageDraw.Draw(cv)
    # The outer side is the lower of the two islands. They share no vertex.
    g = shells(np.c_[uv, np.zeros(len(uv))], faces)[faces[:, 0]]
    outer = max(np.unique(g), key=lambda k: front[g == k, 1].mean())
    for tri in uv[faces[g == outer]]*2048: d.polygon([tuple(q) for q in tri], fill=1, outline=1)
    leaf = np.asarray(cv) > 0; mask = binary_dilation(leaf, iterations=MARGIN)
    Y, X = np.nonzero(mask); P = np.c_[X, Y]+.5
    rim = uv[np.unique(faces[g == outer])]*2048
    base = np.asarray(Image.open(root/'Kalla_Base.png').convert('RGB')).astype('f4').mean(2)[Y, X]; inside = leaf[Y, X]
    # Every leaf runs from its tip towards the collar. A texel belongs to the leaf whose axis is nearest.
    best = np.full(len(P), np.inf); along = np.zeros(len(P)); side = np.zeros(len(P)); which = np.zeros(len(P), int)
    for k, (tip, length) in enumerate(zip(TIPS, LENGTH)):
        q = rim[np.linalg.norm(rim-tip, axis=1).argmin()]
        assert np.linalg.norm(q-tip) < 14, (k, tip, q)
        own = np.ones(len(P), bool)
        if k == 9: own = P[:, 0] < 452
        if k == 10: own = P[:, 0] > 452
        r = np.linalg.norm(P-q, axis=1)
        axis = P[own & (r > 39) & (r < 99)].mean(0)-q; axis /= np.linalg.norm(axis)
        s = (P-q)@axis; t = abs((P-q)@[axis[1], -axis[0]])
        gap = np.hypot(t, np.maximum(0, s-length)); gap[~own] = np.inf
        near = gap < best; best[near] = gap[near]; along[near] = s[near]/length; side[near] = t[near]/length; which[near] = k
    # Keep the painted veins and rims as light and shadow. The old colour bands ran across the leaf, so
    # each texel is compared with the others at the same distance from the tip.
    relief = np.ones(len(P)); step = np.linspace(0, 1.3, 66)
    for k in range(len(TIPS)):
        at = which == k; b = np.digitize(along[at & inside], step)
        level = np.array([np.median(base[at & inside][b == j]) if (b == j).sum() > 8 else np.nan for j in range(1, 66)])
        ok = np.isfinite(level); mid = (step[1:]+step[:-1])/2
        level = gaussian_filter1d(np.interp(mid, mid[ok], level[ok]), .8)
        relief[at] = base[at]/np.interp(along[at], mid, level)
    relief[~inside] = 1; relief = np.clip(relief, .78, 1.12)[:, None]
    cloth, pink = fade(root)
    rgb = np.stack([np.interp(along, np.linspace(TIP, .92, len(cloth)), cloth[:, j]) for j in range(3)], 1)
    def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
    edge = smooth((TIP+SOFT/2-along-POINT*side)/SOFT)[:, None]
    rgb = (rgb*(1-edge)+pink*edge)*relief
    alpha = 1-smooth((along-.78)/.3)
    keep = alpha > .004
    return Y[keep], X[keep], np.clip(rgb, 0, 255)[keep], alpha[keep], pink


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
    y, x, rgb, alpha, pink = paint(root, uv[fan], tie['faces'])
    idx = {s: i for i, s in enumerate(a['src'])}
    d = np.linalg.norm(a['p'][[idx[s] for s in src]]-p[src], axis=1)*1000
    print('Moved back, mm: leaves mean %.1f max %.1f, scrolls mean %.1f max %.1f' % (d[:1554].mean(), d[:1554].max(), d[1554:].mean(), d[1554:].max()))
    print('Tip colour', pink.round().astype(int).tolist(), 'texels', len(y))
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
    """The two pieces match CD_007, the stems left, the leaves carry the new colours, and nothing else changed."""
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
        print('Repainted texels', int(hit.sum()))
    print('Same as CD_007 on', len(moved), 'vertices, largest difference %.7f mm' % (far*1000), '- all else unchanged', flush=True)
    verify('Kalla', after.resolve())


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    {'data': data, 'preview': preview, 'apply': apply, 'check': check}[argv[0]](*(Path(s) for s in argv[1:]))
