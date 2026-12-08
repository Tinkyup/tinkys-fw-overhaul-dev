"""Owner 2026-12-08: "the other 7 divine classes should follow cavalier - armor cloth secondary" ("Dark plates + cloth", gold / bronze stays); then "I don't want less contrast" and "Recolour generic soldiers helmets".
CD_412-423, 428, 429 (44 bodies) and the generic soldiers' helmets AC_412-421, 426-429 (14), read from the game update. (AC_422 / 423 need no change.)
Colour mask (_CM): main cloth -> second colour; the smaller parts that had another colour -> first colour (third on The Apsaras / The Trident), see MAP; The Blade's lace hem first colour. Dark, unsaturated, unlit areas
(armor_colour.py's rule; specks and shading lines dropped: an area must contain a 9x9 block and be dark in the median) -> second colour, base colour (_BC) x1.6 + 0.25 (at most 0.8) so that the tint shows.
Also second colour: The Avatar's cream robes and grey parts, The Trident's red cloth (made grey first). Cavalier helmets: plume and plates second colour, like the Cavalier.
All mips; only ASTC blocks that change are re-encoded, every byte outside the two textures is the game's. The same textures are in every body variant, so they are made once per class and sex.
Always built from the game's files. Argument 'preview FILE': writes only a picture (first colour red, second blue, third yellow; before | after)."""
import sys, os; sys.path.insert(0, '/home/claude/p1rec')
import numpy as np, bfresw as B
from PIL import Image, ImageFilter
V = '/mnt/user-data/uploads/131072/romfs/Character/'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/'
def comps(m):   # 4-connected areas of m as labels 1..n (run-based union-find, no scipy here)
    h, w = m.shape; e = np.zeros((h, w + 2), np.int8); e[:, 1:-1] = m; d = np.diff(e, axis=1); ys, xs = np.nonzero(d == 1); ye, xe = np.nonzero(d == -1); par = list(range(len(ys)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    st = np.searchsorted(ys, np.arange(h + 1))
    for y in range(1, h):
        i, j = st[y - 1], st[y]
        while i < st[y] and j < st[y + 1]:
            if xs[i] < xe[j] and xs[j] < xe[i]: par[f(j)] = f(i)
            if xe[i] < xe[j]: i += 1
            else: j += 1
    root = np.array([f(a) for a in range(len(par))]) + 1; lab = np.zeros((h, w), int)
    for y, a, z, r in zip(ys, xs, xe, root): lab[y, a:z] = r
    return lab
def texs(d):
    _, o, n = B.bfres_bntx(d); x = d[o:o + n]; T = {t.name[-2:].decode(): t for t in B.bntx_parse(x)['texs'] if t.name[-2:] in (b'BC', b'CM', b'EM')}; assert T['BC'].fmt == T['CM'].fmt == 0x3406 and T['EM'].fmt == 0x3401; return o, x, T
dec = lambda t, lv: B.astc_decode(B.level_blocks(t, lv), t.fmt == 0x3406)
def fil(x, F, k):   # k x k MinFilter / MaxFilter of a yes / no picture (edge pixels repeated), by running sums
    h = k // 2; a = np.pad(x.astype(np.int32), h, 'edge'); c = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1); n = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]; return n == k * k if F is ImageFilter.MinFilter else n > 0
def areas(m, L, top):   # areas of m that contain a 9x9 block and have median brightness < top
    core = fil(m, ImageFilter.MinFilter, 9); lab = comps(m); flat = np.argsort(lab, axis=None, kind='stable'); sl = lab.ravel()[flat]
    return np.isin(lab, [r for r in np.unique(lab[core]) if r and np.median(L.ravel()[flat[np.searchsorted(sl, r):np.searchsorted(sl, r, 'right')]]) < top])
# where the game's first / second / third colour parts go: 0 first, 1 second, 2 third
MAP = {'CD41': (1, 0, 1), 'CD418': (0, 2, 1), 'CD419': (0, 2, 1), 'CD42': (1, 0, 1), 'CD422': (0, 2, 1), 'CD423': (0, 2, 1), 'CD428': (0, 0, 1), 'CD429': (0, 0, 1),
       'AC412': (0, 1, 1), 'AC413': (0, 1, 1), 'AC414': (0, 0, 1), 'AC415': (0, 1, 1), 'AC416': (1, 0, 1), 'AC417': (1, 0, 1), 'AC418': (0, 2, 1), 'AC419': (0, 2, 1), 'AC420': (1, 0, 1), 'AC421': (1, 0, 1),
       'AC426': (1, 1, 1), 'AC427': (1, 1, 1), 'AC428': (0, 0, 1), 'AC429': (0, 0, 1)}
def make(T):
    """(mask of the dark / added parts, base colour change, colour mask change), all for mip 0"""
    bc, cm = (dec(T[k], 0)[:T[k].h, :T[k].w].astype(float) / 255 for k in ('BC', 'CM')); e = dec(T['EM'], 0)[:T['EM'].h, :T['EM'].w]; assert bc.shape == cm.shape
    em = np.asarray(Image.fromarray(e, 'RGBA').resize(bc.shape[1::-1], Image.BOX)) / 255.; c = bc[..., :3]; n = T['BC'].name[:6].decode().replace('_', ''); num = n[2:]; body = n[:2] == 'CD'; mp = MAP.get(n) or MAP[n[:4]]
    L = c @ [.299, .587, .114]; sat = c.max(-1) - c.min(-1); unlit = em[..., :3].max(-1) < .1; free = unlit & (cm[..., :3].max(-1) < .5); new = c.copy()
    p = areas((L < (.33 if n in ('AC420', 'AC421') else .45)) & (sat < .12) & free, L, .4 if body else .3)
    for k in ((1, 2) if body else ()):                                                           # tinted parts that are dark armour: whole part
        p = p | (areas((cm[..., k] > .5) & unlit & (L < .42), L, 1) if num in ('414', '415') else areas((cm[..., k] > .5) & unlit, L, .4))   # The Eternal: clear gap at 0.42
    new[p] = np.maximum(np.minimum(c[p] * 1.6 + .25, .8), c[p])
    if num in ('428', '429'):                                                                    # The Avatar: cream robes and grey parts the game does not tint
        m = free & ~p & (sat < .15) & (sat < .16 * c.max(-1)); p = p | areas(m & fil(fil(m | p, ImageFilter.MinFilter, 17), ImageFilter.MaxFilter, 23), L, 2)
    if num in ('422', '423'):                                                                    # The Trident: red cloth, made grey so that the tint shows
        q = areas(free & (c[..., 0] > c[..., 1] * 1.9) & (c[..., 0] > .25), L, 2); new[q] = np.minimum(L[q] * 1.6 + .25, .8)[:, None]; p = p | q
    ncm = np.zeros_like(c)
    for k in range(3): ncm[..., mp[k]] += cm[..., k]
    if body and num in ('420', '421'):                                                           # The Blade: lace hem (thin red parts beside the dark cape) -> first colour
        red = cm[..., 0] > .5; lace = red & ~fil(fil(red, ImageFilter.MinFilter, 61), ImageFilter.MaxFilter, 65) & fil(p, ImageFilter.MaxFilter, 31); ncm[lace] = 0; ncm[lace, 0] = cm[lace, 0]
    ncm[p] = (0, 1, 0)
    return p, new - c, ncm.clip(0, 1) - cm[..., :3]
def down(a, w, h): return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((w, h), Image.BOX)) for k in range(a.shape[-1])], -1)
def pad(a, H, W): return np.pad(a, ((0, H - a.shape[0]), (0, W - a.shape[1]), (0, 0)), 'edge')
def build(T):
    p, dbc, dcm = make(T); out = {}; err = []
    for k, delta in (('BC', dbc * 255), ('CM', dcm * 255)):
        t = T[k]; data = t.data
        for lv in range(t.mips):
            bl = B.level_blocks(t, lv).copy(); im = dec(t, lv).astype(float); w, h = max(1, t.w >> lv), max(1, t.h >> lv); dl = pad(down(delta, w, h), *im.shape[:2]); new = im.copy()
            new[..., :3] += dl
            new = np.clip(new + .5, 0, 255).astype(np.uint8); ch = (np.abs(new.astype(int) - im.astype(int)).max(-1) > 0).reshape(bl.shape[0], 8, bl.shape[1], 8).any((1, 3))
            enc = B.astc_encode(new); bl[ch] = enc[ch]; data = B.put_level_blocks(data, t, lv, bl); err.append(float(np.abs(B.astc_decode(bl).astype(int) - new).mean()))
        out[k] = data
    return out, p, max(err)
ALL = ['CD/' + x for x in sorted(os.listdir(V + 'CD')) if x[:3] in ('412', '413', '414', '415', '416', '417', '418', '419', '420', '421', '422', '423', '428', '429')]
ALL += ['AC/' + x for x in sorted(os.listdir(V + 'AC')) if x[:3] in ('412', '413', '414', '415', '416', '417', '418', '419', '420', '421', '426', '427', '428', '429')]; assert len(ALL) == 44 + 14, ALL
path = lambda root, c: root + c + '/%s_%s.bfres.zst' % tuple(c.split('/'))
if __name__ == '__main__' and sys.argv[1:2] == ['preview']:
    rows = []; seen = set(); tint = np.array([[.85, .2, .2], [.2, .35, .9], [.95, .8, .3]])     # first red, second blue, third yellow
    for c in ALL:
        if c[:6] in seen: continue
        seen.add(c[:6]); _, _, T = texs(B.zread(path(V, c))); p, dbc, dcm = make(T); bc = dec(T['BC'], 0)[..., :3] / 255.; cm = dec(T['CM'], 0)[..., :3] / 255.
        f = lambda b, m: b * ((1 - m.sum(-1, keepdims=True)).clip(0, 1) + m @ tint)
        rows.append(np.concatenate([np.asarray(Image.fromarray((x.clip(0, 1) * 255).astype(np.uint8)).resize((400, 400))) for x in (f(bc, cm), f(bc + dbc, cm + dcm))], 1)); print(c, 'plates %.3f' % p.mean())
    Image.fromarray(np.concatenate([np.concatenate(rows[i:i + 2], 1) for i in range(0, len(rows), 2)], 0)).save(sys.argv[2])
elif __name__ == '__main__':
    done = {}
    for c in ALL:
        d = B.zread(path(V, c)); o, x, T = texs(d); key = (T['BC'].data, T['CM'].data, T['EM'].data); g = c[:6]
        if g not in done: done[g] = (key,) + build(T); print(g, 'plates %.3f' % done[g][2].mean(), 'worst mip error %.2f' % done[g][3], flush=True)
        k0, new, _, _ = done[g]; assert key == k0, c; ok = bytearray(d)
        for k in ('BC', 'CM'):
            assert x.count(T[k].data) == 1 and len(new[k]) == len(T[k].data); q = o + x.find(T[k].data); ok[q:q + len(new[k])] = new[k]
        assert len(ok) == len(d); B.zwrite(path(OUT, c), bytes(ok))
    print(len(ALL), 'models written')
