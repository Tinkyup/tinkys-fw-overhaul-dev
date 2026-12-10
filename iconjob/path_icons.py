"""Icons for the three new class growth paths (owner 2026-12-06: "Make sure they have proper icons").
The game's two path icons (Icon_Skill.arc IconSkill_SID_戦象兵の道 / 戦車兵の道, 40x40 BC7 sRGB, GOB height 1) are a cream
(~254,236,208) picture of the class's mount (elephant head / horse head) on brown diagonal stripes, rounded corners. The
game finds an ability's icon by IconSkill_<SID> when 表示アイコン is empty; the new path rows had no such texture (blank).
New pictures, same style: the background is rebuilt from both vanilla icons (median colour of the non-cream pixels along
each x-y diagonal, the stripe direction; alpha = the Charioteer icon's, whose figure does not touch the corners); the
figure is cut from a vanilla icon of the same cream-on-stripes style (figure(): pieces chosen by seed points, background
art cut, source anti-aliased coverage on a 1-pixel rim), its silhouette smoothed (smooth(): 4x supersample, blur,
smoothstep, area average) and the source's inner lines kept (owner 2026-12-06: dancer missing head and sparkles; icons
"not as smooth as the two existing ones"; v1 = path_icons.before_v2.py). Encoded as BC7 mode 6 (one subset, 7-bit endpoints + p-bits, 4-bit indices; all four p-bit
pairs tried per block, endpoints refit by least squares) in the same tiled layout; checked by decoding with bc7view.py (max channel error printed).
Writes previews (PNG) only; add_path_icons.py puts them into the archive."""
import sys, struct, numpy as np
sys.path[:0] = ['/home/claude', '/home/claude/iconjob']
from bntxmerge import unsarc, textures
import bc7view
U = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/'
def load(arc):
    d, doff, s, e = unsarc(U + arc + '.arc.zst'); x = bytes(d[doff + s:doff + e])
    return {t.name.decode(): t for t in textures(x)}
SK = load('Icon_Skill')
EL = np.array(bc7view.decode_any(SK['IconSkill_SID_戦象兵の道']), float)
CH = np.array(bc7view.decode_any(SK['IconSkill_SID_戦車兵の道']), float)
CREAM = np.array([254, 236, 208], float)
def background():
    H = W = 40; yy, xx = np.mgrid[0:H, 0:W]; k = xx - yy
    vals = {}
    for im in (EL, CH):
        lum = im[..., :3].mean(-1); bg = (lum < 215) & (im[..., 3] > 200)
        for q in np.unique(k):
            m = bg & (k == q)
            if m.any(): vals.setdefault(q, []).append(im[m][:, :3])
    med = {q: np.median(np.concatenate(v), 0) for q, v in vals.items()}
    qs = sorted(med); out = np.zeros((H, W, 4))
    for y in range(H):
        for x in range(W):
            q = x - y
            if q not in med: q = min(qs, key=lambda z: abs(z - q))
            out[y, x, :3] = med[q]
    out[..., 3] = CH[..., 3]
    return out
def coverage(a, bg, grey_cut=True):
    """source cream coverage 0..1: projection of each pixel on the line from the local background colour to the cream
    (keeps the source's anti-aliased rim); pale grey light-ray pixels (bright but not warm) count 0."""
    rgb = a[..., :3]; d = CREAM - bg
    t = np.clip(((rgb - bg) * d).sum(-1) / np.maximum((d * d).sum(-1), 1), 0, 1)
    warm = rgb[..., 0] - rgb[..., 2]; lum = rgb.mean(-1)
    if grey_cut: t[(lum > 170) & (warm < 32)] = 0
    return t * (a[..., 3] / 255)
def local_bg(a):
    """per x-y diagonal (stripe direction) median of the clearly non-cream pixels"""
    rgb = a[..., :3]; yy, xx = np.mgrid[0:40, 0:40]; k = xx - yy
    bgm = (np.sqrt(((rgb - CREAM) ** 2).sum(-1)) > 90) & (a[..., 3] > 200); bg = np.zeros_like(rgb)
    for q in np.unique(k):
        m = bgm & (k == q); bg[k == q] = np.median(rgb[m] if m.any() else rgb[bgm], 0)
    return bg
FIG_THIN = {}
def er_all(k):
    e = k.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): e &= np.roll(np.roll(k, dy, 0), dx, 1)
    d = e.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d   # opening: the thick parts
def figure(icon, seeds, cut=None, exact=False, streaks=None):
    """cream picture of a vanilla skill icon (same style): core = pure cream pixels (distance < 40); 8-connected pieces
    holding one of the `seeds` (y, x) are kept; `cut(y, x)` removes background art that touches the figure; the kept
    pieces plus a 1-pixel rim take the source coverage (soft anti-aliased edge)."""
    a = np.array(bc7view.decode_any(SK[icon]), float); t = coverage(a, local_bg(a), not exact)
    yy, xx = np.mgrid[0:40, 0:40]
    if cut is not None: t[cut(yy, xx)] = 0
    core = (np.sqrt(((a[..., :3] - CREAM) ** 2).sum(-1)) < 40) & (t > 0); keep = np.zeros(core.shape, bool)
    if exact:   # clean anti-aliased source: pieces grown through coverage >= 0.35 (keeps fading streak tails), source values
        core = (t >= 0.35) | ((t >= 0.2) & (yy >= 26) & (xx <= 22))   # lower-left corner: the fanned effect rays too
    thin = np.zeros(core.shape, bool)   # pieces that vanish under a 3x3 erosion (1-2 px streaks): not smoothed
    for sy, sx in seeds:
        assert core[sy, sx], (icon, sy, sx); st = [(sy, sx)]; pc = np.zeros(core.shape, bool); pc[sy, sx] = True
        while st:
            cy, cx = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < 40 and 0 <= nx < 40 and core[ny, nx] and not pc[ny, nx]: pc[ny, nx] = True; st.append((ny, nx))
        er = pc.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): er &= np.roll(np.roll(pc, dy, 0), dx, 1)
        keep |= pc
        if not er.any(): thin |= pc
    thin_rim = thin.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): thin_rim |= np.roll(np.roll(thin, dy, 0), dx, 1)
    rim = keep.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            rim |= np.roll(np.roll(keep, dy, 0), dx, 1)
    rim &= ~(core & ~keep)          # pixels of dropped pieces stay out
    if exact:
        m = np.clip(t * rim, 0, 1)
        if streaks is not None: m = np.where(streaks(yy, xx), t, m)   # effect streaks: the source's coverage unchanged
        FIG_THIN[icon] = m; return m, np.ones_like(m)
    m = np.clip(np.where(keep, np.maximum(t, 0.9), t) * rim, 0, 1)
    inner = keep.copy()             # pixels whose 8 neighbours are all figure: the source's own inner lines are kept
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            inner &= np.roll(np.roll(keep | (rim & (t > 0.2)), dy, 0), dx, 1)
    FIG_THIN[icon] = m * thin_rim
    return m, np.where(inner | (rim & ~keep & (t > 0.2) & np.roll(keep, 1, 0) & np.roll(keep, -1, 0)), np.maximum(t, 0.35), 1.0)
def smooth(m, k=4, sigma=1.6):
    """smoother silhouette: upsample k x (bilinear), Gaussian blur (sigma in fine pixels), smoothstep around 0.5,
    area-average back to 40 x 40 -> rounded, anti-aliased edges instead of pixel steps."""
    H, W = m.shape; ys = (np.arange(H * k) + 0.5) / k - 0.5; xs = (np.arange(W * k) + 0.5) / k - 0.5
    def lerp(a, c, axis):
        i0 = np.clip(np.floor(c).astype(int), 0, a.shape[axis] - 1); i1 = np.clip(i0 + 1, 0, a.shape[axis] - 1)
        w = np.clip(c - np.floor(c), 0, 1); w = w[:, None] if axis == 0 else w[None, :]
        return np.take(a, i0, axis) * (1 - w) + np.take(a, i1, axis) * w
    u = lerp(lerp(m, ys, 0), xs, 1)
    r = int(3 * sigma); g = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); g /= g.sum()
    pad = np.pad(u, r, mode='edge')
    u = np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), 0, pad); u = np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), 1, u)
    u = np.clip((u - 0.35) / 0.3, 0, 1); u = u * u * (3 - 2 * u)
    return u.reshape(H, k, W, k).mean((1, 3))
def compose(mask):
    img = BG.copy(); m = mask[..., None]
    img[..., :3] = img[..., :3] * (1 - m) + CREAM * m
    return np.clip(np.round(img), 0, 255).astype(np.uint8)
# ---- BC7 mode 6 encoder
def enc_block(px):   # px: 16x4 uint8
    p = px.astype(float); mean = p.mean(0); c = p - mean
    if np.allclose(c, 0): axis = np.array([1, 1, 1, 1.0]) / 2
    else:
        _, _, vt = np.linalg.svd(c, full_matrices=False); axis = vt[0]
    t = c @ axis; lo, hi = mean + axis * t.min(), mean + axis * t.max()
    best = None
    for p0 in (0, 1):
        for p1 in (0, 1):
            e0 = np.clip(np.round((lo - p0) / 2), 0, 127).astype(int); e1 = np.clip(np.round((hi - p1) / 2), 0, 127).astype(int)
            v0 = e0 * 2 + p0; v1 = e1 * 2 + p1
            pal = np.array([((64 - w) * v0 + w * v1 + 32) >> 6 for w in bc7view.W[4]], float)
            d = ((p[:, None, :] - pal[None]) ** 2).sum(-1); idx = d.argmin(1); err = d.min(1).sum()
            if best is None or err < best[0]: best = (err, e0, e1, p0, p1, idx)
    for _ in range(4):   # refit endpoints to the chosen indices (least squares), keep if better
        w = np.array([bc7view.W[4][i] for i in best[5]], float) / 64; A = np.stack([1 - w, w], 1)
        sol = np.linalg.lstsq(A, p, rcond=None)[0]; improved = False
        for p0 in (0, 1):
            for p1 in (0, 1):
                e0 = np.clip(np.round((sol[0] - p0) / 2), 0, 127).astype(int); e1 = np.clip(np.round((sol[1] - p1) / 2), 0, 127).astype(int)
                v0 = e0 * 2 + p0; v1 = e1 * 2 + p1
                pal = np.array([((64 - w_) * v0 + w_ * v1 + 32) >> 6 for w_ in bc7view.W[4]], float)
                d = ((p[:, None, :] - pal[None]) ** 2).sum(-1); idx = d.argmin(1); err = d.min(1).sum()
                if err < best[0]: best = (err, e0, e1, p0, p1, idx); improved = True
        if not improved: break
    _, e0, e1, p0, p1, idx = best
    if idx[0] >= 8: e0, e1, p0, p1, idx = e1, e0, p1, p0, 15 - idx
    v = 1 << 6; pos = 7
    def put(val, n):
        nonlocal v, pos; v |= (int(val) & ((1 << n) - 1)) << pos; pos += n
    for ch in range(4): put(e0[ch], 7); put(e1[ch], 7)
    put(p0, 1); put(p1, 1)
    for i in range(16): put(idx[i], 3 if i == 0 else 4)
    assert pos == 128
    return v.to_bytes(16, 'little')
def encode(img, size):
    out = bytearray(size); H, W = img.shape[:2]
    for by in range(H // 4):
        for bx in range(W // 4):
            px = img[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4].reshape(16, 4)
            a = bc7view.gob_addr(bx * 16, by, W // 4 * 16, 1); out[a:a + 16] = enc_block(px)
    return bytes(out)
BG = background()
ICONS = {   # (source icon, seed points (y, x) of the pieces to keep, cut)
    'IconSkill_SID_FW_神鸵兵の道': ('IconSkill_SID_再移動（駝）', [(20, 15)], None),                  # Caladrius mount head
    'IconSkill_SID_FW_舞者の道': ('IconSkill_SID_神舞', [(30, 20), (16, 22), (12, 6), (27, 2), (24, 35), (34, 8)],
                                  lambda y, x: (y <= 1) | ((y <= 12) & (x >= 10))),                 # dancer, head, sparkles; light arch cut
    'IconSkill_SID_FW_鍛冶師の道': ('IconSkill_SID_業師', [(10, 20), (21, 25), (30, 30), (16, 2), (30, 17), (37, 15), (38, 35)], None, True,
                                    lambda y, x: ((y >= 22) & (x <= 22) & (x + y >= 40)) | ((x <= 5) & (y >= 12)))}
    # hammer head + handle + fist, and the source's effect streaks (left vertical, lower-left diagonals, by the fist)
def dancer():
    """v3 (owner 2026-12-09: "dancer's path still looks kind of low res or pixelated"): the dancer is drawn as vectors (8x supersampled,
    redesign.py's drawer) in the source's pose instead of being cut from the 40 x 40 IconSkill_SID_神舞: head, raised arm, flared skirt,
    three four-point sparkles."""
    import redesign as R
    B = lambda *q: [tuple(v) for v in R.bez(*q, n=24)]
    m = R.circle(21.2, 12.6, 4.1)                                                             # head, tilted toward the raised arm
    m |= R.line([(21.8, 16.0), (22.4, 19.2)], 3.2)                                            # neck
    m |= R.poly(B((17.6, 19.6), (21.0, 18.6), (25.4, 18.8), (27.6, 20.0)) + B((27.6, 20.0), (26.6, 24.0), (25.8, 27.0), (25.2, 29.8))
                + [(20.4, 29.8)] + B((20.4, 29.8), (19.6, 26.6), (18.6, 23.4), (17.6, 19.6)))  # torso, waist curve
    m |= R.tline(B((18.4, 20.8), (12.0, 18.6), (9.6, 10.6), (15.4, 5.6)), 4.0, 2.6)           # arm arched over the head
    m |= R.circle(16.2, 5.2, 1.9)
    m |= R.tline(B((26.8, 21.0), (31.0, 19.0), (34.4, 19.6), (37.0, 16.4)), 3.8, 2.4)         # other arm reaching out, wrist lifted
    m |= R.circle(37.4, 15.8, 1.7)
    hem = B((36.6, 38.0), (31.0, 34.2), (24.0, 41.6), (15.6, 37.4))                          # swirling skirt, hem flicked up on the right
    m |= R.poly([(20.6, 28.6), (25.2, 28.6)] + B((25.2, 28.6), (29.4, 31.0), (33.6, 34.0), (36.6, 38.0)) + hem[1:]
                + B((15.6, 37.4), (17.6, 34.2), (19.0, 31.4), (20.6, 28.6))[1:])
    m |= R.tline(B((19.0, 35.0), (16.0, 37.6), (12.4, 38.4), (8.6, 37.4)), 3.0, 2.0)          # leg kicked back
    m |= R.star4(6.4, 25.2, 4.6, 0.3) | R.star4(33.8, 7.4, 3.8, 0.3) | R.star4(5.6, 9.6, 3.0, 0.3)
    return R.down(m)
VECTOR = {'IconSkill_SID_FW_舞者の道': dancer}
def ornius_neck():
    """(owner 2026-12-09: "ornius neck looks cut off which doesnt match the horse"): the cut neck is continued down to the icon's
    bottom edge, widening to the right like the Charioteer horse's neck (vector, 8x supersampled)."""
    import redesign as R
    B = lambda *q: [tuple(v) for v in R.bez(*q, n=24)]
    return R.down(R.poly([(17.4, 30.0)] + B((25.4, 26.2), (27.4, 31.0), (30.4, 36.4), (33.4, 40.6)) + [(15.8, 40.6)] + B((15.8, 40.6), (16.2, 36.0), (16.8, 33.0), (17.4, 30.0))[1:]))
EXTRA = {'IconSkill_SID_FW_神鸵兵の道': ornius_neck}
def build():
    ref = SK['IconSkill_SID_戦象兵の道']; out = {}
    for name, (src, seeds, cut, *ex) in ICONS.items():
        if name in VECTOR: img = compose(VECTOR[name]())
        else:
            m, detail = figure(src, seeds, cut, bool(ex and ex[0]), ex[1] if len(ex) > 1 else None); cov = np.maximum(np.minimum(smooth(m), detail), FIG_THIN[src])
            if name in EXTRA: cov = np.maximum(cov, EXTRA[name]())
            img = compose(cov)
        data = encode(img, ref.size)
        back = np.array(bc7view.decode(data, 40, 40, 1), int); err = (np.abs(back - img.astype(int)).max(), round(float(np.abs(back - img.astype(int)).mean()), 2))
        out[name] = (data, img, back, err)
    return out
if __name__ == '__main__':
    res = build(); pv = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/deliver195/path icons preview.png'
    row = [EL.astype(np.uint8), CH.astype(np.uint8)] + [r[2].astype(np.uint8) for r in res.values()]
    canvas = [[(40, 40, 48, 255)] * (44 * len(row)) for _ in range(40)]
    for k, im in enumerate(row):
        for y in range(40):
            for x in range(40):
                p = im[y, x]; a = p[3] / 255; canvas[y][k * 44 + x] = tuple(int(p[c] * a + 40 * (1 - a)) for c in range(3)) + (255,)
    bc7view.png(pv, canvas, 4)
    for n, r in res.items(): print(n, 'max decode error', r[3])
    print('preview', pv)
