"""Check Kalla's waist after kalla_waist.py: train, pleats, garlands and hip plates.

Replaces check_vines.py, which covered the removed flounce, its scallops and
the 32 stems sewn to the middle skirt. Pass the CD_x07 export folder and the
cloth matrix archive after --.
"""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kalla_silhouette import shells
from kalla_waist import HEM, Motion, exposed, tree

# Garland faces of the first string with its clasps, and of the second string.
FIRST, SECOND = 5856, 5376
# kalla_hemtrim.py appends the gold cord on the ruffle hem after both strings.
TRIM = 900


def verify(root, motion):
    pieces = json.loads((root/'parts.json').read_text())
    names = [p['object'] for p in pieces]
    assert len(pieces) == 7 and 'Kalla • Apsaras middle skirt' not in names
    fit = Motion(motion)
    keys = fit.keys
    assert keys[0] == 'bind' and len(keys) == 220

    def load(name, level=0):
        j = names.index(name)
        with np.load(root/f'{j}.{level}.npz', allow_pickle=False) as z:
            p, f, uv, i, w = [z[k] for k in ('p', 'f', 'uv', 'i', 'w')]
        ix = np.array([fit.bones.index(g) if g in fit.bones else -1 for g in pieces[j]['groups']])[i]
        assert not ((ix < 0) & (w > 0)).any()
        W = np.zeros((len(p), len(fit.bones)))
        np.add.at(W, (np.arange(len(p))[:, None], ix), w)
        return p, f, uv, W

    # The removed layers are gone and the pleats are lined to the hem.
    p, f, uv, W = load('Kalla • CD_419a_Dress')
    body = f[:len(f)-323-2*HEM]
    ids = shells(p, body)[body[:, 0]]
    sizes = {int((ids == g).sum()): g for g in np.unique(ids)}
    assert 3307 in sizes and 323 in sizes and not {1172, 1635} & set(sizes)
    train, pleats = body[ids == sizes[3307]], body[ids == sizes[323]]
    solid = np.vstack([pleats, f[len(body):]])
    weld = np.unique(p.round(5), axis=0, return_inverse=True)[1].ravel()
    pairs = np.sort(weld[solid][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    edge, n = np.unique(pairs, axis=0, return_counts=True)
    height = np.zeros(weld.max()+1)
    height[weld] = p[:, 1]
    assert not (height[edge[n == 1]].max(1) < .87).any(), 'open pleat hem'

    # Hip skin stays under the train and pleats.
    bp, bf, _, bw = load('Kalla • CD_419a_Body1')
    y = bp[bf][:, :, 1]
    hips = bf[(y.max(1) < .93) & (y.min(1) > .64)]
    posed = fit.pose(p, W)
    cover = np.vstack([train, solid])
    rows = exposed(fit, (bp, hips, bw), [(q, cover) for q in posed])
    count = np.bincount([e for e, _, _ in rows], minlength=len(keys))
    print('Hip points outside the skirt:', count.sum(), 'in', (count > 0).sum(), 'samples, worst',
          [(keys[e], int(count[e])) for e in np.argsort(-count)[:6] if count[e]], flush=True)
    assert all(keys[e].startswith('Attack') for e in np.flatnonzero(count))
    assert count.max() <= 40 and (count > 0).sum() <= 16

    # The train passes behind the pleat hem on the sides and back.
    low = np.unique(solid)
    rim = low[p[low, 1] < .835]
    side = rim[abs(np.degrees(np.arctan2(p[rim, 0], p[rim, 2]))) > 45]
    for e in range(0, len(keys), 4):
        t = tree(posed[e], train)
        axis = posed[e, np.unique(pleats)].mean(0)
        for i in side[::5]:
            q = posed[e, i]
            d = (axis-q)*[1, 0, 1]
            d /= np.linalg.norm(d)
            assert t.ray_cast(tuple(q-[0, .006, 0]-.02*d), tuple(d), .4)[0] is not None, \
                (keys[e], 'gap under the pleats', p[i])
    print('Train closed behind the pleat hem', flush=True)

    # Garlands: 11 leaves, two vines and two budded clasps on each hip. The
    # second string from kalla_tier.py repeats the leaves and vines. It meets
    # the first one in the clasps, so tell them apart by face order.
    gp, gf, _, gw = load('Kalla • Leaf garlands')
    assert pieces[names.index('Kalla • Leaf garlands')]['source'] == '007'
    kinds = {}
    assert len(gf) in (FIRST+SECOND, FIRST+SECOND+TRIM), len(gf)
    strings = [gf[:FIRST], gf[FIRST:FIRST+SECOND]]
    cord = gf[FIRST+SECOND:]
    for string in strings:
        assert len(string) in (FIRST, SECOND)
        part = shells(gp, string)[string[:, 0]]
        for g in np.unique(part):
            q = string[part == g]
            s = 1 if gp[q][:, :, 0].mean() > 0 else -1
            kinds.setdefault((s, {156: 'leaf', 486: 'vine'}.get(len(q), 'clasp')), []).append(q)
    for s in (-1, 1):
        assert [len(kinds[s, k]) for k in ('leaf', 'vine', 'clasp')] == [22, 4, 4], {k: len(v) for k, v in kinds.items()}

    hp, hf, _, hw = load('Kalla • Apsaras hip jewels')
    assert len(hf) == 1044+4*12
    c = uv[f].mean(1)*2048
    belt = (c[:, 0] > 1000) & (c[:, 0] < 1195) & (c[:, 1] > 1210) & (c[:, 1] < 1360)
    tp, tf, _, tw = load('Kalla • Original • CD_007_Dress')
    ap, af, _, aw = load('Kalla • Original • CD_007_Body')
    G, H, A, B, T = (fit.pose(q, w) for q, w in ((gp, gw), (hp, hw), (ap, aw), (bp, bw), (tp, tw)))
    hanging = np.vstack([q for (s, k), v in kinds.items() if k != 'clasp' for q in v])
    against = {'cloth': {}, 'hip plates': {}, 'body or arms': {}, 'ties and belt': {}}
    touched = {}
    rim = {'body or arms': {}, 'leaves': {}, 'ties and belt': {}, 'hip plates': {}}
    for e, key in enumerate(keys):
        g = tree(G[e], hanging)
        if len(cord):
            # The hem cord rides on the ruffle's edge by design; it must stay off her skin.
            c = tree(G[e], cord)
            for name, other in (('body or arms', tree(B[e], bf)), ('body or arms', tree(A[e], af)), ('leaves', g),
                                ('ties and belt', tree(T[e], tf)), ('hip plates', tree(H[e], hf))):
                n = len(c.overlap(other))
                if n:
                    rim[name][key] = rim[name].get(key, 0)+n
        jewels, mounts = tree(H[e], hf[:1044]), tree(H[e], hf[1044:])
        for name, other in (('cloth', tree(posed[e], cover)), ('hip plates', jewels),
                            ('body or arms', tree(B[e], bf)), ('body or arms', tree(A[e], af)),
                            ('ties and belt', tree(T[e], tf))):
            n = len(g.overlap(other))
            if n:
                against[name][key] = against[name].get(key, 0)+n
        # Every leaf stays on a vine and the upper vine in both clasps.
        for s in (-1, 1):
            for n in (0, 1):
                vines = tree(G[e], np.vstack(kinds[s, 'vine'][2*n:2*n+2]))
                assert all(tree(G[e], q).overlap(vines) for q in kinds[s, 'leaf'][11*n:11*n+11]), (key, n, 'loose leaf')
                assert sum(bool(tree(G[e], q).overlap(vines)) for q in kinds[s, 'clasp']) >= 2, (key, n, 'loose vine')
        hit = len(tree(posed[e], f[~belt]).overlap(jewels))
        assert hit < 237, (key, 'hip plate in skirt', hit)
        if hit:
            touched[key] = hit
        waist = tree(posed[e], f[belt])
        assert {b//12 for _, b in waist.overlap(mounts)} == set(range(4)), (key, 'belt attachment')
        assert {b//12 for _, b in jewels.overlap(mounts)} == set(range(4)), (key, 'plate attachment')
    for name, tab in against.items():
        print('Garlands against', name, len(tab), 'samples, most', max(tab.values(), default=0),
              sorted(tab.items(), key=lambda t: -t[1])[:6], flush=True)
    if len(cord):
        for name, tab in rim.items():
            print('Hem cord against', name, len(tab), 'samples, most', max(tab.values(), default=0),
                  sorted(tab.items(), key=lambda t: -t[1])[:6], flush=True)
        assert not rim['body or arms'], 'hem cord on skin'
    print('Hip plates touch the skirt in', len(touched), 'samples, at most', max(touched.values(), default=0), flush=True)
    for name in ('cloth', 'hip plates', 'body or arms'):
        calm = [k for k in against[name] if k.startswith(('bind', 'IdleLoop'))]
        assert not calm, (name, 'contact at rest', calm)
    assert 'bind' not in touched
    for level in range(1, 5):
        for n in ('Kalla • Leaf garlands', 'Kalla • Apsaras hip jewels'):
            assert np.array_equal(load(n)[0], load(n, level)[0]), (n, level)
    print('Waist, train and garlands verified across', len(keys), 'samples')


if __name__ == '__main__':
    verify(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
