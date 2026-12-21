"""Apply the early studio palette to the fitted Kalla battle outfit, RGB only."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


def coverage(root, parts):
    """Use triangles from the final outfit. Pad seams only into unassigned space."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt

    canvas = Image.new('L', (2048, 2048))
    draw = ImageDraw.Draw(canvas)
    for part in parts:
        with np.load(root / f'{part}.0.npz') as mesh:
            for tri in mesh['uv'][mesh['f']] * 2048:
                draw.polygon(tri.ravel().tolist(), part)
    labels = np.asarray(canvas)
    distance, nearest = distance_transform_edt(labels == 0, return_indices=True)
    return np.where(distance <= 5, labels[tuple(nearest)], 0)


def petal_tips(channel):
    # Each feather has its own length. Follow the existing gold outlines so
    # the pink meets the edges cleanly and the little oval centres stay teal.
    from scipy.ndimage import label, find_objects, distance_transform_edt

    mask = channel[1590:, :1290] > 164
    ids, count = label(mask)
    petals = np.zeros(count + 1, dtype=bool)
    eyes = 0
    for i, (ys, xs) in enumerate(find_objects(ids), 1):
        if ys.start + 1590 < 1850:
            continue
        if 13 <= xs.stop - xs.start <= 17 and 30 <= ys.stop - ys.start <= 35:
            eyes += 1
        else:
            petals[i] = True
    assert eyes == 15, eyes
    nearest = distance_transform_edt(~mask, return_distances=False, return_indices=True)
    result = np.zeros(channel.shape, dtype=bool)
    result[1590:, :1290] = petals[ids[tuple(nearest)]]
    return result


def dress(root, current, glow):
    from battle_fit12 import B, archive, bntx

    textures = bntx(archive('419a'))['texs']

    def sample(suffix):
        tex, = [t for t in textures if t.name.endswith(suffix)]
        return B.astc_decode(B.level_blocks(tex, 0), tex.fmt == 0x3406)[:, :, :3]

    # The studio outfit used the class color regions. The current model only
    # uses some islands and has its own illuminated details and waist clasp.
    area = coverage(root, [1, 2, 5, 7])
    keep = (glow.max(2) > 0) | (sample(b'_EM').max(2) > 20)
    y, x = np.nonzero((area > 0) & ~keep)
    cloth = sample(b'_BC')[y, x].astype('f')
    cm = sample(b'_CM')
    red, green, blue = cm[y, x].T.astype('f') / 255
    luminance = (cloth @ np.array([.30, .59, .11], 'f')) / 160
    # Reuse the existing weave and trim boundaries. Neutral accessories
    # get the studio's champagne tone, including the quills on the train.
    rgb = current[y, x].astype('f')
    # Retain the gold piping on the fitted ribbons and the painted trims
    # added to the outfit after the early class render.
    r, g, b = rgb.T
    piping = np.clip(np.minimum(r-g, g-b) / 22., 0, 1)
    rgb *= [.86, .92, 1.13]
    edge = rgb.copy()
    train = (x < 1290) & (y >= 1590)
    rgb[train] = cloth[train]

    def dye(mask, color):
        swatch = np.frombuffer(bytes.fromhex(color), dtype='u1')
        rgb[:] += mask[:, None] * (luminance[:, None] * swatch - rgb)

    # Colors from native12/divine.py, without its stamped heart repeats.
    dye(red, '214e56')
    dye(blue, 'a63a67')
    dye(green, '99d1c1')
    tips = green * train
    dye(tips * np.clip((y/4 - 429)/54, 0, 1), '20595c')
    dye(tips * petal_tips(cm[:, :, 1])[y, x], 'e891ae')
    dye(green * (y < 880), '31686d')
    dye(red * (x > 1160) * (y < 560), '447e81')
    rgb += piping[:, None] * (edge - rgb)
    result = current.copy()
    result[y, x] = rgb.round().clip(0, 255).astype('u1')
    assert np.array_equal(result[keep], current[keep])
    return result


def personal(root, current):
    # Match the newer CD_007 pieces to the palette without moving their UVs.
    area = coverage(root, [4, 6])
    y, x = np.nonzero(area)
    rgb = current[y, x].astype('f')
    r, g, b = rgb.T.copy()
    metal = (r > g + 8) & (g > b + 12)
    rgb[metal] *= [.885, .925, 1.075]
    teal = (g > r) & (b > r)
    fans = teal & (x < 925) & (y < 1050)
    rgb[fans] *= [1.50, 1.33, 1.4]
    belt = teal & (x > 1220) & (y < 950)
    # The garland samples the belt. Blend the brighter leaf green into
    # the belt's existing shadows instead of putting a hard patch on it.
    leaf = np.clip((155 - g[belt]) / 50, 0, 1)[:, None]
    rgb[belt] *= [.58, .83, .92] + leaf * [.62, .35, .23]
    # Only the independent ridge swatch gets a champagne accent.
    ridge = (abs(x - 898) <= 11) & (abs(y - 290) <= 16)
    assert not np.any(coverage(root, [4])[y[ridge], x[ridge]])
    rgb[ridge] = np.array([216, 178, 135]) * (g[ridge, None]/176)
    result = current.copy()
    result[y, x] = rgb.round().clip(0, 255).astype('u1')
    return result


def source(root, output):
    from PIL import Image

    def tex(tag):
        with Image.open(root / f'Kalla_{tag}.png') as im:
            return np.array(im)[:, :, :3]

    # Run on the pre-recolor export. Guard against tinting a second time or
    # replacing a different version of the personal painted details.
    baseline = {
        'BC': 'd3082f8e2e85ae7ce86f9d775c1220056bc547922dab13ed877ba6940144e47c',
        'Base': 'd8dab49c899acebb3108d7a657406e7e4a97cabc6441898938e5440bb619de10',
        'EM': 'af6b7ce97edfc0d3aad945f1aefe0eeaaedb7b9d1634b40927e2679739d07bf8',
    }
    for tag, digest in baseline.items():
        path = root / f'Kalla_{tag}.png'
        assert sha256(path.read_bytes()).hexdigest() == digest, path
    data = {}
    for tag in ('BC', 'Base'):
        old = tex(tag)
        new = dress(root, old, tex('EM')) if tag == 'BC' else personal(root, old)
        changed = np.any(old != new, axis=2)
        print(tag, int(changed.sum()), 'pixels changed')
        data[tag] = new
    np.savez_compressed(output, **data)


def apply(start, data, end):
    import bpy
    import shutil
    from kalla_silhouette import bake

    assert start.resolve() != end.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()), load_ui=False, use_scripts=False)
    images = {key: bpy.data.images[f'Kalla_{key}.png'] for key in ('BC', 'Base')}
    if all(im.get('fw_studio_palette') for im in images.values()):
        shutil.copyfile(start, end)
        return
    assert images['BC'].get('fw_waist_heart')
    assert sha256(start.read_bytes()).hexdigest() == (
        '97c9d5bc3335e4344a2803c192b13c7551049c308f7f2a5007763b900320e592'
    ), 'Use the fitted Kalla.blend from 6bf45888'
    with np.load(data) as colors:
        y, x = np.ogrid[0:2048, 0:2048]
        for tag, im in images.items():
            bake(im, y, x, colors[tag])
            im['fw_studio_palette'] = True
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(end.resolve()), compress=True, relative_remap=False)


def check(before, after):
    """The only binary difference allowed is the Kalla base color block."""
    from battle_fit12 import B, bntx, decode

    def load(folder):
        raw = decode((folder / 'CD_x07.bfres.zst').read_bytes())
        _, offset, size = B.bfres_bntx(raw)
        color, = [t for t in bntx(raw)['texs'] if t.name == b'CD_x07_BC']
        start = raw.index(color.data, offset, offset + size)
        return raw, start, len(color.data)

    old, a, n = load(before)
    new, b, m = load(after)
    assert (a, n) == (b, m) and old != new
    assert old[:a] == new[:a] and old[a+n:] == new[a+n:]
    material = 'CD_x07.matb.zst'
    assert (before / material).read_bytes() == (after / material).read_bytes()
    print('Only CD_x07_BC changed. All other model and material bytes match.')


if __name__ == '__main__':
    if '--check' in sys.argv:
        check(*(Path(s) for s in sys.argv[sys.argv.index('--check')+1:]))
    elif '--source' in sys.argv:
        source(*(Path(s) for s in sys.argv[sys.argv.index('--source')+1:]))
    else:
        apply(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
