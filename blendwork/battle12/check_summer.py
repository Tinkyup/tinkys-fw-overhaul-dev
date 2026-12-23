"""Verify Kalla's shoulder, stocking removal and pink dye in the exported build."""
import json
from pathlib import Path
import sys

import numpy as np

from kalla_backheart import HEART, moved
from kalla_silhouette import shells
from kalla_waist import HEM, dress_parts


def boundary(p, f):
    weld = np.unique(p.round(5), axis=0, return_inverse=True)[1].ravel()
    pairs = f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    _, idx, n = np.unique(np.sort(weld[pairs], axis=1), axis=0,
                          return_index=True, return_counts=True)
    return pairs[idx[n == 1]]


def check_leg(folder, poses):
    names = json.loads((folder / 'parts.json').read_text())[0]['groups']
    bones = list(poses['bones'])
    mapping = np.array([bones.index(n) if n in bones else -1 for n in names])
    for level in range(5):
        data = dict(np.load(folder / f'0.{level}.npz'))
        p, f = data['p'], data['f']
        leg = (p[:, 0] < 0) & (p[:, 1] > .136) & (p[:, 1] < .710)
        assert leg.sum() > 12
        # Test the actual seam after decimation, including duplicate UVs.
        assert not leg[boundary(p, f)].all(1).any(), ('open shin', level)
        ids = mapping[data['i'][leg]]
        w = np.zeros((len(ids), len(bones)))
        assert not ((ids < 0) & (data['w'][leg] > 0)).any()
        np.add.at(w, (np.arange(len(ids))[:, None], ids), data['w'][leg])
        joints = w.max(0) > 0
        deformed = np.einsum('ekij,nk,nj->eni', poses['M'][:, joints], w[:, joints],
                             np.c_[p[leg], np.ones(len(ids))], optimize=True)
        _, first, ix = np.unique(p[leg].round(5), axis=0, return_index=True,
                                 return_inverse=True)
        delta = deformed - deformed[:, first][:, ix.ravel()]
        assert np.max(np.abs(delta)) < 1e-6, ('leg seam', level)
    print('Right leg continuous at five levels across', len(poses['keys']), 'samples')


def check_mesh(before, after, plan):
    # Faces in the remaining dress, the leaf attachments and all the other
    # layers should retain their positions, UVs and skinning.
    # kalla_waist.py removed the middle skirt (5) and rebuilt the garlands (6).
    for j in (0, 1, 2, 3, 4, 7):
        src = dict(np.load(before / f'{j}.0.npz'))
        out = dict(np.load(after / f'{6 if j == 7 else j}.0.npz'))
        p, f, v = out['p'], out['f'], out['src']
        old, new = src['f'], f
        if j == 4:
            # kalla_backheart.py moved the back heart to the waist heart's patch.
            heart = np.isin(src['src'], HEART)
            src['uv'][heart] = moved(src['uv'][heart])
        if j == 4 and len(f) != len(old):
            # kalla_openback.py removed the jade plate and the four back laces.
            gone = json.loads((Path(__file__).resolve().parent/'kalla_openback.json').read_text())
            old = old[~np.isin(src['src'][old], gone['src']).all(1)]
            # kalla_fans.py dropped the two stems and put the leaves and scrolls back to CD_007.
            fans = json.loads((Path(__file__).resolve().parent/'kalla_fans.json').read_text())
            stem = np.isin(src['src'][old], fans['stem']).all(1)
            assert stem.sum() == fans['faces'] and len(src['f'])-len(old) == gone['faces']
            old = old[~stem]
            # kalla_vinetops.py appended the two vine ends.
            tops = json.loads((Path(__file__).resolve().parent/'kalla_vinetops.json').read_text())
            new = f[:len(old)]
            assert len(f)-len(old) == tops['faces'] and np.isin(v[f[len(old):]], tops['src']).all()
            back = np.isin(v[new], fans['src'])
            assert np.array_equal(back.all(1), back.any(1))
            np.testing.assert_allclose(out['uv'][new], src['uv'][old], atol=1e-6, rtol=0)
            old, new = old[~back.all(1)], new[~back.all(1)]
        if j == 0:
            new = f[:len(old)]
            neck, leg, shoulder, side = np.split(f[len(old):], [52, 618, 666])
            assert np.array_equal(p[side], plan['side_p'][plan['side_f']])
            assert len(side) == 108
            rim = boundary(p, f)
            x, y, _ = p[rim[np.isin(rim, side).all(1)]].mean(1).T
            assert not ((y > 1.01) & (y < 1.125) & (x < -.045)).any(), 'open flank'
            assert np.array_equal(v[neck], plan['neck'])
            assert np.array_equal(p[leg], plan['p'][plan['f']])
            assert np.array_equal(p[shoulder], plan['shoulder_p'][plan['shoulder_f']])
            assert not np.any(np.isin(v[rim], plan['neck']))
            assert p[rim][((p[rim][:, :, 0] > 0) & (p[rim][:, :, 2] > .045)).all(1), :, 1].max() < 1.25
        if j == 1:
            assert not np.isin(v, plan['cut']).any()
            old = old[~np.isin(src['src'][old], plan['cut']).any(1)]
            lining = (v[f] == 23129).any(1) & (p[f, 0].mean(1) < 0)
            assert lining.sum() == 12
            train, flounce, pleats, pink = dress_parts(src['p'], src['f'], src['uv'][src['f']]*2048)
            stays = ~np.isin(src['src'][src['f']], plan['cut']).any(1) & ~flounce & ~pink
            old = src['f'][stays]
            # The pleat lining and hem follow the surviving faces.
            new = f[~lining][:len(old)]
            assert len(f)-lining.sum()-len(old) == pleats.sum()+2*HEM
            groups = shells(p, f)
            shorts = f[groups[f[:, 0]] == groups[np.flatnonzero(v == 13389)[0]]]
            rim = boundary(p, shorts)
            assert len(rim) == 22 and p[rim, 1].min() > .87
        # kalla_plates.py later moved the hip plates to the class position.
        # Their faces and UVs stay, and check_waist.py covers the new fit.
        for attr in ('uv',) if j == 7 else ('p', 'uv', 'i', 'w'):
            a, b = out[attr][new], src[attr][old]
            if j == 1 and attr == 'p':
                # The top of the train is wider since kalla_waist.py.
                same = (b[:, :, 1].max(1) < .58) | ~train[stays]
                assert abs(a - b).max() < .035
                a, b = a[same], b[same]
            np.testing.assert_allclose(a, b, atol=1e-6, rtol=0)
    print('Original body and all surviving garment faces match. Both leg linings closed.')


def check_color(before, after):
    from battle_fit12 import B, bntx, decode

    def read(folder):
        raw = decode((folder / 'CD_x07.bfres.zst').read_bytes())
        maps = {t.name: t for t in bntx(raw)['texs']}
        base = maps.pop(b'CD_x07_BC')
        pixels = B.astc_decode(B.level_blocks(base, 0), base.fmt == 0x3406)
        glow = maps.pop(b'CD_x07_EM')
        glow = B.astc_decode(B.level_blocks(glow, 0), False)[:, :, :3].astype('i2')
        return {name: t.data for name, t in maps.items()}, pixels[:, :, :3].astype('i2'), glow

    old_maps, old, old_glow = read(before)
    new_maps, new, new_glow = read(after)
    # kalla_design.py repaints the shorts and petals and adds the slit trim.
    # Its own check covers those texels and the trim's metal.
    assert old_maps.pop(b'CD_x07_MU') and new_maps.pop(b'CD_x07_MU')
    assert old_maps == new_maps
    # Only the hip plates' own islands carry the restored class glow. The
    # margin covers the compression blocks around their edges.
    from PIL import Image, ImageDraw
    from scipy.ndimage import binary_dilation
    from kalla_design import FADE, regions
    short, petals, height, trim = regions(after / 'CD_x07')
    design = np.zeros((4096, 2048), bool)
    # kalla_hemtrim.py deepened the skirt fade; its texels are listed in kalla_hemtrim_fade.png.
    fade = np.asarray(Image.open(Path(__file__).resolve().parent/'kalla_hemtrim_fade.png')) > 0
    design[:2048] = binary_dilation(short | (petals & (height > FADE[1])) | (trim > 0) | fade, np.ones((3, 3)), iterations=8)
    plates = Image.new('L', (2048, 4096))
    draw = ImageDraw.Draw(plates)
    with np.load(after / 'CD_x07/6.0.npz') as mesh:
        for tri in mesh['uv'][mesh['f']] * 2048:
            draw.polygon(tri.ravel().tolist(), 1, 1)
    near = binary_dilation(np.asarray(plates) > 0, iterations=12)
    assert np.array_equal(old_glow[~near], new_glow[~near]), 'glow outside the hip plates'
    mat = 'CD_x07.matb.zst'
    assert (before / mat).read_bytes() == (after / mat).read_bytes()
    y, x = np.ogrid[:4096, :2048]
    train = (y >= 1590) & (y < 2048) & (x < 1290)
    assert np.array_equal(old[train & ~design], new[train & ~design])

    def magenta(rgb):
        r, g, b = rgb.transpose(2, 0, 1)
        return (r > g + 40) & (b > g + 16) & (g < .59 * r) & ~train

    r, g, b = old.transpose(2, 0, 1)
    tips = train & (y > 1970) & (r > 250) & (b > g + 25)
    pink = np.median(old[tips], axis=0)
    was = magenta(old)
    assert was.sum() > 200000 and not magenta(new).any()
    for name, area in {
        'fringe': (y > 458) & (y < 747) & (x < 313),
        'bodice': (x > 1800) & (y > 510) & (y < 745),
        'clasp': (x < 416) & (y > 3140),
        'straps': (y > 850) & (y < 1100),
    }.items():
        assert (was & area).sum() > 5000
        rgb = np.median(new[was & area], axis=0)
        assert np.max(np.abs(rgb - pink)) <= 4, (name, rgb, pink)
        print(name, rgb, 'train', pink)


if __name__ == '__main__':
    before, after, data, motion = map(Path, sys.argv[1:])
    with np.load(data) as plan, np.load(motion) as poses:
        check_mesh(before / 'CD_x07', after / 'CD_x07', plan)
        check_leg(after / 'CD_x07', poses)
    check_color(before, after)
