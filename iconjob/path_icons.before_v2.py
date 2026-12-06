"""Icons for the three new class growth paths (owner 2026-12-06: "Make sure they have proper icons").
The game's two path icons (Icon_Skill.arc IconSkill_SID_戦象兵の道 / 戦車兵の道, 40x40 BC7 sRGB, GOB height 1) are a cream
(~254,236,208) picture of the class's mount (elephant head / horse head) on brown diagonal stripes, rounded corners. The
game finds an ability's icon by IconSkill_<SID> when 表示アイコン is empty; the new path rows had no such texture (blank).
New pictures, same style: the background is rebuilt from both vanilla icons (median colour of the non-cream pixels along
each x-y diagonal, the stripe direction; alpha = the Charioteer icon's, whose figure does not touch the corners); the
figure is the outline of the class's own icon (Icon_Job.arc JID_<class>男 / 女, 32x32 RGBA) scaled to fit, filled with
the vanilla cream, soft edge. Encoded as BC7 mode 6 (one subset, 7-bit endpoints + p-bits, 4-bit indices; all four p-bit
pairs tried per block) in the same tiled layout; checked by decoding with bc7view.py (max channel error printed).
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
def figure(icon, keep=1, core_at=0.5):
    """cream picture of a vanilla skill icon (same style): mask by distance to the cream colour, then only the `keep`
    largest connected pieces (drops faint hearts / sparkles / stripe highlights)."""
    a = np.array(bc7view.decode_any(SK[icon]), float)
    dist = np.sqrt(((a[..., :3] - CREAM) ** 2).sum(-1)); m = np.clip(1 - (dist - 25) / 70, 0, 1) * (a[..., 3] / 255)
    core = m > core_at; lab = np.zeros(core.shape, int); n = 0
    for y in range(40):
        for x in range(40):
            if core[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n
                while st:
                    cy, cx = st.pop()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < 40 and 0 <= nx < 40 and core[ny, nx] and not lab[ny, nx]: lab[ny, nx] = n; st.append((ny, nx))
    def thick(k):   # thin streaks (light rays) are never part of the picture
        ys, xs = np.nonzero(lab == k); return min(np.ptp(ys), np.ptp(xs)) + 1 > 3
    sizes = sorted(((lab == k).sum(), k) for k in range(1, n + 1) if thick(k))[::-1]; ok = np.isin(lab, [k for _, k in sizes[:keep]])
    grow = ok.copy()   # include the soft rim next to the kept pieces
    grow[1:] |= ok[:-1]; grow[:-1] |= ok[1:]; grow[:, 1:] |= ok[:, :-1]; grow[:, :-1] |= ok[:, 1:]
    return m * grow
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
ICONS = {'IconSkill_SID_FW_神鸵兵の道': ('IconSkill_SID_再移動（駝）', 1, 0.5),   # Caladrius mount head (the （駝） icons)
         'IconSkill_SID_FW_舞者の道': ('IconSkill_SID_神舞', 1, 0.85),            # dancing figure (stricter: light rays apart)
         'IconSkill_SID_FW_鍛冶師の道': ('IconSkill_SID_業師', 4, 0.5)}           # hammer head + handle pieces (Makeshift)
def build():
    ref = SK['IconSkill_SID_戦象兵の道']; out = {}
    for name, (src, keep, core_at) in ICONS.items():
        img = compose(figure(src, keep, core_at)); data = encode(img, ref.size)
        back = np.array(bc7view.decode(data, 40, 40, 1), int); err = np.abs(back - img.astype(int)).max()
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
