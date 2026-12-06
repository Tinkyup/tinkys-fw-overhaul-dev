"""Batch b4 of the borrowed-icon redesign (same method and toolkit as the approved pilot, redesign.py): each design keeps the
source icon's background / frame (picture removed by clean_bg, or clean2 below when the source needs a horizontal refill or a
second colour removed) and draws one new symbol in the source's own symbol colour."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *

# ---------------- local helpers (b4 only)
def clean2(a, sym, key, thr=60, grow=2, extra=(), box=None):
    """clean_bg with a 'horiz' key (horizontal streaks) and extra colours to remove: extra = [(rgb, thr), ...], optionally
    only inside box = (x0, y0, x1, y1)."""
    rgb = a[..., :3]; m = np.sqrt(((rgb - sym) ** 2).sum(-1)) < thr
    lum = rgb.mean(-1); m |= lum > np.percentile(lum[a[..., 3] > 200], 97) - 5
    yy, xx = np.mgrid[0:N, 0:N] + 0.5
    inb = np.ones((N, N), bool) if box is None else (xx >= box[0]) & (xx < box[2]) & (yy >= box[1]) & (yy < box[3])
    for col, t in extra: m |= (np.sqrt(((rgb - col) ** 2).sum(-1)) < t) & inb
    for _ in range(grow):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    cx = cy = N / 2
    K = {'diag': np.round(xx - yy), 'adiag': np.round(xx + yy), 'vert': np.round(xx), 'horiz': np.round(yy),
         'radial': np.round(np.degrees(np.arctan2(yy - cy, xx - cx)) / 6), 'ring': np.round(np.hypot(xx - cx, yy - cy) * 1.5)}[key]
    out = a.copy(); ok = ~m & (a[..., 3] > 200)
    for y in range(N):
        for x in range(N):
            if not m[y, x]: continue
            same = ok & (K == K[y, x])
            if same.sum() >= 2:
                ys, xs = np.nonzero(same); d = np.hypot(ys - y, xs - x); w = 1 / (d + 1) ** 2
                out[y, x, :3] = (rgb[ys, xs] * w[:, None]).sum(0) / w.sum()
            else:
                ys, xs = np.nonzero(ok); d = np.hypot(ys - y, xs - x); i = np.argsort(d)[:6]; out[y, x, :3] = rgb[ys[i], xs[i]].mean(0)
    for _ in range(2):
        p = np.pad(out[..., :3], ((1, 1), (1, 1), (0, 0)), mode='edge'); s = sum(p[dy:dy + N, dx:dx + N] for dy in range(3) for dx in range(3)) / 9
        out[..., :3] = np.where(m[..., None], s, out[..., :3])
    return out
def cut(img, base, cov):     # punch the cleaned background back through the symbol (holes, detail lines)
    c = np.clip(cov, 0, 1)[..., None]; img[..., :3] = img[..., :3] * (1 - c) + base[..., :3] * c; return img
def ell(cx, cy, rx, ry, deg=0):
    a = np.radians(deg); dx, dy = GX - cx, GY - cy; u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a)
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1
def ellpts(cx, cy, rx, ry, deg=0, t0=0, t1=360, n=120):
    t = np.radians(np.linspace(t0, t1, n)); p = np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1); return rot(p, cx, cy, -deg)
def rrect(x0, y0, x1, y1, r):
    return poly([(x0 + r, y0), (x1 - r, y0), (x1 - r, y1), (x0 + r, y1)]) | poly([(x0, y0 + r), (x1, y0 + r), (x1, y1 - r), (x0, y1 - r)]) \
        | circle(x0 + r, y0 + r, r) | circle(x1 - r, y0 + r, r) | circle(x0 + r, y1 - r, r) | circle(x1 - r, y1 - r, r)
def heart(cx, cy, s):
    t = np.linspace(0, 2 * np.pi, 120)
    return poly(np.stack([cx + s * np.sin(t) ** 3, cy - s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1))
def star5(cx, cy, r, k=0.45, deg=0):
    pts = [(cx + (r if i % 2 == 0 else r * k) * np.sin(np.radians(36 * i + deg)), cy - (r if i % 2 == 0 else r * k) * np.cos(np.radians(36 * i + deg))) for i in range(10)]
    return poly(pts)
def dil(m, px):
    for _ in range(int(px * SS)):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def streak(p0, p1, w0, w1, n=16):   # long tapered motion stroke (base-game style), thin at p0, w1 at p1
    return tline(np.linspace(p0, p1, n), w0, w1)
def shade(img, cov, a=0.3, col=(120, 70, 60)):   # soft shading on part of the figure
    return paint(img, cov, col, a)
def status(srcname, F, det=None, pad=2.0):   # map status style (as d_puppet_strings): coloured fill, dark outline, no background
    a = src(srcname); img = np.zeros_like(a)
    fill = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) > 120)][:, :3], 0); dark = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) < 60)][:, :3], 0)
    img[..., 3] = down(dil(F, pad)) * 255; img[..., :3] = dark; img = paint(img, down(F), fill)
    if det is not None: img = paint(img, down(det & F), dark)
    return img

# ---------------- designs
def d_winged_boot():        # Nimble Avo: Avo up -> winged riding boot darting forward with long motion streaks (blue)
    base = clean2(src('IconSkill_SID_格闘回避＋１０'), CREAM, 'diag', thr=70, grow=3); img = base.copy()
    boot = poly(np.concatenate([[(16, 2), (27, 2)], [(27, 24)], bez((27, 24), (33, 25), (38.5, 27.5), (38.5, 32)), [(38.5, 36), (12, 36)],
                                bez((12, 36), (12, 31), (14.5, 27), (16, 21))]))
    wing = np.zeros(GX.shape, bool); fl = np.zeros(GX.shape, bool)
    for i, (L, y) in enumerate(((13, 6), (11.5, 11), (9.5, 16), (7, 21))):
        f = bez((17, y + 2.5), (17 - L * 0.5, y - 1), (17 - L, y - 2)); wing |= tline(f, 4.0, 1.8)
    cuff = line([(15.5, 7.5), (27.5, 7.5)], 1.2) | line([(15.5, 9.5), (27.5, 9.5)], 0.8); sole = line([(11.5, 32.5), (39, 32.5)], 1.2)
    lace = line([(26, 25), (30, 27.5)], 0.9) | line([(25, 27.5), (29, 30)], 0.9) | line(bez((21, 12), (20, 20), (18, 29)), 0.9)
    sp = streak((0, 28), (10, 28), 0.5, 2.4) | streak((1, 33), (10.5, 33), 0.5, 2.0) | streak((0, 38.5), (14, 38.5), 0.5, 2.0)
    img = paint(img, down(boot | wing | sp), CREAM); img = cut(img, base, down((cuff | sole | lace) & boot) * 0.85)
    img = shade(img, down(boot & poly([(24, 0), (40, 0), (40, 40), (24, 40)])), 0.15, (40, 80, 110))
    return img

def d_bulwark_tower():      # Bulwark (Castle Knight, HP+5 Def+3) -> stone castle tower with battlements, cropped at the base (dark red)
    base = clean_bg(src('IconSkill_SID_猛盾'), CREAM, 'diag'); img = base.copy()
    T = poly([(10.5, 16), (29.5, 16), (31.5, 41), (8.5, 41)]) | poly([(7, 10.5), (33, 10.5), (33, 16.5), (7, 16.5)])
    for x0 in (7, 16.5, 26): T |= poly([(x0, 2.5), (x0 + 7, 2.5), (x0 + 7, 11), (x0, 11)])
    door = poly(np.concatenate([[(15.5, 41)], bez((15.5, 31), (16, 25.5), (24, 25.5), (24.5, 31)), [(24.5, 41)]]))
    slit = line([(20, 18), (20, 21.5)], 2.0)
    stones = line([(7.5, 14.5), (32.5, 14.5)], 1.0)
    for y, off in ((23, 0), (29.5, 4)):
        stones |= line([(10, y), (30.5, y)], 0.9)
        for x in (12 + off, 20 + off, 28 + off):
            if 10 < x < 31: stones |= line([(x, y), (x, y + 6.5 if y < 29 else y + 6)], 0.9)
    stones |= line([(10, 36), (16, 36)], 0.9) | line([(24, 36), (31, 36)], 0.9)
    img = paint(img, down(T), CREAM); img = cut(img, base, down(((door | slit) & T)) ); img = cut(img, base, down(stones & T & ~dil(door, 0.8)) * 0.6)
    img = shade(img, down(T & poly([(24, 0), (40, 0), (40, 41), (24, 41)])), 0.25, (120, 50, 50))
    img = paint(img, down(star4(36, 5, 4, 0.2)), CREAM)
    return img

def d_skyward_grace():      # Skyward Grace (Celestial Trooper: Spd/Res/Avo) -> one rising wing and a star (orange)
    a = src('IconSkill_SID_飛行再移動')
    base = clean2(a, CREAM, 'diag', thr=70, grow=2, extra=[((0x85, 0x33, 0x01), 55), ((0x8d, 0x40, 0x0f), 40)], box=(16, 0, 40, 18)); img = base.copy()
    Rt = (31, 34)
    cov = poly(np.concatenate([bez(Rt, (29, 18), (19, 7), (5, 4)), bez((5, 4), (12, 14), (17, 23), (25, 31)), [Rt]]))
    W = cov.copy()
    tips = [(4, 10), (6, 17), (9.5, 23.5), (14.5, 29), (21, 33.5)]
    for i, t in enumerate(tips):
        st = (25 - i * 0.3, 18 + i * 3.6); mid = ((st[0] + t[0]) / 2 + 1, (st[1] + t[1]) / 2 - 2.5)
        W |= tline(bez(Rt if i == 4 else st, mid, t), 5.0, 2.2)
    sep = np.zeros(GX.shape, bool)
    for i, t in enumerate(tips[:-1]):
        st = (25 - i * 0.3, 18 + i * 3.6); mid = ((st[0] + t[0]) / 2 + 1, (st[1] + t[1]) / 2 - 2.5)
        sep |= line(bez(st, mid, t)[8:], 0.9)
    sp = star4(32, 10, 7.5, 0.18) | star4(36, 23, 3.0, 0.25)
    img = paint(img, down(W | sp), CREAM); img = cut(img, base, down(sep & W) * 0.7)
    img = shade(img, down(W & poly([(0, 18), (40, 18), (40, 40), (0, 40)])), 0.2, (130, 60, 20))
    return img

def d_trident_aegis():      # Trident's Aegis (Def+3 Res+3) -> shield bearing a trident (teal)
    base = clean_bg(src('IconSkill_SID_防御陣形'), CREAM, 'ring', thr=70); img = base.copy()
    sh = poly(np.concatenate([[(5, 6)], bez((5, 6), (12, 7.5), (16, 5), (20, 3)), bez((20, 3), (24, 5), (28, 7.5), (35, 6)),
                              bez((35, 6), (36, 22), (30, 31), (20, 37.5)), bez((20, 37.5), (10, 31), (4, 22), (5, 6))]))
    tr = line([(20, 15), (20, 33)], 2.6) | line(bez((13.5, 10), (13.5, 17), (20, 17.5)), 2.3) | line(bez((26.5, 10), (26.5, 17), (20, 17.5)), 2.3) \
        | line([(20, 10), (20, 17)], 2.3)
    tr |= poly([(20, 6), (22.8, 12), (17.2, 12)]) | poly([(13.5, 6.5), (16, 12), (11, 12)]) | poly([(26.5, 6.5), (29, 12), (24, 12)])
    inner = line(np.concatenate([bez((8, 9), (14, 9.5), (17, 7.5), (20, 6)), bez((20, 6), (23, 7.5), (26, 9.5), (32, 9)), bez((32, 9), (32.5, 22), (28, 29), (20, 34.5)), bez((20, 34.5), (12, 29), (7.5, 22), (8, 9))]), 1.0)
    img = paint(img, down(sh), CREAM); img = cut(img, base, down(tr & sh)); img = cut(img, base, down(inner & ~dil(tr, 0.8)) * 0.6)
    img = shade(img, down(sh & poly([(20, 0), (40, 0), (40, 40), (20, 40)])), 0.22, (40, 90, 100))
    return img

def d_curse_spool():        # Curse Weaver (Ovate: Mag+2 Hit+10) -> spool of thread pierced by a needle, small hex sparkle (dark radial)
    base = clean_bg(src('IconSkill_SID_技の呪縛'), CREAM, 'radial', thr=70); img = base.copy()
    sp_ = rrect(4, 6, 29, 11, 1.8) | rrect(4, 29, 29, 34, 1.8) | poly([(9, 10.5), (24, 10.5), (24, 29.5), (9, 29.5)])
    wraps = np.zeros(GX.shape, bool)
    for y in (15, 19, 23, 27): wraps |= line([(9.5, y), (23.5, y - 2)], 1.0)
    needle = tline([(35, 3.5), (5, 33.5)], 2.8, 1.0); eye_ = ell(32.4, 6.1, 1.7, 0.6, -45)
    gap = line([(35, 3.5), (5, 33.5)], 5.0)
    thread = line(bez((32.4, 6.1), (38, 11), (35, 17), (32, 21)), 1.6)
    hexs = poly([(33 + (6.6 if k % 2 == 0 else 1.7) * np.cos(np.radians(30 * k - 90)), 31.5 + (6.6 if k % 2 == 0 else 1.7) * np.sin(np.radians(30 * k - 90))) for k in range(12)])
    img = paint(img, glow(down(hexs), 1.3), (40, 10, 20), 0.7)
    img = paint(img, down(sp_ & ~gap), CREAM); img = cut(img, base, down(wraps & sp_ & ~gap) * 0.8)
    img = paint(img, down(needle | thread | hexs), CREAM); img = cut(img, base, down(eye_))
    return img

def d_arcane_saddle():      # Arcane Saddle (High Savant, mounted: Mag+2 Dex+2) -> riding saddle in side view under a magic sparkle (dark red)
    base = clean_bg(src('IconSkill_SID_入れ知恵'), CREAM, 'diag'); img = base.copy()
    seat = poly(np.concatenate([[(3.5, 7)], bez((3.5, 7), (8, 9), (10, 18), (17, 19.5)), bez((17, 19.5), (23, 20.5), (26, 16), (27.5, 11)),
                                [(27, 7.5), (32.5, 7.5), (32, 11)], bez((32, 13.5), (34, 17), (35, 21), (34, 24)),
                                [(6, 24)], bez((6, 24), (3.5, 19), (2.5, 12), (3.5, 7))]))
    skirt = rrect(7, 22, 34, 28.5, 2.5)
    fender = poly([(14.5, 26), (23.5, 26), (23, 32), (15, 32)])
    stir = line([(19, 32), (19, 33.5)], 1.8) | line([(15.5, 37.5), (22.5, 37.5)], 2.0) | line([(15.5, 37.5), (17, 33.5), (21, 33.5), (22.5, 37.5)], 1.6)
    S = seat | skirt | fender
    seam = line([(7.5, 23.2), (33.5, 23.2)], 1.1) | line([(14.5, 28.8), (23.5, 28.8)], 1.0) | line(bez((7, 14), (11, 19.5), (18, 21), (29, 15)), 1.0)
    sp = star4(17.5, 8.5, 6.5, 0.18) | star4(11, 3.5, 2.6, 0.25) | star4(24, 3.5, 2.6, 0.25)
    img = paint(img, down(S | stir | sp), CREAM); img = cut(img, base, down(seam & S) * 0.85)
    return img

def d_reversing_palm():     # Reversing Palm (gauntlet hit inflicts a stat Shift) -> open palm turning a blade aside with an impact burst.
    # Source OnMap_IconBadStatus_Invert^q is a status glyph without background; background and frame taken from the vanilla
    # Icon_Skill texture IconSkill_SID_抵抗 (purple, same frame alpha as the other skill icons), picture removed.
    base = clean_bg(src('IconSkill_SID_抵抗'), CREAM, 'ring', thr=70, grow=2); img = base.copy()
    R = lambda p: rot(np.asarray(p, float), 17, 30, 18) + (-1, 2)
    Hm = poly(R([(12.5, 20), (20.5, 20), (25, 24.5), (25, 33.5), (20.5, 38), (12.5, 38), (8, 33.5), (8, 24.5)]))
    for x, top in ((10.3, 9), (14.7, 6), (19.1, 7), (23.3, 11)): Hm |= line(R([(x, 22), (x, top)]), 4.3)
    Hm |= tline(R([(9.5, 31), (6, 26), (3.5, 21)]), 4.8, 4.0) | poly(R([(6, 37), (27, 37), (28, 42), (5, 42)]))
    det = np.zeros(GX.shape, bool)
    for x in (12.5, 16.9, 21.2): det |= line(R([(x, 21.5), (x, 13)]), 0.9)
    det |= line(R(bez((9.5, 28), (15, 25.5), (20, 27))), 0.9) | line(R(bez((13, 35), (17, 31), (24, 30))), 0.9) | line(R([(6.5, 37.5), (27, 37.5)]), 1.1)
    blade = streak((39, 0.5), (27, 13.5), 1.0, 3.6) | streak((26.5, 14), (38, 21), 3.2, 0.8)
    burst = star4(26, 13.5, 7, 0.16)
    rays = streak((36, 30), (29, 21), 0.6, 2.0) | streak((33, 36), (27, 25), 0.6, 1.8)
    G = down(Hm | blade | burst | rays)
    img = paint(img, glow(down(burst), 2.0), (255, 150, 220), 0.6); img = paint(img, G, CREAM); img = cut(img, base, down(det & Hm) * 0.85)
    img = shade(img, down(Hm & poly(R([(3, 30), (30, 30), (30, 44), (3, 44)]))), 0.18, (90, 30, 100))
    return img

def d_beast_bear():         # Beast Tamer's Grit (effective vs. beasts) -> roaring bear head, front view, cropped, engraved fur and fangs (olive)
    base = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70); img = base.copy()
    t = np.radians(np.arange(0, 360, 3)); r = 1 + 0.035 * np.sin(14 * t) * (np.sin(t) > 0.1)
    head = poly(np.stack([20 + 17.5 * r * np.cos(t), 21 + 16 * r * np.sin(t)], 1)) | poly([(2.5, 23), (37.5, 23), (40, 41), (0, 41)])
    ears = circle(6, 6.5, 5.2) | circle(34, 6.5, 5.2)
    inner = circle(6.3, 6.8, 2.5) | circle(33.7, 6.8, 2.5)
    mouth = poly(np.concatenate([bez((10.5, 25), (15, 23), (25, 23), (29.5, 25)), bez((29.5, 25), (29, 34), (24, 38), (20, 38)), bez((20, 38), (16, 38), (11, 34), (10.5, 25))]))
    fangs = poly([(12.5, 25.2), (16, 24.4), (14.6, 31)]) | poly([(27.5, 25.2), (24, 24.4), (25.4, 31)]) | poly([(14.5, 35.5), (17.5, 37.2), (16.5, 32)]) | poly([(25.5, 35.5), (22.5, 37.2), (23.5, 32)])
    tongue = ell(20, 34.5, 3.8, 1.8)
    nose = poly(np.concatenate([bez((15.5, 17.5), (20, 16), (24.5, 17.5), (24.5, 17.5)), bez((24.5, 17.5), (23.5, 21), (21, 21.5), (20, 21.5)), bez((20, 21.5), (19, 21.5), (16.5, 21), (15.5, 17.5))]))
    eyes = poly([(8.5, 12), (16, 14.5), (14.5, 16.5), (9.5, 15)]) | poly([(31.5, 12), (24, 14.5), (25.5, 16.5), (30.5, 15)])
    brow = line([(8, 9.5), (17, 12.5)], 1.2) | line([(32, 9.5), (23, 12.5)], 1.2)
    wr = line(bez((12.5, 21), (15, 19.5), (15.5, 17)), 0.9) | line(bez((27.5, 21), (25, 19.5), (24.5, 17)), 0.9) | line(bez((10, 18.5), (12, 20), (11, 23)), 0.9) | line(bez((30, 18.5), (28, 20), (29, 23)), 0.9)
    fur = line([(3, 25), (6.5, 27.5), (3.5, 30.5), (7, 33.5), (4.5, 37)], 1.0) | line([(37, 25), (33.5, 27.5), (36.5, 30.5), (33, 33.5), (35.5, 37)], 1.0) \
        | line([(17, 5), (20, 8), (23, 5)], 1.0)
    B = head | ears
    img = paint(img, glow(down(B), 2.2), (60, 50, 10), 0.8)
    img = paint(img, down(B), CREAM)
    img = cut(img, base, down((inner | brow | fur | wr) & B)); img = paint(img, down((mouth & ~fangs) | nose | eyes), (70, 55, 20), 0.9)
    img = paint(img, down(tongue & mouth & ~fangs), (220, 120, 100), 0.85)
    img = shade(img, down(B & poly([(0, 28), (40, 28), (40, 41), (0, 41)]) & ~mouth), 0.15, (90, 80, 30))
    return img

def d_colossus_hammer():    # Colossus Smash (min. 10 damage, no crits taken) -> great hammer swinging down with long streaks and an impact burst (olive)
    base = clean_bg(src('IconSkill_SID_抑えつけ＋'), CREAM, 'ring', thr=70, grow=3); img = base.copy()
    R = lambda p: rot(p, 20, 20, 40) + (-3, 1)
    head = poly(R([(8, 1), (27, 1), (27, 17), (8, 17)])) | poly(R([(5.5, 3), (8.5, 3), (8.5, 15), (5.5, 15)])) | poly(R([(26.5, 3), (29.5, 3), (29.5, 15), (26.5, 15)]))
    handle = line(R([(18, 16), (18, 40)]), 4.0) | line(R([(16.5, 37), (19.5, 37)]), 5.0)
    band = line(R([(12.5, 1.5), (12.5, 16.5)]), 1.1) | line(R([(23, 1.5), (23, 16.5)]), 1.1) | line(R([(18, 19), (18, 34)]), 0.9)
    imp = star4(*R([(33.5, 9)])[0], 8, 0.15)
    piv = R([(18, 40)])[0]; hc = R([(18, 9)])[0]; a0 = np.degrees(np.arctan2(hc[1] - piv[1], hc[0] - piv[0]))
    sw = np.zeros(GX.shape, bool)
    for r_ in (27, 33): sw |= tline(ellpts(piv[0], piv[1], r_, r_, 0, a0 - 38, a0 - 14, 20), 0.5, 2.4)
    img = paint(img, glow(down(imp), 2.0), (255, 250, 210), 0.6)
    img = paint(img, down(head | handle | imp | sw), CREAM); img = cut(img, base, down(band & (head | handle)) * 0.8)
    img = shade(img, down(head & poly(R([(5, 10), (31, 10), (31, 18), (5, 18)]))), 0.25, (100, 90, 40))
    return img

def d_endless_quill():      # Endless Script (Druid) -> large quill writing a long flowing ink line, cropped at the top (dark red)
    base = clean_bg(src('IconSkill_SID_冒険王の英運＋'), CREAM, 'diag', thr=70, grow=3); img = base.copy()
    R = lambda p: rot(p, 20, 20, -40)
    T = lambda p: (np.asarray(R(p)) - (20, 14)) * 1.05 + (24, 13)
    vane = poly(T(np.concatenate([bez((20, 24), (10, 18), (11, 6), (21, -3)), bez((21, -3), (29.5, 6), (28.5, 18), (20, 24))])))
    nib = poly(T([(18, 23), (22, 23), (20, 30.5)]))
    barbs = line(T([(20, 24), (20.5, 0)]), 1.1)
    for k in range(4):
        y = 5 + 4.2 * k; barbs |= line(T([(20.3, y + 2), (13 + k * 0.4, y - 0.5)]), 0.9) | line(T([(20.3, y + 2.5), (27.5 - k * 0.4, y)]), 0.9)
    tip = T([(20, 30.5)])[0]
    t = np.linspace(0, 1, 160); x = 1 + (tip[0] + 1 - 1) * t
    wave = np.stack([x, 34 + 2.8 * np.sin(t * 2 * 2 * np.pi + 0.4)], 1)
    L = tline(wave, 0.8, 3.0)
    img = paint(img, down(vane | nib | L), CREAM); img = cut(img, base, down(barbs & vane) * 0.8)
    img = shade(img, down(vane & ~dil(poly(T([(20, 24), (20.5, -3), (30, -3), (30, 24)])), 0)), 0.22, (110, 50, 50))
    img = paint(img, down(star4(8, 9, 5, 0.18)), CREAM)
    return img

def d_sister_ward():        # Elder Sister's Ward (Sentinel: free healing, no follow-up taken) -> large hand held over a smaller cupped hand under a glowing ward arc (teal)
    base = clean_bg(src('IconSkill_White^q'), CREAM, 'radial', thr=70); img = base.copy()
    big = rrect(10, -4, 30, 13, 4)
    for x, tip in ((12.6, 18.5), (17.4, 21), (22.2, 20.5), (27, 17.5)): big |= line([(x, 8), (x, tip)], 4.2)
    big |= tline([(10.5, 6), (7, 11), (5.5, 15.5)], 4.4, 3.6)
    bsplit = np.zeros(GX.shape, bool)
    for x in (15, 19.8, 24.6): bsplit |= line([(x, 12.5), (x, 21)], 0.9)
    bsplit |= line(bez((11, 9), (20, 11), (29, 9)), 0.8) | line([(12, 1), (14, 6)], 0.8) | line([(28, 1), (26, 6)], 0.8)
    small = poly(np.concatenate([[(41, 30.5), (27, 30.5)], bez((27, 30.5), (19, 31), (13, 30), (10.5, 26.5)), bez((10.5, 26.5), (8.5, 30), (11, 35), (18, 36)), [(41, 37.5)]]))
    small |= tline([(28, 31), (26.5, 27.5), (24.5, 26)], 3.2, 2.4)
    ssplit = line(bez((12.5, 31), (17, 33), (27, 33)), 0.9) | line(bez((14, 33.5), (19, 35), (27, 35)), 0.8)
    ward = line(ellpts(22, 33, 18, 12.5, 0, 188, 352, 60), 2.0)
    orb = circle(19, 25.5, 2.4)
    sp = star4(19, 25.5, 5.5, 0.18)
    H = big | small
    img = paint(img, glow(down(ward | orb), 1.8), (220, 255, 245), 0.8); img = paint(img, down(ward & ~dil(H, 1)), CREAM, 0.85)
    img = paint(img, glow(down(H), 1.4), (20, 60, 60), 0.5)
    img = paint(img, down(H | sp | orb), CREAM); img = cut(img, base, down((bsplit & big) | (ssplit & small)) * 0.85)
    img = shade(img, down(H & poly([(22, -1), (41, -1), (41, 41), (22, 41)])), 0.2, (40, 90, 90))
    return img

def d_bau_dive():           # Red Bau's Dive (Bau Lord = JID_ドラゴンマスター: effective vs. cavalry) -> wyvern diving headfirst (olive)
    base = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70); img = base.copy()
    body = poly(np.concatenate([bez((20, 38), (23.2, 33), (23.8, 24), (22.5, 15)), [(20, 12)], bez((17.5, 15), (16.2, 24), (16.8, 33), (20, 38))]))
    horns = tline([(18.6, 32), (14.8, 28)], 2.0, 0.8) | tline([(21.4, 32), (25.2, 28)], 2.0, 0.8)
    W = np.zeros(GX.shape, bool); sep = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        X = lambda x: 20 + sgn * x
        W |= poly(np.concatenate([bez((X(3), 25), (X(8), 17), (X(13), 9), (X(18.5), 1.5)), bez((X(18.5), 1.5), (X(18), 9), (X(17), 13), (X(18.5), 18)),
                                   bez((X(18.5), 18), (X(14.5), 16.5), (X(12.5), 19), (X(12.5), 22.5)), bez((X(12.5), 22.5), (X(9), 21), (X(5.5), 22.5), (X(3), 25))]))
        sep |= line([(X(3.5), 24), (X(17.2), 4)], 1.0) | line([(X(4), 23.5), (X(12.6), 20)], 1.0)
    tail = tline(bez((20, 13), (20, 7), (24, 5), (25, 2)), 2.6, 1.2) | poly([(25, 0.5), (27.5, 3.5), (23.5, 3.2)])
    G = down(body | W | tail | horns | streak((12, -1), (12.5, 11), 0.5, 2.2) | streak((28, -1), (27.5, 11), 0.5, 2.2))
    img = paint(img, glow(G, 1.2), (70, 60, 20), 0.35); img = paint(img, G, CREAM); img = cut(img, base, down(sep & W) * 0.7)
    return img

def d_bucephalus_charge():  # Bucephalus's Charge (attack first: no counter) -> charging horse head with flowing mane and speed lines (olive)
    a = src('IconSkill_SID_突撃体勢')
    base = clean2(a, CREAM, 'horiz', thr=70, grow=2, extra=[((0xb0, 0x9e, 0x7a), 18)]); img = base.copy()
    H = poly(np.concatenate([[(11, 38)], bez((11, 38), (11, 24), (13, 14), (18, 9)), [(18.5, 3), (21.5, 8.5), (24, 9.5)],
                             bez((24, 9.5), (29, 12), (33, 16), (36, 21)), bez((36, 21), (37.5, 24), (35.5, 26.5), (33, 26)),
                             bez((33, 26), (30, 25.5), (28, 25), (25.5, 24)), bez((25.5, 24), (24, 28), (25, 33), (27, 38))]))
    mane = np.zeros(GX.shape, bool)
    for i, (y0, L) in enumerate(((10, 10), (16, 11), (22, 10), (28, 8))):
        mane |= tline(bez((14 - i * 0.6, y0), (8, y0 - 1), (5, y0 + 2.5), (14 - i * 0.6 - L, y0 + 1)), 3.6, 1.2)
    eye = ell(25.5, 14.5, 1.5, 1.1, 20); nostril = circle(34, 22.5, 0.9); jaw = line(bez((25.5, 24), (27, 20), (30, 19)), 1.0)
    sp = streak((0, 33), (9.5, 33), 0.5, 2.4) | streak((0, 37.5), (9.5, 37.5), 0.5, 2.2) | streak((28, 31.5), (40, 31.5), 2.0, 0.5) | streak((29, 36), (40, 36), 1.8, 0.5)
    img = paint(img, down(H | mane | sp), CREAM); img = cut(img, base, down((eye | nostril | jaw) & H))
    return img

def d_golden_flurry():      # Golden Flurry (damage x1.3) -> three rapid slashes with a gleam (steel blue)
    base = clean_bg(src('IconSkill_SID_血の騒ぎ'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    S = np.zeros(GX.shape, bool)
    for dx in (-8, 0, 8):
        c = bez((26 + dx, 4), (24 + dx, 18), (16 + dx, 28), (6 + dx, 34))
        n = len(c); w = 0.6 + 3.6 * np.sin(np.linspace(0, np.pi, n)) ** 0.8
        for i in range(n - 1): S |= seg_d(*c[i], *c[i + 1]) <= w[i] / 2
    sp = star4(34, 31, 6, 0.18)
    img = paint(img, down(S | sp), CREAM)
    return img

def d_on_a_roll():          # On a Roll (crit bonus, Atk after a kill) -> rolling boulder with motion lines (crimson)
    base = clean_bg(src('IconSkill_SID_直撃'), CREAM, 'diag', thr=70); img = base.copy()
    t = np.radians(np.arange(0, 360, 4)); r = 12.5 + 0.9 * np.sin(5 * t) + 0.5 * np.sin(9 * t + 1)
    B = poly(np.stack([24 + r * np.cos(t), 21 + r * np.sin(t)], 1))
    cr = line(bez((15, 14), (19, 17), (22, 15.5), (25, 18)), 1.2) | line(bez((27, 26), (29.5, 24), (32, 26), (33.5, 23.5)), 1.2) | line(bez((20, 27), (21, 29), (19.5, 31)), 1.1)
    spin = line(ellpts(24, 21, 8.5, 8.5, 0, 120, 210, 30), 1.3) | line(ellpts(24, 21, 8.5, 8.5, 0, 300, 360, 30), 1.3)
    mot = streak((0, 13), (10, 13), 0.5, 2.6) | streak((0, 21), (10, 21), 0.5, 2.6) | streak((0, 29), (11, 29), 0.5, 2.6)
    grd = line([(6, 36), (37, 36)], 2.0) | circle(8, 33, 1.3) | circle(12.5, 32.3, 0.9)
    img = paint(img, down(B | mot | grd), CREAM); img = paint(img, down(B & ~circle(22, 18, 12)), (170, 110, 110), 0.35)
    img = cut(img, base, down((cr | spin) & B) * 0.85)
    return img

def d_star_shield():        # Star Shield (phys. damage x0.8, regen) -> round iron-rimmed shield bearing a star, with a gleam (dark red)
    base = clean_bg(src('IconSkill_SID_猛盾'), CREAM, 'diag'); img = base.copy()
    sh = circle(20, 21, 16.5); rim = ring(20, 21, 13.3, 1.3); st = star5(20, 22, 10, 0.45)
    riv = np.zeros(GX.shape, bool)
    for k in range(8): a = np.radians(45 * k + 22.5); riv |= circle(20 + 15 * np.cos(a), 21 + 15 * np.sin(a), 0.9)
    img = paint(img, down(sh), CREAM); img = cut(img, base, down(rim | st | riv) * 0.9)
    img = shade(img, down(sh & ~circle(15, 15, 17)), 0.3, (120, 50, 50))
    img = paint(img, down(star4(32, 8, 6.5, 0.16)), (255, 250, 240))
    return img

def d_glacier():            # Glacier (Spd-3 to foes nearby, no follow-up taken) -> iceberg of sharp ice spikes over water (dark red)
    base = clean_bg(src('IconSkill_SID_陽動＋'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    I = poly([(3, 31), (7, 16), (10, 22), (15, 3), (20, 17), (24, 9), (29, 21), (32, 14), (37, 31)])
    shade = poly([(15, 3), (20, 17), (19, 31), (15, 31)]) | poly([(7, 16), (10, 22), (9.5, 31), (7, 31)]) | poly([(24, 9), (29, 21), (28, 31), (24, 31)]) | poly([(32, 14), (37, 31), (32, 31)])
    t = np.linspace(0, 1, 80)
    wv = line(np.stack([3 + 34 * t, 34.5 + 1.2 * np.sin(t * 4 * 2 * np.pi)], 1), 2.0)
    sp = star4(33, 6, 3.6, 0.25)
    img = paint(img, down(I | wv | sp), CREAM); img = paint(img, down(shade & I), (130, 70, 80), 0.3)
    return img

def d_stern_rod():          # Stern Lecture (Druid: magic hit inflicts Silence) -> birch rod slamming down on a wooden lectern, impact burst (dark red)
    base = clean_bg(src('IconSkill_SID_入れ知恵'), CREAM, 'diag'); img = base.copy()
    top = poly([(3, 19), (29, 12.5), (31, 17), (5, 23.5)])
    col = poly([(14, 21), (21, 19.5), (21, 35), (14, 35)])
    base_ = poly([(6, 35), (29, 35), (31, 40.5), (4, 40.5)])
    L = top | col | base_
    grain = line([(6, 20.5), (28.5, 14.8)], 0.9) | line(bez((16, 23), (17.5, 28), (16, 33)), 0.9) | line(bez((19, 22), (18.5, 27), (19.5, 33)), 0.8) \
        | line([(6.5, 37.5), (29, 37.5)], 0.9) | line([(5, 23.6), (31, 17.1)], 1.0)
    rod = tline(np.linspace((39, -1), (21, 14), 16), 1.6, 3.4) | tline([(32, 5), (35.5, 2.5)], 1.6, 0.6) | tline([(28, 8.5), (30, 5)], 1.4, 0.5)
    burst = star4(20, 14.5, 9, 0.14)
    sw = streak((38, 9), (27, 18), 0.5, 2.4) | streak((31, -1), (17, 9), 0.5, 2.0)
    img = paint(img, glow(down(burst), 2.0), (255, 230, 220), 0.6)
    img = paint(img, down(L | rod | burst | sw), CREAM); img = cut(img, base, down(grain & L & ~dil(burst, 0.5)) * 0.8)
    img = shade(img, down(L & poly([(17.5, 0), (40, 0), (40, 41), (17.5, 41)])), 0.22, (110, 50, 50))
    return img

def d_meridian_flame():     # Meridian Flame (Awakened: Blaze Gauge +1) -> flame inside an orbiting energy ring (blue)
    base = clean_bg(src('IconSkill_FlowQigong^q'), CREAM, 'diag', thr=70); img = base.copy()
    F = poly(np.concatenate([bez((20, 36), (11, 36), (7, 27), (10, 15)), bez((10, 15), (12, 19), (14, 21), (16, 21)),
                             bez((16, 21), (14, 13), (17, 8), (21, 2)), bez((21, 2), (22, 9), (25, 13), (25.5, 18)),
                             bez((25.5, 18), (28, 16), (29, 13), (29, 10)), bez((29, 10), (34, 18), (34, 29), (27, 34.5)), bez((27, 34.5), (25, 36), (22, 36), (20, 36))]))
    core = poly(np.concatenate([bez((20, 34), (15, 33), (14, 27), (18.5, 21)), bez((18.5, 21), (20, 25), (24, 26), (24.5, 29)), bez((24.5, 29), (25, 33), (22, 34), (20, 34))]))
    orb = ellpts(20, 27, 17, 5.5, -12, 0, 360, 160)
    front = ellpts(20, 27, 17, 5.5, -12, 0, 180, 80)
    O = line(orb, 2.2); Of = line(front, 2.2)
    img = paint(img, down(O & ~F), CREAM); img = paint(img, down(F & ~dil(Of, 1.2)), CREAM); img = paint(img, down(Of), CREAM)
    img = cut(img, base, down(core & ~dil(Of, 1.2)) * 0.85)
    return img

def d_prayer_chant():       # Prayer Chant (Res up for all allies) -> kneeling figure in prayer, hands clasped, bathed in light from above (generic red, Icon_System)
    base = clean_bg(src('IconSkill_Enemy^q'), CREAM, 'radial', thr=80, grow=2); img = base.copy()
    head = circle(23.5, 12, 4.3)
    body = poly(np.concatenate([[(21, 15.5), (25.5, 16.5)], bez((25.5, 16.5), (27, 20), (26.5, 24), (26, 27)), bez((26, 27), (29, 28.5), (31, 31), (31, 34.5)),
                                [(31, 38.5), (5, 38.5)], bez((5, 38.5), (7, 35), (10, 33.5), (12, 32.5)), bez((12, 32.5), (12, 26), (14, 20), (21, 15.5))]))
    arm = tline(bez((22.5, 18), (25, 23), (29, 20), (30.5, 15)), 3.6, 3.0)
    hands = ell(30.5, 12.5, 2.0, 3.6, 12)
    folds = line(bez((16, 22), (15, 28), (15.5, 33)), 1.0) | line(bez((26, 28.5), (22, 31), (17, 33)), 1.0) | line([(6, 36.6), (31, 36.6)], 0.9) | line(bez((23.5, 19), (25, 22.5), (27.5, 21)), 0.8)
    rays = np.zeros(GX.shape, bool)
    for x0, x1, w in ((22, 24, 2.6), (30, 29, 2.2), (14, 18.5, 2.0), (37, 33, 1.8)):
        rays |= streak((x0, -1), (x1, 6.5), 2.4 if w > 2.3 else w, 0.5)
    F = head | body | arm | hands
    img = paint(img, glow(down(poly([(14, -1), (38, -1), (34, 20), (18, 20)])), 3.0), (255, 220, 190), 0.45)
    img = paint(img, glow(down(F), 1.4), (90, 10, 10), 0.6)
    img = paint(img, down(F | rays), CREAM); img = cut(img, base, down(folds & F) * 0.85)
    img = shade(img, down(F & poly([(0, 0), (17, 0), (17, 40), (0, 40)])), 0.25, (150, 60, 50))
    img = paint(img, down(star4(8, 8, 4, 0.2)), CREAM)
    return img

def d_unbroken_core():      # Unbroken Core (survive at 1 HP) -> cracked but whole orb held in an iron setting, radiant (grey-olive)
    base = clean_bg(src('IconSkill_SID_悪運＋'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    O = circle(20, 17, 11)
    bands = line(ellpts(20, 17, 4.5, 11, 0, 0, 360, 80), 1.1) | line(ellpts(20, 17, 11, 3.5, 0, 0, 180, 60), 1.1)
    crack = line([(13, 9), (16.5, 13.5), (14.5, 17), (18, 21)], 1.1)
    hi = ell(15.5, 12, 2.6, 1.6, -35)
    prongs = tline(bez((8, 26), (10, 22), (9.5, 19), (9, 15)), 3.0, 1.4) | tline(bez((32, 26), (30, 22), (30.5, 19), (31, 15)), 3.0, 1.4)
    stand = poly(np.concatenate([bez((8, 25.5), (14, 30), (26, 30), (32, 25.5)), [(32, 27)], bez((32, 27), (27, 32), (24, 32), (24, 34)), [(30, 38), (30, 40), (10, 40), (10, 38), (16, 34)],
                                 bez((16, 34), (16, 32), (13, 32), (8, 27))]))
    sline = line(bez((10, 27.5), (15, 31), (25, 31), (30, 27.5)), 1.0) | line([(11, 38.2), (29, 38.2)], 1.0)
    rays = np.zeros(GX.shape, bool)
    for ang in (-150, -120, -60, -30, -90):
        a = np.radians(ang); rays |= streak((20 + 19.5 * np.cos(a), 17 + 19.5 * np.sin(a)), (20 + 13 * np.cos(a), 17 + 13 * np.sin(a)), 0.6, 2.0)
    G = down(O | prongs | stand | rays)
    img = paint(img, glow(down(O), 2.0), (255, 250, 220), 0.5); img = paint(img, G, CREAM)
    img = cut(img, base, down(((bands | crack) & O) | (sline & stand)) * 0.8); img = paint(img, down(hi), (255, 255, 250), 0.9)
    img = shade(img, down(O & ~circle(17, 14, 10)), 0.3, (100, 90, 70))
    return img

def d_play_claw():          # Play with Prey (hit: Mov-1 on foe; Canto) -> big cat paw swiping, claws out, with motion streaks (blue)
    base = clean2(src('IconSkill_SID_影晦まし'), CREAM, 'horiz', thr=70, grow=2); img = base.copy()
    leg = tline(bez((44, 46), (36, 36), (31, 31), (24, 24)), 16, 15)
    palm = ell(21, 20.5, 9.5, 8.5, -40)
    toes = [(9.5, 17, 3.5), (12.5, 9.5, 3.5), (19.5, 6, 3.5), (27, 7.5, 3.3)]
    T = np.zeros(GX.shape, bool); gaps = np.zeros(GX.shape, bool)
    for x, y, r in toes: T |= circle(x, y, r); gaps |= ring(x, y, r + 0.55, 1.1)
    claws = np.zeros(GX.shape, bool)
    for x, y, r in toes:
        d = np.array([x - 22, y - 22.0]); d /= np.hypot(*d); n = np.array([-d[1], d[0]])
        p0 = np.array([x, y]) + d * (r - 0.8); claws |= tline(bez(p0, p0 + d * 4.5, p0 + d * 6.5 + n * 3.0), 3.0, 0.4)
    P = leg | palm
    fur = line(bez((15, 27.5), (19.5, 30.5), (26, 29.5)), 1.0)
    sw = streak((37, 2), (37, 16), 0.6, 2.6) | streak((2, 36), (16, 29), 0.6, 2.6) | streak((7, 40.5), (21, 34), 0.6, 2.2)
    img = paint(img, glow(down(P | T), 1.6), (20, 40, 60), 0.5)
    img = paint(img, down(P | T | claws | sw), CREAM); img = cut(img, base, down(((gaps & ~T) & dil(T, 1.2) & (P | T)) | (fur & P)) * 0.9)
    return img

def d_warden_volley():      # Warden's Volley (Shadow Seeker: effective vs. cavalry) -> volley of three arrows (olive)
    base = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70); img = base.copy()
    A = np.zeros(GX.shape, bool)
    for ox, oy in ((-6.5, -6.5), (0.8, -0.8), (8, 5)):
        p0 = np.array([4 + ox, 30 + oy]); p1 = np.array([28 + ox, 6 + oy]); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]])
        if ox == 0: p0 = p0 - d * 2; p1 = p1 + d * 2
        A |= line([p0 + d * 4, p1 - d * 3], 2.2)
        A |= poly([p1 + d * 2.5, p1 - d * 4.5 + n * 3.6, p1 - d * 4.5 - n * 3.6])
        A |= poly([p0 + d * 1, p0 + d * 7 + n * 0, p0 + d * 4 + n * 3.4, p0 - d * 1 + n * 3.4]) | poly([p0 + d * 1, p0 + d * 7, p0 + d * 4 - n * 3.4, p0 - d * 1 - n * 3.4])
    img = paint(img, down(A), CREAM)
    return img

def d_riddler_step():       # Riddler's Step (half damage, Lck) -> carved stone labyrinth tile with one footprint at its centre (grey-olive)
    base = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    T = rrect(3, 3, 37, 37, 3)
    g = np.zeros(GX.shape, bool)
    def sq(h, gap):     # square groove of half-size h with one gap on side gap ('t','r','b','l')
        x0, x1, y0, y1 = 20 - h, 20 + h, 20 - h, 20 + h
        sides = {'t': [(x0, y0), (x1, y0)], 'r': [(x1, y0), (x1, y1)], 'b': [(x1, y1), (x0, y1)], 'l': [(x0, y1), (x0, y0)]}
        m = np.zeros(GX.shape, bool)
        for k, (p, q) in sides.items():
            if k == gap:
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = np.array(q) - np.array(p); d = d / np.hypot(*d) * 2.2
                m |= line([p, (mid[0] - d[0], mid[1] - d[1])], 1.5) | line([(mid[0] + d[0], mid[1] + d[1]), q], 1.5)
            else: m |= line([p, q], 1.5)
        return m
    g = sq(14, 'b') | sq(10.5, 't') | sq(7, 'r')
    g |= line([(20, 9.5), (20, 6)], 1.5) | line([(9.5, 20), (6, 20)], 1.5) | line([(27, 23.5), (30.5, 23.5)], 1.5) | line([(23, 30.5), (23, 34)], 1.5)
    centre = rrect(14.2, 14.2, 25.8, 25.8, 1)
    foot = ell(20, 21.3, 2.3, 3.3, 8) | ell(20.6, 16.9, 1.8, 1.5) | circle(17.8, 17.4, 0.75) | circle(17.2, 18.8, 0.6)
    img = paint(img, glow(down(T), 1.6), (50, 45, 30), 0.5)
    img = paint(img, down(T), CREAM); img = cut(img, base, down((g | centre) & T) * 0.85)
    img = shade(img, down(T & ~poly([(0, 0), (40, 0), (0, 40)])), 0.18, (100, 90, 60))
    img = paint(img, down(foot), CREAM)
    img = paint(img, down(star4(33, 7, 6, 0.17)), (255, 250, 235))
    return img

def d_kings_retinue():      # King's Retinue (Crit up with an ally near, Dex+3) -> crowned king flanked by two helmed guards with spears (dark red)
    base = clean_bg(src('IconSkill_SID_攻撃陣形'), CREAM, 'radial', thr=70, grow=2); img = base.copy()
    G = np.zeros(GX.shape, bool); visor = np.zeros(GX.shape, bool)
    for sx in (-1, 1):
        X = lambda x: 20 + sx * x
        G |= poly(np.concatenate([bez((X(8), 24), (X(7.5), 12), (X(17.5), 12), (X(17), 24)), [(X(17), 24)]])) | tline([(X(12.5), 14), (X(12.5), 10), (X(9.5), 8.5)], 2.4, 1.6)
        G |= poly(np.concatenate([[(X(3), 40)], bez((X(3), 31), (X(7), 27), (X(12.5), 26.5), (X(18), 27)), [(X(21), 40)]]))
        G |= line([(X(18.8), 40), (X(18.8), 6)], 2.0) | poly([(X(18.8), 0.5), (X(21), 7), (X(16.6), 7)])
        visor |= line([(X(9), 18.5), (X(16.5), 18.5)], 1.2) | line([(X(12.5), 18.5), (X(12.5), 22.5)], 1.2)
    K = circle(20, 19, 5.6) | poly(np.concatenate([[(7, 40)], bez((7, 32), (11, 27.5), (16, 26.5), (20, 26.5)), bez((20, 26.5), (24, 26.5), (29, 27.5), (33, 32)), [(33, 40)]]))
    crown = poly([(13.5, 15), (13, 6), (16.5, 10), (20, 3.5), (23.5, 10), (27, 6), (26.5, 15)])
    band = line([(13.5, 13), (26.5, 13)], 1.0); collar = line(bez((12, 30), (20, 35), (28, 30)), 1.2) | line([(20, 33.5), (20, 40)], 1.0)
    Gs = G & ~dil(K | crown, 1.0)
    img = paint(img, down(Gs), CREAM, 0.85); img = cut(img, base, down(visor & Gs) * 0.9)
    img = paint(img, down(K | crown), CREAM); img = cut(img, base, down((band & crown) | (collar & K)) * 0.85)
    img = shade(img, down(K & poly([(20, 0), (40, 0), (40, 40), (20, 40)])), 0.18, (110, 40, 40))
    return img

def d_beckoner_embrace():   # Beckoner's Embrace (kill: full heal; Def/Res Shift) -> robed figure opening its arms, heart-light at the chest (green)
    base = clean_bg(src('IconSkill_SID_破戒の法'), CREAM, 'diag', thr=70, grow=2); img = base.copy()
    F = circle(20, 9.5, 5.0) | poly(np.concatenate([[(14.5, 16)], [(25.5, 16)], bez((25.5, 16), (28, 25), (30, 33), (33, 40)), [(7, 40)], bez((7, 40), (10, 33), (12, 25), (14.5, 16))]))
    hood = poly(np.concatenate([bez((13.5, 13), (13, 3), (27, 3), (26.5, 13)), [(25, 16), (15, 16)]]))
    arms = tline(bez((16, 17.5), (10, 18), (5, 15), (1.5, 11)), 4.6, 3.4) | tline(bez((24, 17.5), (30, 18), (35, 15), (38.5, 11)), 4.6, 3.4)
    face = ell(20, 10.5, 3.2, 3.8)
    H = heart(20, 24.5, 4.6)
    folds = line(bez((17, 30), (15.5, 35), (14, 40)), 1.0) | line(bez((23, 30), (24.5, 35), (26, 40)), 1.0) | line(bez((8, 17.3), (5.5, 16), (3, 13.5)), 0.9) | line(bez((32, 17.3), (34.5, 16), (37, 13.5)), 0.9)
    A = F | hood | arms
    img = paint(img, down(A), CREAM); img = cut(img, base, down((face | folds) & A) * 0.85)
    img = paint(img, glow(down(H), 1.6), (255, 120, 140), 0.9); img = paint(img, down(H), (255, 120, 140)); img = paint(img, down(star4(20, 24, 2.6, 0.25)), (255, 236, 230))
    img = paint(img, down(star4(7, 30, 3.5, 0.2) | star4(33, 30, 3.5, 0.2)), CREAM)
    return img

DESIGNS = [('軽身回避＋２０', d_winged_boot), ('cls_フォートレス', d_bulwark_tower), ('cls_聖天翼兵', d_skyward_grace),
           ('cls_ザ・トライデント', d_trident_aegis), ('cls_ウァテス', d_curse_spool), ('cls_ハイエピタフ', d_arcane_saddle),
           ('逆掌', d_reversing_palm), ('ucls_ムウ', d_beast_bear), ('ucls_ゴライアス', d_colossus_hammer), ('ucls_ダンテ', d_endless_quill),
           ('ucls_サラン', d_sister_ward), ('ucls_ネイサン', d_bau_dive), ('ucls_アレキサンドラ', d_bucephalus_charge),
           ('ucls_ルルディヤー', d_golden_flurry), ('ucls_グザラン', d_on_a_roll), ('ucls_アウロラ', d_star_shield), ('ucls_ジュラ', d_glacier),
           ('ucls_クレオブロス', d_stern_rod), ('ucls_アナトリア', d_meridian_flame), ('祈りの歌', d_prayer_chant), ('不壊の核', d_unbroken_core),
           ('弄び', d_play_claw), ('ucls_チルネシュ', d_warden_volley), ('謎歩', d_riddler_step), ('ucls_ダヤン', d_kings_retinue),
           ('ucls_ライラー', d_beckoner_embrace)]
