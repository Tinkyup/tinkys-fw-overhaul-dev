"""Owner 2026-12-06: "redesign all abilities' icons that used borrowed icons. The redesign should be on point and clear and
smooth"; pilot of 8 first (owner choice), each keeping the colour family / frame of the icon it borrowed ("Match source
family").
Method per icon: the borrowed icon's background with its picture removed (pixels near the symbol colour, plus a rim, refilled
from the unmasked pixels with the same key: diagonal stripe x-y, radial angle, ring radius, or vertical x), then a new symbol
drawn with an anti-aliased vector drawer (8x supersampling: polygons, thick polylines, circles, bezier curves) in the source's
own symbol colour. Writes previews only; the archive step is separate."""
import sys, struct, numpy as np
sys.path[:0] = ['/home/claude', '/home/claude/iconjob']
from bntxmerge import unsarc, textures
import bc7view
U = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/'
def load(a):
    d, doff, s, e = unsarc(U + a + '.arc.zst'); return {t.name.decode(): t for t in textures(bytes(d[doff + s:doff + e]))}
SK = load('Icon_Skill'); SY = load('Icon_System')
def src(name):
    t = SK.get(name) or SY.get(name); return np.array(bc7view.decode_any(t), float)
N = 40; SS = 8
# ---------------- vector drawer (coverage masks, 0..1, in 40x40 pixel space)
_g = (np.arange(N * SS) + 0.5) / SS; GX, GY = np.meshgrid(_g, _g)
def down(m): return m.reshape(N, SS, N, SS).mean((1, 3))
def poly(pts):
    pts = np.asarray(pts, float); inside = np.zeros(GX.shape, bool); n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        c = ((y0 > GY) != (y1 > GY)) & (GX < (x1 - x0) * (GY - y0) / ((y1 - y0) or 1e-9) + x0)
        inside ^= c
    return inside
def seg_d(x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy or 1e-9
    t = np.clip(((GX - x0) * dx + (GY - y0) * dy) / L, 0, 1); return np.hypot(GX - x0 - t * dx, GY - y0 - t * dy)
def line(pts, w):
    pts = np.asarray(pts, float); d = np.full(GX.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]): d = np.minimum(d, seg_d(x0, y0, x1, y1))
    return d <= w / 2
def tline(pts, w0, w1):   # tapered stroke, width w0 -> w1 along the points
    pts = np.asarray(pts, float); m = np.zeros(GX.shape, bool); n = len(pts) - 1
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts[:-1], pts[1:])):
        w = w0 + (w1 - w0) * (i + 0.5) / n; m |= seg_d(x0, y0, x1, y1) <= w / 2
    return m
def circle(cx, cy, r): return np.hypot(GX - cx, GY - cy) <= r
def ring(cx, cy, r, w): d = np.hypot(GX - cx, GY - cy); return (d <= r + w / 2) & (d >= r - w / 2)
def bez(p0, p1, p2, p3=None, n=40):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2))
    if p3 is None: return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2
    p3 = np.array(p3); return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
def star4(cx, cy, r, k=0.22):   # four-point sparkle
    pts = []
    for i in range(8):
        a = np.pi / 4 * i - np.pi / 2; rr = r if i % 2 == 0 else r * k; pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    return poly(pts)
def rot(pts, cx, cy, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); pts = np.asarray(pts, float) - (cx, cy)
    return pts @ np.array([[c, s], [-s, c]]) + (cx, cy)
# ---------------- background: remove the picture, refill along the source's own structure
def clean_bg(a, sym, key, thr=60, grow=2):
    rgb = a[..., :3]; m = np.sqrt(((rgb - sym) ** 2).sum(-1)) < thr
    lum = rgb.mean(-1); m |= lum > np.percentile(lum[a[..., 3] > 200], 97) - 5 if key != 'none' else False
    for _ in range(grow):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    yy, xx = np.mgrid[0:N, 0:N] + 0.5; cx = cy = N / 2
    K = {'diag': np.round(xx - yy), 'adiag': np.round(xx + yy), 'vert': np.round(xx), 'radial': np.round(np.degrees(np.arctan2(yy - cy, xx - cx)) / 6),
         'ring': np.round(np.hypot(xx - cx, yy - cy) * 1.5)}[key]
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
    # light smoothing of the refilled pixels only (along nothing in particular; 3x3 mean, 2 passes)
    for _ in range(2):
        p = np.pad(out[..., :3], ((1, 1), (1, 1), (0, 0)), mode='edge'); s = sum(p[dy:dy + N, dx:dx + N] for dy in range(3) for dx in range(3)) / 9
        out[..., :3] = np.where(m[..., None], s, out[..., :3])
    return out
def paint(img, cov, col, alpha=1.0):
    c = np.clip(cov, 0, 1)[..., None] * alpha; img[..., :3] = img[..., :3] * (1 - c) + np.array(col, float) * c
    return img
def glow(cov, r=1.5):   # soft halo from a coverage mask
    k = int(np.ceil(r * 2)); g = np.exp(-0.5 * (np.arange(-k, k + 1) / r) ** 2); g /= g.sum()
    p = np.pad(cov, k); p = np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), 1, p)
CREAM = (254, 236, 208)
# ---------------- the 8 pilot designs
def d_edge_mastery():      # Swordmaster: Spd+2, Crit+15 -> sword with a crit gleam and a slash arc (green radial)
    a = src('IconSkill_Sword^q'); img = clean_bg(a, CREAM, 'radial')
    R = lambda p: rot(p, 20, 21, 45)
    S = poly(R([(20, 2.5), (22.6, 6), (22.4, 26), (17.6, 26), (17.4, 6)]))
    S |= poly(R([(12.5, 26), (27.5, 26), (27.5, 28.6), (12.5, 28.6)]))
    S |= line(R([(20, 28.6), (20, 34)]), 2.8); S |= circle(*R([(20, 35.4)])[0], 2.0)
    groove = line(R([(20, 7), (20, 24)]), 0.8)
    sp = star4(10.5, 10.5, 7, 0.17) | star4(31, 30, 4, 0.22)
    img = paint(img, down(S | sp), CREAM); img = paint(img, down(groove), (120, 160, 140), 0.8)
    return img

def d_healing_wings():     # Caladrius: Mag+2, Res+2, Avo+10 -> spread wings with a healing sparkle (teal)
    a = src('IconSkill_SID_治癒の心得'); img = clean_bg(a, CREAM, 'ring')
    W = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        def X(x): return 20 + sgn * x
        top = bez((X(2.5), 22), (X(8), 10), (X(14), 7), (X(18.5), 6.5)); W |= tline(top, 3.4, 2.2)
        for i, (L, y0) in enumerate(((16.5, 11), (14.5, 15.5), (12, 20), (9, 24.5))):
            f = bez((X(3), 21 + i * 1.6), (X(L * 0.6), y0 + 5), (X(L), y0 + 3.5)); W |= tline(f, 3.4, 1.6)
    W |= circle(20, 22.5, 3.0)
    sp = star4(20, 11, 6, 0.22) | star4(28.5, 31, 3.5, 0.25) | star4(11.5, 31, 3.5, 0.25)
    img = paint(img, down(W | sp), CREAM)
    return img
def d_divinium_plating():  # Orchel: physical and magical damage x0.8 -> breastplate with a gleam (dark red)
    a = src('IconSkill_SID_猛盾'); img = clean_bg(a, CREAM, 'diag')
    body = poly(np.concatenate([[(11, 11), (16, 8.5)], bez((16, 8.5), (18, 12), (22, 12), (24, 8.5)), [(29, 11)],
                                bez((29, 11), (31, 20), (30, 28), (20, 35)), bez((20, 35), (10, 28), (9, 20), (11, 11))]))
    pl = poly(np.concatenate([bez((4, 15), (5, 8), (11, 6.5), (15.5, 8)), [(11.5, 16)], bez((11.5, 16), (8, 14), (6, 15), (4, 15))]))
    pr = poly(rot(np.concatenate([bez((4, 15), (5, 8), (11, 6.5), (15.5, 8)), [(11.5, 16)], bez((11.5, 16), (8, 14), (6, 15), (4, 15))]), 20, 20, 0) * [-1, 1] + [40, 0])
    A = body | pl | pr
    det = line([(20, 13), (20, 33)], 0.9) | line(bez((12.5, 19), (16, 22), (20, 22.5)), 0.9) | line(bez((27.5, 19), (24, 22), (20, 22.5)), 0.9) \
        | line(bez((13.5, 27), (16.5, 29.5), (20, 30)), 0.9) | line(bez((26.5, 27), (23.5, 29.5), (20, 30)), 0.9) \
        | line(bez((11.6, 16.2), (11, 13), (11.5, 11)), 0.9) | line(bez((28.4, 16.2), (29, 13), (28.5, 11)), 0.9)
    sp = star4(32, 30, 6.5, 0.18)
    img = paint(img, down(A), CREAM); img = paint(img, down(det & A), (120, 50, 45), 0.8); img = paint(img, down(sp), CREAM)
    return img

def d_quartermaster():     # Ursula: durability cost 0, Wt halved -> sword above an infinity sign (blue)
    a = src('IconSkill_SID_業師'); img = clean_bg(a, CREAM, 'adiag')
    R = lambda p: rot(p, 20, 15, -45)
    S = poly(R([(20, -2), (22.4, 1.5), (22.2, 17), (17.8, 17), (17.6, 1.5)]))
    S |= poly(R([(13, 17), (27, 17), (27, 19.4), (13, 19.4)]))
    S |= line(R([(20, 19.4), (20, 24)]), 2.6); S |= circle(*R([(20, 25.2)])[0], 1.8)
    t = np.linspace(0, 2 * np.pi, 160); r = 1 / (1 + np.sin(t) ** 2)
    inf = np.stack([22 + 11 * r * np.cos(t), 31 + 11 * r * np.sin(t) * np.cos(t)], 1)
    I = line(inf, 3.0)
    img = paint(img, down(S & ~line(inf, 5.6)), CREAM); img = paint(img, down(I), CREAM)
    return img

def d_whirlwind():         # Sirocco: magic follow-up, ignores terrain -> tornado (brown-red, vertical stripes)
    a = src('IconSkill_SID_鎧葬流'); img = clean_bg(a, CREAM, 'vert')
    T = np.zeros(GX.shape, bool)
    rows = [(6, 15, 3.0), (11.5, 12.5, 2.8), (17, 10, 2.6), (22.5, 7.5, 2.4), (27.5, 5.2, 2.2), (32, 3.2, 2.0)]
    for i, (y, hw, w) in enumerate(rows):
        cx = 20 + 2.5 * np.sin(i * 0.9)
        T |= line(bez((cx - hw, y + 1), (cx, y - 1.6), (cx + hw, y + 0.6)), w)
    T |= tline([(20 + 2.5 * np.sin(5 * 0.9), 33), (21.5, 36.5)], 2.0, 1.2)
    debris = circle(8, 22, 1.4) | circle(32.5, 15, 1.2) | circle(30, 28, 1.1)
    img = paint(img, down(T | debris), CREAM)
    return img
def d_devoted_tide():      # Devoted Tide: heals a third of the damage dealt -> wave curling around a heart (dark teal ring)
    a = src('IconSkill_SID_救世の光'); img = clean_bg(a, CREAM, 'ring', thr=70)
    Wv = poly(np.concatenate([bez((6, 32), (12, 30), (16, 22), (24, 18)), bez((24, 18), (33, 15), (35, 24), (29, 26)),
                              bez((29, 26), (26, 27), (25, 23), (28, 22)), bez((28, 22), (24, 21), (19, 28), (22, 33)),
                              [(34, 33), (34, 36), (6, 36)]]))
    hx, hy, hs = 15, 12.5, 6.2
    t = np.linspace(0, 2 * np.pi, 100); H = poly(np.stack([hx + hs * 16 * np.sin(t) ** 3 / 16, hy - hs * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1))
    drops = circle(26, 9, 1.4) | circle(31, 12, 1.0)
    img = paint(img, down(Wv | H | drops), CREAM)
    return img
def d_puppet_strings():    # Lyrah: magic hits inflict Confusion -> control bar with strings to a small puppet (map status style)
    a = src('OnMap_IconBadStatus_Confusion^q'); img = np.zeros_like(a)
    fill = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) > 120)][:, :3], 0); dark = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) < 60)][:, :3], 0)
    bar = line([(7, 7), (33, 7)], 3.2) | line([(20, 3), (20, 12)], 3.2)
    head = circle(20, 19.5, 3.4)
    body = poly([(17.2, 23), (22.8, 23), (24, 30.5), (16, 30.5)])
    arms = line([(17, 24), (11.5, 18.5)], 2.2) | line([(23, 24), (28.5, 18.5)], 2.2)
    legs = line([(18, 30), (16.5, 36)], 2.2) | line([(22, 30), (23.5, 36)], 2.2)
    strings = line([(8, 8), (11.5, 18.5)], 1.0) | line([(32, 8), (28.5, 18.5)], 1.0) | line([(20, 12), (20, 16)], 1.0)
    F = bar | head | body | arms | legs | strings
    O = F.copy()
    for _ in range(int(2.0 * SS)):
        g = O.copy(); g[1:] |= O[:-1]; g[:-1] |= O[1:]; g[:, 1:] |= O[:, :-1]; g[:, :-1] |= O[:, 1:]; O = g
    img[..., 3] = down(O) * 255; img[..., :3] = dark
    img = paint(img, down(F), fill)
    return img

def d_song_of_passion():   # Mana: Str/Mag up for allies -> music note with a flame (purple orb, combat art style)
    a = src('IconBlazeArts_HellPoint^q'); img = clean_bg(a, (255, 230, 240), 'ring', thr=110, grow=2)
    note = circle(13.5, 29, 4.2) | line([(17.2, 29), (17.2, 9)], 2.4) | tline(bez((17.2, 9), (23, 11), (24, 17)), 3.6, 1.6)
    t = np.linspace(0, 1, 50)
    fl = poly(np.concatenate([bez((27, 34), (21, 32), (21, 25), (25, 20)), bez((25, 20), (25.5, 23.5), (27, 24.5), (28, 23)),
                              bez((28, 23), (28.5, 19), (27, 16), (30, 12)), bez((30, 12), (31, 17), (35, 21), (34, 27)),
                              bez((34, 27), (33.5, 32), (30, 34), (27, 34))]))
    core = poly(np.concatenate([bez((27.5, 33), (25, 31), (26, 28), (28, 26)), bez((28, 26), (29, 28), (31, 28.5), (31, 31)), bez((31, 31), (30.5, 33), (29, 33.5), (27.5, 33))]))
    G = down(note | fl)
    img = paint(img, glow(G, 1.6) * 1.2, (255, 90, 160), 0.9); img = paint(img, G, (255, 236, 240)); img = paint(img, down(core), (255, 120, 150))
    return img

DESIGNS = [('Edge Mastery', 'IconSkill_Sword^q', d_edge_mastery), ('Healing Wings', 'IconSkill_SID_治癒の心得', d_healing_wings),
           ('Divinium Plating', 'IconSkill_SID_猛盾', d_divinium_plating), ('Quartermaster', 'IconSkill_SID_業師', d_quartermaster),
           ('Whirlwind', 'IconSkill_SID_鎧葬流', d_whirlwind), ('Devoted Tide', 'IconSkill_SID_救世の光', d_devoted_tide),
           ('Puppet Strings', 'OnMap_IconBadStatus_Confusion^q', d_puppet_strings), ('Song of Passion', 'IconBlazeArts_HellPoint^q', d_song_of_passion)]
def sheet(path, scale=4):
    rows = [[src(s) for _, s, _ in DESIGNS], [f() for _, _, f in DESIGNS]]
    canvas = [[(40, 40, 48, 255)] * (44 * len(DESIGNS)) for _ in range(84)]
    for r, row in enumerate(rows):
        for k, im in enumerate(row):
            im = np.clip(np.round(im), 0, 255)
            for y in range(N):
                for x in range(N):
                    p = im[y, x]; al = p[3] / 255; canvas[r * 44 + y][k * 44 + x] = tuple(int(p[c] * al + 40 * (1 - al)) for c in range(3)) + (255,)
    bc7view.png(path, canvas, scale)
if __name__ == '__main__':
    sheet(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/deliver195/icon redesign pilot.png', int(sys.argv[2]) if len(sys.argv) > 2 else 4)
