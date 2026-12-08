"""Owner 2026-12-08 (screenshot of the Cavalier's mount): "there is still this unevenness in the glow". The glow lines of the divine classes' armour shimmer (noise); where the glow fades, the base colour texture shows, and it is
painted cyan there. This script: cyan pixels on or next to lit parts of the glow texture (_EM), found in the game's own files -> grey (brightest channel x1.25) in _BC and first colour in _CM, so the paint takes the unit's
first colour like the glow of the option folders. All mips, only changed ASTC blocks re-encoded, everything else in the files unchanged.
In place on the mod's files; run last, after divine_armor_colour.py, w_armor/armor_colour.py, cavalier_cloth_colour.py, cavalier_rider_colour.py. A model already done is skipped. AC_422a / 423b are added from the game update.
Argument 'preview FILE': writes only a picture (cyan pixels found, before | after with a gold first colour)."""
import sys, os; sys.path.insert(0, '/home/claude/p1rec')
import numpy as np, bfresw as B
from PIL import Image, ImageFilter
from divine_armor_colour import V, OUT, ALL, path, dec, fil, down, pad
CAV = ['CD/298', 'CD/298m', 'CD/426a', 'CD/426b', 'CD/426c', 'CD/426d', 'CD/427a', 'CD/427b']; MODELS = CAV + ALL + ['AC/422a', 'AC/423b']
def texs(d): _, o, n = B.bfres_bntx(d); x = d[o:o + n]; return o, x, {t.name[-2:].decode(): t for t in B.bntx_parse(x)['texs'] if t.name[-2:] in (b'BC', b'CM', b'EM')}
def bc1(t):   # mip 0 of a BC1 texture (the mount's _EM)
    _, _, W, H, bh = B.level_geom(t, 0, 4, 4); r = np.frombuffer(t.data, np.uint8)[t.rel[0]:]; a = B.addrs(W // 2, H, bh); b = np.stack([r[a + c] for c in range(16)], -1).reshape(H, W, 8)
    c = b[..., :4].copy().view('<u2').astype(int); ix = b[..., 4:].copy().view('<u4')[..., 0]; e = np.stack([(c >> 11) * 255 / 31, (c >> 5 & 63) * 255 / 63, (c & 31) * 255 / 31], -1); g = (c[..., 0] > c[..., 1])[..., None]
    p = np.stack([e[..., 0, :], e[..., 1, :], np.where(g, (2 * e[..., 0, :] + e[..., 1, :]) / 3, e.mean(-2)), np.where(g, (e[..., 0, :] + 2 * e[..., 1, :]) / 3, 0)], -2)
    return np.take_along_axis(p, np.stack([ix >> 2 * i & 3 for i in range(16)], -1).astype(int)[..., None], -2).reshape(H, W, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(H * 4, W * 4, 3)
def weight(T):   # share of cyan paint per pixel, from the game's textures; and the grey that replaces it
    b = dec(T['BC'], 0)[:T['BC'].h, :T['BC'].w, :3] / 255.; t = T['EM']; e = (bc1(t) if t.fmt == 0x1a06 else dec(t, 0)[:t.h, :t.w, :3]).astype(np.uint8)
    lit = np.asarray(Image.fromarray(e).resize(b.shape[1::-1], Image.BOX)).max(-1) > 40
    k = lambda n: 2 * round(n * b.shape[0] / 4096) + 1; cy = np.minimum(b[..., 1], b[..., 2]) - b[..., 0]; near = fil(lit, ImageFilter.MaxFilter, k(16))
    w = ((cy - .03) / .1).clip(0, 1) * (near | (fil(lit, ImageFilter.MaxFilter, k(96)) & fil(fil(cy > .2, ImageFilter.MaxFilter, 3), ImageFilter.MaxFilter, 3) & (cy > .08)))     # faint cyan beside the glow, clear cyan (the painted rim) further out
    full = fil(fil(w > .5, ImageFilter.MaxFilter, k(14)), ImageFilter.MinFilter, k(14)) & fil(w > .5, ImageFilter.MaxFilter, 3 if b.shape[0] < 1024 else k(14))   # close the white / purple specks of the paint
    return np.where(full, 1., w), np.minimum(b.max(-1) * 1.25, 1)
def change(w, grey, T):   # (BC change, CM change), mip 0
    bc, cm = (dec(T[k], 0)[:T[k].h, :T[k].w, :3] / 255. for k in ('BC', 'CM')); assert bc.shape == cm.shape; w = w[..., None]
    return bc, cm, w * (grey[..., None] - bc), w * (np.array([1., 0, 0]) - cm)
def build(T, dbc, dcm):
    out = {}; err = []
    for k, delta in (('BC', dbc * 255), ('CM', dcm * 255)):
        t = T[k]; data = t.data
        for lv in range(t.mips):
            bl = B.level_blocks(t, lv).copy(); im = dec(t, lv).astype(float); new = im.copy(); new[..., :3] += pad(down(delta, max(1, t.w >> lv), max(1, t.h >> lv)), *im.shape[:2])
            new = np.clip(new + .5, 0, 255).astype(np.uint8); ch = (np.abs(new.astype(int) - im.astype(int)).max(-1) > 1).reshape(bl.shape[0], 8, bl.shape[1], 8).any((1, 3))
            if ch.any(): enc = B.astc_encode(new); bl[ch] = enc[ch]; data = B.put_level_blocks(data, t, lv, bl)
            if lv == 0: err.append(float(np.abs(B.astc_decode(bl).astype(int) - new).mean()))
        out[k] = data
    return out, max(err)
if __name__ == '__main__':
    prev = sys.argv[2] if sys.argv[1:2] == ['preview'] else None; done = {}; rows = []; n = 0
    for c in MODELS:
        src = path(OUT, c) if os.path.exists(path(OUT, c)) else path(V, c); d = B.zread(src); o, x, T = texs(d); _, _, G = texs(B.zread(path(V, c))); key = (T['BC'].data, T['CM'].data, G['BC'].data, G['EM'].data)
        hit = next((v for k, v in done.items() if k == key), None)
        if hit is None:
            w, grey = weight(G); bc, cm, dbc, dcm = change(w, grey, T); core = w > .99
            if not core.any(): print(c, 'no cyan paint'); done[key] = False; continue
            if np.median(cm[core][:, 0]) > .9: print(c, 'already done'); done[key] = False; continue
            if prev:
                tint = np.array([[1, .66, .07], [.75, .75, .8], [.5, .5, .55]]); f = lambda b, m: b * ((1 - m.sum(-1, keepdims=True)).clip(0, 1) + m @ tint)
                rows.append(np.concatenate([np.asarray(Image.fromarray((q.clip(0, 1) * 255).astype(np.uint8)).resize((500, 500), Image.BOX)) for q in (np.repeat(w[..., None], 3, -1), f(bc, cm), f(bc + dbc, cm + dcm))], 1)); print(c, 'paint %.4f' % w.mean()); done[key] = False; continue
            hit = done[key] = build(T, dbc, dcm); print(c, 'paint %.4f' % w.mean(), 'error %.2f' % hit[1], flush=True)
        if not hit: continue
        ok = bytearray(d)
        for k in ('BC', 'CM'):
            assert x.count(T[k].data) == 1 and len(hit[0][k]) == len(T[k].data); q = o + x.find(T[k].data); ok[q:q + len(hit[0][k])] = hit[0][k]
        assert len(ok) == len(d); os.makedirs(os.path.dirname(path(OUT, c)), exist_ok=True); B.zwrite(path(OUT, c), bytes(ok)); n += 1
    if prev: rows and Image.fromarray(np.concatenate(rows, 0)).save(prev)
    else: print(n, 'models written of', len(MODELS))
