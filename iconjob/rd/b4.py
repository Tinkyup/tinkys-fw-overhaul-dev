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
def status(srcname, F, det=None, pad=2.0):   # map status style (as d_puppet_strings): coloured fill, dark outline, no background
    a = src(srcname); img = np.zeros_like(a)
    fill = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) > 120)][:, :3], 0); dark = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) < 60)][:, :3], 0)
    img[..., 3] = down(dil(F, pad)) * 255; img[..., :3] = dark; img = paint(img, down(F), fill)
    if det is not None: img = paint(img, down(det & F), dark)
    return img

# ---------------- designs
def d_winged_boot():        # Nimble Avo: Avo up -> winged boot with speed lines (blue)
    base = clean2(src('IconSkill_SID_格闘回避＋１０'), CREAM, 'diag', thr=70, grow=3); img = base.copy()
    boot = poly(np.concatenate([[(14, 6), (24, 6)], [(24, 25)], bez((24, 25), (30, 26), (35, 28), (35, 31.5)), [(35, 34), (10, 34)],
                                bez((10, 34), (10, 30), (13, 27), (14, 22))]))
    wing = np.zeros(GX.shape, bool)
    for i, (L, y) in enumerate(((11, 9), (9.5, 13), (7.5, 17))):
        wing |= tline(bez((15, y + 2.5), (15 - L * 0.5, y - 1), (15 - L, y - 1.5)), 3.2, 1.6)
    cuff = line([(13, 9.5), (25, 9.5)], 1.2); sole = line([(9.5, 31), (35.5, 31)], 1.2)
    sp = line([(2, 24), (8, 24)], 2.0) | line([(3, 29), (8, 29)], 2.0)
    img = paint(img, down(boot | wing | sp), CREAM); img = cut(img, base, down((cuff | sole) & boot))
    return img

def d_bulwark_tower():      # Bulwark (Castle Knight, HP+5 Def+3) -> castle tower with battlements (dark red)
    base = clean_bg(src('IconSkill_SID_猛盾'), CREAM, 'diag'); img = base.copy()
    T = poly([(12.5, 17), (27.5, 17), (29, 36), (11, 36)]) | poly([(9, 12), (31, 12), (31, 17.5), (9, 17.5)])
    for x0 in (9, 17, 25): T |= poly([(x0, 5), (x0 + 6, 5), (x0 + 6, 12.5), (x0, 12.5)])
    door = poly(np.concatenate([[(16.5, 36.5)], bez((16.5, 29), (16.5, 25), (23.5, 25), (23.5, 29))[0:1], bez((16.5, 29), (17, 24.5), (23, 24.5), (23.5, 29)), [(23.5, 36.5)]]))
    slit = line([(20, 19.5), (20, 21.5)], 1.8) | line([(13, 16), (27, 16)], 1.0)
    img = paint(img, down(T), CREAM); img = cut(img, base, down((door | slit) & T))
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
    img = paint(img, down(W | sp), CREAM)
    return img

def d_trident_aegis():      # Trident's Aegis (Def+3 Res+3) -> shield bearing a trident (teal)
    base = clean_bg(src('IconSkill_SID_防御陣形'), CREAM, 'ring', thr=70); img = base.copy()
    sh = poly(np.concatenate([[(5, 6)], bez((5, 6), (12, 7.5), (16, 5), (20, 3)), bez((20, 3), (24, 5), (28, 7.5), (35, 6)),
                              bez((35, 6), (36, 22), (30, 31), (20, 37.5)), bez((20, 37.5), (10, 31), (4, 22), (5, 6))]))
    tr = line([(20, 15), (20, 33)], 2.6) | line(bez((13.5, 10), (13.5, 17), (20, 17.5)), 2.3) | line(bez((26.5, 10), (26.5, 17), (20, 17.5)), 2.3) \
        | line([(20, 10), (20, 17)], 2.3)
    tr |= poly([(20, 6), (22.8, 12), (17.2, 12)]) | poly([(13.5, 6.5), (16, 12), (11, 12)]) | poly([(26.5, 6.5), (29, 12), (24, 12)])
    img = paint(img, down(sh), CREAM); img = cut(img, base, down(tr & sh))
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

def d_reversing_palm():     # Reversing Palm: gauntlet hit inflicts a stat Shift -> gauntlet fist with a reversing arrow (status style)
    fist = rrect(7, 15, 26, 31, 4.5) | poly([(10, 30), (23, 30), (22.5, 37), (10.5, 37)])
    det = line([(11.7, 15.5), (11.7, 22)], 1.1) | line([(16.3, 15.5), (16.3, 22)], 1.1) | line([(21, 15.5), (21, 22)], 1.1) \
        | line(bez((7.5, 22.5), (14, 21.5), (18, 24)), 1.1) | line([(10.5, 31.3), (22.8, 31.3)], 1.1)
    arr = line(bez((9, 11), (14, 2.5), (29, 3.5), (32, 14)), 3.0) | poly([(32.5, 22), (27, 13.5), (37, 12.5)])
    return status('OnMap_IconBadStatus_Invert^q', fist | arr, det)

def d_beast_paw():          # Beast Tamer's Grit (effective vs. beasts) -> big paw print (olive)
    base = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70); img = base.copy()
    pad = poly(np.concatenate([bez((20, 20), (27, 20), (31.5, 28), (29, 32)), bez((29, 32), (27, 35.5), (23, 33), (20, 33.5)),
                               bez((20, 33.5), (17, 33), (13, 35.5), (11, 32)), bez((11, 32), (8.5, 28), (13, 20), (20, 20))]))
    toes = ell(8.5, 18, 3.5, 4.6, -25) | ell(15.5, 10.5, 3.6, 4.8, -8) | ell(24.5, 10.5, 3.6, 4.8, 8) | ell(31.5, 18, 3.5, 4.6, 25)
    img = paint(img, down(pad | toes), CREAM)
    return img

def d_colossus_hammer():    # Colossus Smash (min. 10 damage, no crits taken) -> great hammer striking with impact lines (olive)
    base = clean_bg(src('IconSkill_SID_抑えつけ＋'), CREAM, 'ring', thr=70, grow=3); img = base.copy()
    R = lambda p: rot(p, 20, 20, -40)
    head = poly(R([(9, 3), (27, 3), (27, 17), (9, 17)])) | poly(R([(6.5, 5), (9.5, 5), (9.5, 15), (6.5, 15)])) | poly(R([(26.5, 5), (29.5, 5), (29.5, 15), (26.5, 15)]))
    handle = line(R([(18, 16), (18, 37)]), 3.8)
    band = line(R([(13, 3.5), (13, 16.5)]), 1.1) | line(R([(23, 3.5), (23, 16.5)]), 1.1)
    imp = tline([(31, 21), (37, 24)], 2.4, 1.2) | tline([(29, 25), (33, 31)], 2.4, 1.2) | tline([(33, 15.5), (38, 15)], 2.4, 1.2)
    img = paint(img, down(head | handle | imp), CREAM); img = cut(img, base, down(band & head) * 0.8)
    return img

def d_endless_quill():      # Endless Script (Druid) -> quill writing an endless flowing line (dark red)
    base = clean_bg(src('IconSkill_SID_冒険王の英運＋'), CREAM, 'diag', thr=70, grow=3); img = base.copy()
    R = lambda p: rot(p, 20, 20, -40)
    T = lambda p: (np.asarray(R(p)) - (20, 14)) * 0.86 + (24.5, 15)
    vane = poly(T(np.concatenate([bez((20, 24), (10, 18), (11, 6), (21, -2)), bez((21, -2), (29.5, 6), (28.5, 18), (20, 24))])))
    nib = poly(T([(18, 23), (22, 23), (20, 30.5)]))
    spine = line(T([(20, 24), (20.5, 1)]), 1.1)
    notch = line(T([(12, 12), (15.5, 14)]), 1.1) | line(T([(28.3, 7), (25, 9)]), 1.1)
    tip = T([(20, 30.5)])[0]
    t = np.linspace(0, 1, 160); x = 3.5 + (tip[0] + 1 - 3.5) * t
    wave = np.stack([x, 33 + 2.6 * np.sin(t * 2 * 2 * np.pi + 0.4)], 1)
    L = tline(wave, 1.8, 2.6)
    img = paint(img, down(vane | nib | L), CREAM); img = cut(img, base, down((spine | notch) & vane))
    return img

def d_sister_ward():        # Elder Sister's Ward (Sentinel: free healing, no follow-up taken) -> healing staff under a ward dome (teal)
    base = clean_bg(src('IconSkill_White^q'), CREAM, 'radial', thr=70); img = base.copy()
    head = circle(20, 13, 6.2)
    cross = line([(20, 9.3), (20, 16.7)], 2.4) | line([(16.3, 13), (23.7, 13)], 2.4)
    staff = line([(20, 18), (20, 37)], 3.2) | line([(16.5, 21), (23.5, 21)], 2.2)
    dome = line(ellpts(20, 27, 16.5, 21, 0, 180, 360, 80), 3.0) | line([(3.5, 27), (3.5, 35)], 3.0) | line([(36.5, 27), (36.5, 35)], 3.0)
    img = paint(img, down(head | staff | dome), CREAM); img = cut(img, base, down(cross))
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
    G = down(body | W | tail | horns)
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
    sp = line([(28, 31), (37, 31)], 2.0) | line([(30, 35), (37, 35)], 2.0) | line([(29, 5), (36, 5)], 2.0)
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
    mot = line([(2, 13), (8.5, 13)], 2.2) | line([(1, 21), (8, 21)], 2.2) | line([(3, 29), (9.5, 29)], 2.2)
    grd = line([(6, 36), (37, 36)], 2.0) | circle(8, 33, 1.3) | circle(12.5, 32.3, 0.9)
    img = paint(img, down(B | mot | grd), CREAM); img = paint(img, down(B & ~circle(22, 18, 12)), (170, 110, 110), 0.35)
    img = cut(img, base, down((cr | spin) & B) * 0.85)
    return img

def d_star_shield():        # Star Shield (phys. damage x0.8, regen) -> round shield bearing a star (dark red)
    base = clean_bg(src('IconSkill_SID_猛盾'), CREAM, 'diag'); img = base.copy()
    sh = circle(20, 20.5, 15); rim = ring(20, 20.5, 12.3, 1.2); st = star5(20, 21.5, 9.5, 0.45)
    img = paint(img, down(sh), CREAM); img = cut(img, base, down(rim | st) * 0.9)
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

def d_stern_finger():       # Stern Lecture (magic hit inflicts Silence) -> raised scolding index finger with emphasis lines (dark red)
    base = clean_bg(src('IconSkill_SID_入れ知恵'), CREAM, 'diag'); img = base.copy()
    fist = rrect(11, 19, 29, 34, 4.5) | poly([(13, 32), (27, 32), (26.5, 39), (13.5, 39)])
    finger = line([(15, 22), (15, 6)], 5.6)
    det = line([(19.5, 21), (28.5, 21)], 1.0) | line([(19.5, 25.5), (28.5, 25.5)], 1.0) | line([(19.5, 21), (19.5, 30)], 1.0) \
        | line(bez((11.5, 28), (17, 27.5), (21, 31)), 1.1) | line([(13.5, 33.8), (26.5, 33.8)], 1.0) | line([(15, 8.5), (15, 9)], 0.1)
    nail = rrect(13.2, 4.6, 16.8, 8.5, 1.5) & ~circle(15, 4.3, 2.8) if False else line([(13.6, 9.5), (16.4, 9.5)], 0.9)
    emph = tline([(22, 7.5), (28, 3.5)], 2.4, 1.6) | tline([(23, 13), (30, 12)], 2.4, 1.6)
    img = paint(img, down(fist | finger | emph), CREAM); img = cut(img, base, down((det | nail) & (fist | finger)) * 0.85)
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

def d_prayer_chant():       # Prayer Chant (Res up for all allies) -> beamed notes under a halo (generic red, Icon_System)
    base = clean_bg(src('IconSkill_Enemy^q'), CREAM, 'radial', thr=80, grow=2); img = base.copy()
    N_ = ell(12, 31, 4.6, 3.4, -20) | ell(28, 28, 4.6, 3.4, -20) | line([(15.8, 30), (15.8, 14)], 2.6) | line([(31.8, 27), (31.8, 11)], 2.6) \
        | poly([(14.5, 13), (33.1, 9.5), (33.1, 14.5), (14.5, 18)])
    halo = line(ellpts(10, 8, 6.5, 2.4, -8), 2.0)
    sp = star4(24, 22.5, 3.2, 0.25)
    G = down(N_ | halo | sp)
    img = paint(img, glow(G, 1.4), (90, 10, 10), 0.6); img = paint(img, G, CREAM)
    return img

def d_unbroken_core():      # Unbroken Core (survive at 1 HP) -> cut gem core with a gleam (grey-olive)
    base = clean_bg(src('IconSkill_SID_悪運＋'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    G = poly([(12, 7), (28, 7), (36, 15.5), (20, 36), (4, 15.5)])
    fac = line([(4.5, 15.5), (35.5, 15.5)], 1.2) | line([(12, 7.5), (15, 15.5), (20, 35)], 1.1) | line([(28, 7.5), (25, 15.5), (20, 35)], 1.1) \
        | line([(20, 7.5), (15, 15.5)], 1.0) | line([(20, 7.5), (25, 15.5)], 1.0)
    sp = star4(32, 6.5, 5.5, 0.18)
    img = paint(img, down(G), CREAM); img = cut(img, base, down(fac & G) * 0.85); img = paint(img, down(poly([(12, 7), (20, 7), (15, 15.5), (4, 15.5)]) & G), (255, 255, 245), 0.6)
    img = paint(img, down(sp), CREAM)
    return img

def d_play_hook():          # Play with Prey (hit: Mov-1 on foe; Canto) -> fishing hook on a swaying line (blue)
    base = clean2(src('IconSkill_SID_影晦まし'), CREAM, 'horiz', thr=70, grow=2); img = base.copy()
    hook = line([(24, 9), (24, 26)], 3.6) | line(ellpts(18, 26, 6, 6.5, 0, 0, 180, 40), 3.6) | line([(12, 26), (12, 20)], 3.2)
    hook |= poly([(12, 15), (16, 22.5), (12, 20.5), (8.5, 22.5)])
    eye = ring(24, 7, 2.6, 2.0)
    ln = line(bez((24, 4.5), (25, 2), (27, 1), (28, 0)), 1.4)
    sw = line(bez((31, 18), (34, 22), (34, 27), (31, 31)), 2.0) | line(bez((34.5, 15), (38, 21), (38, 28), (34.5, 34)), 1.6)
    img = paint(img, down(hook | eye | ln | sw), CREAM)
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

def d_riddler_mask():       # Riddler's Step (half damage, Lck) -> masquerade mask on a stick (grey-olive)
    base = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'radial', thr=70, grow=3); img = base.copy()
    M = poly(np.concatenate([bez((2, 10), (10, 14), (16, 12), (20, 14.5)), bez((20, 14.5), (24, 12), (30, 14), (38, 10)),
                             bez((38, 10), (37, 22), (31, 27), (24, 25)), bez((24, 25), (21.5, 24.5), (20.5, 22), (20, 22)),
                             bez((20, 22), (19.5, 22), (18.5, 24.5), (16, 25)), bez((16, 25), (9, 27), (3, 22), (2, 10))]))
    eyes = ell(12.5, 18.5, 4.2, 2.6, 12) | ell(27.5, 18.5, 4.2, 2.6, -12)
    stick = line(bez((33, 24), (32, 30), (30, 35), (27, 38.5)), 2.6)
    sp = star4(9, 33, 4.5, 0.2) | star4(18, 6, 3, 0.25)
    img = paint(img, down(M | stick | sp), CREAM); img = cut(img, base, down(eyes))
    return img

def d_kings_retinue():      # King's Retinue (Crit up with an ally near, Dex+3) -> crown above three retainers (dark red flame)
    base = clean_bg(src('IconSkill_SID_攻撃陣形'), CREAM, 'radial', thr=70, grow=2); img = base.copy()
    C = poly([(8, 21), (7, 9), (13.5, 15), (20, 6), (26.5, 15), (33, 9), (32, 21)]) | circle(7, 8, 2) | circle(20, 5, 2.2) | circle(33, 8, 2)
    band = line([(8.5, 18), (31.5, 18)], 1.1)
    P = np.zeros(GX.shape, bool)
    for x, s in ((9, 0.85), (20, 1.0), (31, 0.85)):
        P |= circle(x, 28 - (1 - s) * -1.5, 2.8 * s) | poly(np.concatenate([bez((x - 5 * s, 39), (x - 5 * s, 33), (x - 3 * s, 32), (x, 32)), bez((x, 32), (x + 3 * s, 32), (x + 5 * s, 33), (x + 5 * s, 39))]))
    img = paint(img, down(C | P), CREAM); img = cut(img, base, down(band & C) * 0.8)
    return img

def d_beckoner_embrace():   # Beckoner's Embrace (kill: full heal) -> arms wrapping around a heart (green)
    base = clean_bg(src('IconSkill_SID_破戒の法'), CREAM, 'diag', thr=70, grow=2); img = base.copy()
    H = heart(20, 19, 8.2)
    arms = tline(bez((17, 37), (3, 34), (2, 13), (11, 6.5)), 4.8, 2.6) | tline(bez((23, 37), (37, 34), (38, 13), (29, 6.5)), 4.8, 2.6)
    arms |= circle(11.5, 6.8, 2.3) | circle(28.5, 6.8, 2.3)
    sp = star4(20, 4.5, 3.4, 0.25)
    img = paint(img, down(H | arms | sp), CREAM)
    return img

DESIGNS = [('軽身回避＋２０', d_winged_boot), ('cls_フォートレス', d_bulwark_tower), ('cls_聖天翼兵', d_skyward_grace),
           ('cls_ザ・トライデント', d_trident_aegis), ('cls_ウァテス', d_curse_spool), ('cls_ハイエピタフ', d_arcane_saddle),
           ('逆掌', d_reversing_palm), ('ucls_ムウ', d_beast_paw), ('ucls_ゴライアス', d_colossus_hammer), ('ucls_ダンテ', d_endless_quill),
           ('ucls_サラン', d_sister_ward), ('ucls_ネイサン', d_bau_dive), ('ucls_アレキサンドラ', d_bucephalus_charge),
           ('ucls_ルルディヤー', d_golden_flurry), ('ucls_グザラン', d_on_a_roll), ('ucls_アウロラ', d_star_shield), ('ucls_ジュラ', d_glacier),
           ('ucls_クレオブロス', d_stern_finger), ('ucls_アナトリア', d_meridian_flame), ('祈りの歌', d_prayer_chant), ('不壊の核', d_unbroken_core),
           ('弄び', d_play_hook), ('ucls_チルネシュ', d_warden_volley), ('謎歩', d_riddler_mask), ('ucls_ダヤン', d_kings_retinue),
           ('ucls_ライラー', d_beckoner_embrace)]
