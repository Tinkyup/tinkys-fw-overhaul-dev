"""Design pass over Kalla's waist: colours, slit trim and garland rhythm.

Later pass over kalla_waist.py. The shorts take the bodice teal, the petals
start in deep teal at the waistband, the front opening gets a gold edge and
the garland leaves run longest at the hip. No faces are added.

  python3 kalla_design.py --source <CD_x07 export> colors.npz
  blender ... -P kalla_design.py -- in.blend kmotion2.npz colors.npz out.blend
  python3 kalla_design.py --check <build before> <build after>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
MARK = 'fw_design_pass'
TEAL = (49, 105, 110)    # Median of the bodice cloth.
DEEP = (58, 142, 145)    # The petals just above their gold frames.
MINT = (159, 217, 200)
GOLD = (228, 185, 142)
GOLD_MU = (201, 181, 255)
# Height above the ground where the top colour starts to fade and is gone.
FADE = (.78, .60)
TRIM = 9.0
# From front to back. Long and short leaves alternate around the hip.
LENGTH = [.058, .078, .072, .104, .100, .146, .100, .104, .072, .078, .058]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def regions(root):
    """Texel maps from the exported dress: shorts, petal height, slit distance."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from kalla_silhouette import shells
    from kalla_waist import HEM

    with np.load(Path(root)/'1.0.npz') as z:
        p, f, uv, src = z['p'], z['f'], z['uv']*2048, z['src']

    def cover(tris):
        im = Image.new('L', (2048, 2048))
        d = ImageDraw.Draw(im)
        for t in tris:
            d.polygon(t.ravel().tolist(), 1, 1)
        return np.asarray(im) > 0

    def pad(mask, taken, n=5):
        far, ix = distance_transform_edt(~mask, return_indices=True)
        return mask | ((far <= n) & ~taken), ix

    body = f[:len(f)-323-2*HEM]
    ids = shells(p, body)[body[:, 0]]
    train = body[ids == next(g for g in np.unique(ids) if (ids == g).sum() == 3307)]
    whole = shells(p, f)[f[:, 0]]
    shorts = whole == shells(p, f)[np.flatnonzero(src == 13389)[0]]
    assert shorts.sum() == 238
    # The other parts on this sheet: rear ribbon and hip plates.
    others = []
    for j in (2, 6):
        with np.load(Path(root)/f'{j}.0.npz') as z:
            others.append((z['uv']*2048)[z['f']])
    own = cover(uv[f[shorts]])
    rest = cover(np.concatenate([uv[f[~shorts]]]+others))
    assert not (own & rest).any()
    short = pad(own, rest)[0]

    # Each printed petal is one island of 60 to 90 faces, about 90 pixels wide.
    e = train[:, [0, 1, 1, 2]].reshape(-1, 2)
    lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(p),)*2))[1]
    group = lab[train[:, 0]]
    petals = []
    for g in np.unique(group):
        t = train[group == g]
        x, y = uv[t][:, :, 0], uv[t][:, :, 1]
        if len(t) > 60 and y.max() > 2030 and np.ptp(x) > 60:
            petals.append(t)
    assert len(petals) == 15, len(petals)
    height = np.zeros((2048, 2048))
    seen = np.zeros((2048, 2048), bool)
    for t in np.concatenate(petals):
        a, b, c = uv[t]
        x0, y0 = np.floor(uv[t].min(0)).astype(int).clip(0)
        x1, y1 = np.ceil(uv[t].max(0)).astype(int).clip(0, 2047)+1
        gy, gx = np.mgrid[y0:y1, x0:x1]+.5
        m = np.linalg.pinv(np.vstack([uv[t].T, np.ones(3)]))
        w = np.einsum('ij,jyx->iyx', m, np.stack([gx, gy, np.ones_like(gx)]))
        ok = (w > -.05).all(0)
        s = (slice(y0, y1), slice(x0, x1))
        height[s] = np.where(ok, np.einsum('iyx,i->yx', w.clip(0)/w.clip(0).sum(0), p[t][:, 1]), height[s])
        seen[s] |= ok
    petal = cover(uv[np.concatenate(petals)])
    rest = cover(np.concatenate([uv[body[~np.isin(body, train).all(1)]]]+others))
    area, ix = pad(petal & seen, rest)
    height = height[tuple(ix)]

    # The two petals beside the front opening, by their middle angle.
    angle = np.degrees(np.arctan2(p[:, 0], p[:, 2]))
    def middle(t):
        v = np.unique(t)
        v = v[(p[v, 1] > .35) & (p[v, 1] < .75)]
        return np.median(angle[v])
    front = sorted(petals, key=lambda t: abs(middle(t)))[:2]
    front.sort(key=middle)
    assert middle(front[0]) < -10 and middle(front[1]) > 10, [middle(t) for t in front]
    near = np.full((2048, 2048), 1e9)
    for t, side in zip(front, (1, -1)):
        pairs = np.sort(t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
        edge, n = np.unique(pairs, axis=0, return_counts=True)
        edge = edge[n == 1]
        # The edge facing the opening lies on one side of the petal's own axis.
        lo = np.array([np.median(uv[np.unique(t)][abs(uv[np.unique(t), 1]-v) < 40, 0]) for v in uv[edge].mean(1)[:, 1]])
        mid = uv[edge].mean(1)
        run = abs(np.diff(uv[edge], axis=1)[:, 0])
        horizontal = run[:, 1] < run[:, 0]
        # Which image side faces the opening follows from the angle across the petal.
        v = np.unique(t)
        v = v[(p[v, 1] > .4) & (p[v, 1] < .7)]
        turn = np.sign(np.polyfit(uv[v, 0], angle[v], 1)[0])
        edge = edge[((mid[:, 0]-lo)*turn*side > 10) & ~horizontal]
        gy, gx = np.mgrid[1590:2048, 0:1300]+.5
        for a, b in uv[edge]:
            d = b-a
            s = np.clip(((gx-a[0])*d[0]+(gy-a[1])*d[1])/(d@d), 0, 1)
            r = np.hypot(gx-a[0]-s*d[0], gy-a[1]-s*d[1])
            near[1590:, :1300] = np.minimum(near[1590:, :1300], r)
        print('Slit edge', len(edge), 'edges, middle angle', round(float(middle(t))), 'height',
              p[edge][:, :, 1].min().round(2), p[edge][:, :, 1].max().round(2), flush=True)
    near[~area] = 1e9
    # Full width inside, half a pixel of softening on the inner side.
    trim = np.clip(TRIM+.5-near, 0, 1)
    return short, area, height, trim


def source(root, output):
    from PIL import Image
    current = np.asarray(Image.open(Path(root)/'Kalla_BC.png').convert('RGB')).astype('f')
    short, area, height, trim = regions(root)
    out = current.copy()
    r, g, b = current.transpose(2, 0, 1)
    pink = (r > g+20) & (b > g+16)
    m = short & pink
    base = np.median(current[m], axis=0)
    out[m] = current[m]/base*TEAL
    # Scale the cloth to the deep tone. The gold quills keep their colour.
    top = area*smooth((height-FADE[1])/(FADE[0]-FADE[1]))
    cloth = np.clip((b-r)/25, 0, 1)
    # Match the shade as well, so the painted light patches don't show through.
    light = (current@[.3, .59, .11])/(np.array(MINT)@[.3, .59, .11])
    goal = np.array(DEEP)*(.35+.65*light[:, :, None])
    k = (top*cloth)[:, :, None]
    out += k*(goal-out)
    grain = current[1810:1880, 300:306].mean(1)
    grain = np.tile((grain@[.3, .59, .11])/(grain@[.3, .59, .11]).mean(), 30)[:2048]
    gold = np.array(GOLD)*grain[:, None, None]
    out += trim[:, :, None]*(gold-out)
    out = out.round().clip(0, 255).astype('u1')
    y, x = np.nonzero((out != current).any(2))
    print('Pixels changed', len(y), 'shorts', int(m.sum()), 'petals', int((k[:, :, 0] > 0).sum()),
          'trim', int((trim > 0).sum()), flush=True)
    np.savez_compressed(output, y=y, x=x, rgb=out[y, x], trim=(trim*255).round().astype('u1'))


def trim_metal(root, plane):
    """Give the painted slit trim the petal frames' metal response."""
    trim = regions(root)[3][:, :, None]
    plane[:, :, :3] = (plane[:, :, :3]*(1-trim)+np.array(GOLD_MU)*trim).round().astype('u1')


def leaves(coll, motion):
    """Rebuild the garlands with the new lengths, on the same faces."""
    import kalla_waist as K
    from kalla_silhouette import shells
    fit = K.Motion(motion)
    p, f, uv, W = K.grab(coll.objects[K.DRESS], fit)
    body = f[:len(f)-323-2*K.HEM]
    ids = shells(p, body)[body[:, 0]]
    size = {int((ids == g).sum()): body[ids == g] for g in np.unique(ids)}
    jewels = K.grab(coll.objects[K.JEWELS], fit)
    obj = coll.objects[K.NAME]
    old = K.grab(obj, fit)
    q, g, coords, w, _ = K.garlands(p, (size[323], size[3307]), W, jewels, fit)
    # The previous lengths must give back the current mesh before replacing it.
    assert np.array_equal(g, old[1]) and np.abs(coords*2048-old[2]).max() < .01
    assert np.abs(q-old[0]).max() < 1e-5, np.abs(q-old[0]).max()
    K.LENGTH, K.FULL = LENGTH, .8
    q, g, coords, w, parts = K.garlands(p, (size[323], size[3307]), W, jewels, fit)
    assert np.array_equal(g, old[1]) and np.abs(coords*2048-old[2]).max() < .01
    obj.data.vertices.foreach_set('co', np.c_[q[:, 0], -q[:, 2], q[:, 1]].astype('f').ravel())
    obj.data.update()
    everyone = list(range(len(q)))
    for group in obj.vertex_groups:
        group.remove(everyone)
    for k in np.flatnonzero(w.max(0) > 0):
        if fit.bones[k] not in obj.vertex_groups:
            obj.vertex_groups.new(name=fit.bones[k])
    K.assign(obj, w, fit.bones)


def apply(start, motion, data, output):
    import bpy
    from prepare import load, verify
    from kalla_silhouette import bake
    assert start.resolve() != output.resolve()
    load(start.resolve())
    coll = bpy.data.collections['Battle']
    dress = coll.objects['Kalla • CD_419a_Dress']
    assert dress.get('fw_waist_garlands') and not dress.get(MARK)
    leaves(coll, motion)
    with np.load(data) as z:
        bake(bpy.data.images['Kalla_BC.png'], z['y'], z['x'], z['rgb'])
    dress[MARK] = 1
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True, relative_remap=False)
    verify('Kalla', output.resolve())


def check(before, after):
    """Compare the packed builds: only the planned texels and leaves moved."""
    from battle_fit12 import B, bntx, decode
    from scipy.ndimage import binary_dilation

    def read(folder):
        raw = decode((Path(folder)/'CD_x07.bfres.zst').read_bytes())
        out = {}
        for t in bntx(raw)['texs']:
            if t.name[-2:] in (b'BC', b'MU'):
                out[t.name[-2:]] = B.astc_decode(B.level_blocks(t, 0), t.fmt == 0x3406)[:, :, :3].astype('i2')
            else:
                out[t.name] = t.data
        return out

    old, new = read(before), read(after)
    root = Path(after)/'CD_x07'
    short, area, height, trim = regions(root)
    plan = {b'BC': short | (area & (height > FADE[1])) | (trim > 0), b'MU': trim > 0}
    for key in old:
        if key not in plan:
            assert old[key] == new[key], key
            continue
        near = np.zeros((4096, 2048), bool)
        near[:2048] = binary_dilation(plan[key], np.ones((3, 3)), iterations=8)
        assert np.array_equal(old[key][~near], new[key][~near]), key
    c = new[b'BC'][:2048]
    def tone(mask):
        return np.median(c[mask], axis=0).round().astype(int)
    inner = area & (trim == 0) & (c[:, :, 2] > c[:, :, 0]+20)
    rows = {'shorts': (short, TEAL), 'petal top': (inner & (height > .78) & (height < .84), DEEP),
            'petal middle': (inner & (abs(height-.5) < .03), None), 'trim': (trim > .99, GOLD)}
    for name, (mask, goal) in rows.items():
        t = tone(mask)
        print(name, t, 'goal', goal, 'pixels', int(mask.sum()))
        assert goal is None or np.abs(t-goal).max() <= 14, name
    assert tone(rows['petal middle'][0])[1] > DEEP[1]+35
    # Only the garland leaves moved.
    for j in range(7):
        for level in range(5):
            with np.load(Path(before)/f'CD_x07/{j}.{level}.npz') as a, np.load(root/f'{j}.{level}.npz') as b:
                same = [k for k in a.files if j != 5 or k in ('f', 'uv', 'src')]
                assert all(np.allclose(a[k], b[k], atol=1e-6, rtol=0) for k in same), (j, level)
    with np.load(root/'5.0.npz') as z:
        from kalla_silhouette import shells
        p, f = z['p'], z['f']
        ids = shells(p, f)[f[:, 0]]
        size, at = [], []
        for g in np.unique(ids):
            q = p[np.unique(f[ids == g])]
            if (ids == g).sum() == 156 and q[:, 0].mean() > 0:
                size.append(np.linalg.norm(q[None]-q[:, None], axis=2).max())
                at.append(np.degrees(np.arctan2(q[:, 0].mean(), q[:, 2].mean())))
    order = np.argsort(at)
    size = np.array(size)[order]
    print('Leaf lengths mm, front to back', (size*1000).round().astype(int))
    assert size.argmax() == 5 and max(size[0], size[-1]) < .5*size[5]
    print('Colours, trim and leaves match the plan. All other textures and meshes are unchanged.')


if __name__ == '__main__':
    if '--source' in sys.argv:
        source(*sys.argv[sys.argv.index('--source')+1:])
    elif '--check' in sys.argv:
        check(*sys.argv[sys.argv.index('--check')+1:])
    else:
        apply(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
