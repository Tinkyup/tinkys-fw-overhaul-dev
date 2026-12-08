"""Owner 2026-12-08: "the other 7 divine classes should follow cavalier - armor cloth secondary"; asked which parts: "Dark plates + cloth" (gold / bronze stays). CD_412-423, 428, 429 (44 models, read from the game update).
Colour mask (_CM): everything the game tints (red / green / blue = first / second / third colour) -> green (second colour); the dark, unsaturated, unlit areas not on red (armour_colour.py's rule for the Cavalier; specks and
shading lines dropped: an area must contain a 9x9 block and have median brightness < 0.4) join it. Base colour (_BC): those areas x1.6 + 0.25 (at most 0.8), so that the tint shows.
All mips; only ASTC blocks that change are re-encoded, every byte outside the two textures is the game's. The same textures are in every body variant, so they are made once per class and sex.
Dark areas already on green / blue are lifted too, as on the Cavalier. Also second colour: The Avatar's cream robes and grey parts, The Trident's red cloth (made grey first).
Always built from the game's files. Argument 'preview FILE': writes only a picture."""
import sys, os; sys.path.insert(0, '/home/claude/p1rec')
import numpy as np, bfresw as B
from PIL import Image, ImageFilter
V = '/mnt/user-data/uploads/131072/romfs/Character/CD/'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/'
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
def areas(m, L, top):   # areas of m that contain a 9x9 block and have median brightness < top
    core = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(9))) > 0; lab = comps(m); flat = np.argsort(lab, axis=None, kind='stable'); sl = lab.ravel()[flat]
    return np.isin(lab, [r for r in np.unique(lab[core]) if r and np.median(L.ravel()[flat[np.searchsorted(sl, r):np.searchsorted(sl, r, 'right')]]) < top])
def make(T):
    bc, cm, em = (dec(T[k], 0)[:T[k].h, :T[k].w].astype(float) / 255 for k in ('BC', 'CM', 'EM')); assert bc.shape == cm.shape == em.shape; c = bc[..., :3]; n = T['BC'].name[3:6]
    L = c @ [.299, .587, .114]; sat = c.max(-1) - c.min(-1); unlit = em[..., :3].max(-1) < .1; free = unlit & (cm[..., :3].max(-1) < .5)
    p = areas((L < .45) & (sat < .12) & (cm[..., 0] < .5) & unlit, L, .4); new = c.copy(); new[p] = np.maximum(np.minimum(c[p] * 1.6 + .25, .8), c[p])
    if n in (b'428', b'429'): m = free & ~p & (sat < .15) & (sat < .16 * c.max(-1)); f = lambda x, F, k: np.asarray(Image.fromarray(x.astype(np.uint8) * 255).filter(F(k))) > 0; p = p | areas(m & f(f(m | p, ImageFilter.MinFilter, 17), ImageFilter.MaxFilter, 23), L, 2)   # The Avatar: cream robes and grey parts the game does not tint
    if n in (b'422', b'423'):                                                                    # The Trident: red cloth, made grey so that the tint shows
        q = areas(free & (c[..., 0] > c[..., 1] * 1.9) & (c[..., 0] > .25), L, 2); new[q] = np.minimum(L[q] * 1.6 + .25, .8)[:, None]; p = p | q
    return p, new - c
def down(a, w, h): return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((w, h), Image.BOX)) for k in range(a.shape[-1])], -1)
def pad(a, H, W): return np.pad(a, ((0, H - a.shape[0]), (0, W - a.shape[1]), (0, 0)), 'edge')
def build(T):
    p, dbc = make(T); out = {}; err = []
    for k, delta in (('BC', dbc * 255), ('CM', p[..., None] * 255.)):
        t = T[k]; data = t.data
        for lv in range(t.mips):
            bl = B.level_blocks(t, lv).copy(); im = dec(t, lv).astype(float); w, h = max(1, t.w >> lv), max(1, t.h >> lv); dl = pad(down(delta, w, h), *im.shape[:2]); new = im.copy()
            if k == 'BC': new[..., :3] += dl
            else: new[..., 1] = im[..., :3].sum(-1) + dl[..., 0]; new[..., 0] = new[..., 2] = 0
            new = np.clip(new + .5, 0, 255).astype(np.uint8); ch = (np.abs(new.astype(int) - im.astype(int)).max(-1) > 0).reshape(bl.shape[0], 8, bl.shape[1], 8).any((1, 3))
            enc = B.astc_encode(new); bl[ch] = enc[ch]; data = B.put_level_blocks(data, t, lv, bl); err.append(float(np.abs(B.astc_decode(bl).astype(int) - new).mean()))
        out[k] = data
    return out, p, max(err)
ALL = sorted(x for x in os.listdir(V) if x[:3] in ('412', '413', '414', '415', '416', '417', '418', '419', '420', '421', '422', '423', '428', '429')); assert len(ALL) == 44, ALL
if __name__ == '__main__' and sys.argv[1:2] == ['preview']:
    rows = []
    for c in ALL:
        if c[3] != 'a': continue
        _, _, T = texs(B.zread(V + '%s/CD_%s.bfres.zst' % (c, c))); p, dbc = make(T); bc = dec(T['BC'], 0)[..., :3] / 255.; cm = dec(T['CM'], 0)[..., :3].sum(-1).clip(0, 255) / 255.; g = np.maximum(cm, p)[..., None]; col = np.array([.2, .35, .9])
        rows.append(np.concatenate([np.asarray(Image.fromarray((x.clip(0, 1) * 255).astype(np.uint8)).resize((400, 400))) for x in (bc, (bc + dbc) * (1 - g + g * col))], 1)); print(c, 'plates %.3f' % p.mean())
    n = len(rows) // 2; Image.fromarray(np.concatenate([np.concatenate(rows[i:i + 2], 1) for i in range(0, len(rows), 2)], 0)).save(sys.argv[2])
elif __name__ == '__main__':
    done = {}
    for c in ALL:
        d = B.zread(V + '%s/CD_%s.bfres.zst' % (c, c)); o, x, T = texs(d); key = (T['BC'].data, T['CM'].data, T['EM'].data)
        if c[:3] not in done: done[c[:3]] = (key,) + build(T); print(c[:3], 'plates %.3f' % done[c[:3]][2].mean(), 'worst mip error %.2f' % done[c[:3]][3], flush=True)
        k0, new, _, _ = done[c[:3]]; assert key == k0, c; e = d; ok = bytearray(d)
        for k in ('BC', 'CM'):
            assert x.count(T[k].data) == 1; q = o + x.find(T[k].data); e = e[:q] + new[k] + e[q + len(new[k]):]; ok[q:q + len(new[k])] = new[k]
        assert len(e) == len(d) and e == bytes(ok); B.zwrite(OUT + '%s/CD_%s.bfres.zst' % (c, c), e)
    print(len(ALL), 'models written')
