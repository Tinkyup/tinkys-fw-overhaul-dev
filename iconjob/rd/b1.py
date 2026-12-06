"""Batch b1 of the borrowed-icon redesign (owner 2026-12-06: "on point and clear and smooth", match source family)."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *
def ell(cx, cy, rx, ry, deg=0):
    a = np.radians(deg); dx, dy = GX - cx, GY - cy; u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a)
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1
def rrect(x0, y0, x1, y1, r):
    return (poly([(x0 + r, y0), (x1 - r, y0), (x1 - r, y1), (x0 + r, y1)]) | poly([(x0, y0 + r), (x1, y0 + r), (x1, y1 - r), (x0, y1 - r)])
            | circle(x0 + r, y0 + r, r) | circle(x1 - r, y0 + r, r) | circle(x0 + r, y1 - r, r) | circle(x1 - r, y1 - r, r))
def heart(hx, hy, hs):
    t = np.linspace(0, 2 * np.pi, 120)
    return poly(np.stack([hx + hs * np.sin(t) ** 3, hy - hs * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1))
def sword(cx, cy, L, deg, bw=4.4, guard=13):   # upright sword centred at (cx, cy), length L, rotated by deg
    R = lambda p: rot(np.asarray(p, float) + (cx - 20, cy - 20), cx, cy, deg)
    t = 20 - L / 2; g = t + L * 0.66
    S = poly(R([(20, t), (20 + bw / 2, t + 3.5), (20 + bw / 2, g), (20 - bw / 2, g), (20 - bw / 2, t + 3.5)]))
    S |= poly(R([(20 - guard / 2, g), (20 + guard / 2, g), (20 + guard / 2, g + 2.4), (20 - guard / 2, g + 2.4)]))
    S |= line(R([(20, g + 2.4), (20, t + L - 1.5)]), 2.6); S |= circle(*R([(20, t + L - 1.2)])[0], 1.8)
    return S
def flame(cx, by, h, w):   # teardrop flame, base centre (cx, by), height h, half-width w
    return poly(np.concatenate([bez((cx, by), (cx - w * 1.3, by - h * 0.05), (cx - w * 1.1, by - h * 0.55), (cx - w * 0.15, by - h)),
                                bez((cx - w * 0.15, by - h), (cx + w * 0.1, by - h * 0.7), (cx + w * 0.7, by - h * 0.62), (cx + w * 0.55, by - h * 0.85)),
                                bez((cx + w * 0.55, by - h * 0.85), (cx + w * 1.4, by - h * 0.5), (cx + w * 1.2, by - h * 0.05), (cx, by))]))
def fist(x0, y0, s=1.0):   # fist facing right, top-left (x0, y0), ~ 20 x 16 at s=1
    P = lambda x, y: (x0 + x * s, y0 + y * s)
    F = rrect(*P(0, 2), *P(13, 16), 3 * s)
    for i in range(4): F |= rrect(*P(10, i * 4), *P(20, i * 4 + 3.9), 1.9 * s)
    cuts = np.zeros(GX.shape, bool)
    for i in range(1, 4): cuts |= line([P(11, i * 4 - 0.05), P(20, i * 4 - 0.05)], 0.9 * s)
    thumb = rrect(*P(3, 9.5), *P(15, 13.3), 1.9 * s)
    cuts |= line([P(2.5, 9), P(15.5, 9)], 0.9 * s)
    return (F & ~cuts) | thumb
def hexagram(cx, cy, r):
    a = np.radians(np.arange(0, 360, 120) - 90); t1 = np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)
    t2 = np.stack([cx - r * np.cos(a), cy - r * np.sin(a)], 1)
    return line(np.vstack([t1, t1[:1]]), 2.6) | line(np.vstack([t2, t2[:1]]), 2.6)

def fin(img, cov):   # cream symbol with soft shading toward the background colour at the lower right (base-game look)
    m = cov > 0.5; bg = np.median(img[..., :3][m], 0) if m.any() else np.array(CREAM, float)
    img = paint(img, cov, CREAM); yy, xx = np.mgrid[0:N, 0:N] + 0.5
    return paint(img, cov * np.clip((xx + yy - 30) / 46, 0, 1) * 0.42, bg)
def dil(m, px):   # grow a supersampled mask by px pixels (for cut-out gaps)
    for _ in range(int(px * SS)):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def streak(p0, p1, w=2.6):   # long tapered motion streak, thin at p0, thick at p1
    return tline([p0, p1], 0.5, w)
def burst(cx, cy, r0, r1, n=10, deg=0):   # impact burst star
    pts = []
    for i in range(2 * n):
        a = np.radians(deg + 180 / n * i); r = r1 if i % 2 == 0 else r0; pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return poly(pts)

def d_prestige_flow():   # Avo+40, Atk+5 after a dodge -> martial artist swaying aside as a qi stream sweeps around
    img = clean_bg(src('IconSkill_FlowQigong^q'), CREAM, 'ring', thr=150, grow=3)
    F = circle(17, 9, 4.2) | poly([(12, 14), (21, 14), (24, 26), (14, 27)])
    F |= tline([(20.5, 15), (27, 18), (33, 15.5)], 3.8, 3.2) | circle(34, 15, 2.2)
    F |= tline([(12.5, 15), (8, 10), (9, 4)], 3.8, 3.2)
    F |= tline([(16, 26), (12, 33), (13, 40)], 5.2, 4.4) | tline([(22, 26), (29, 32), (34, 40)], 5.2, 4.4)
    eng = line([(14.5, 18), (21, 19.5)], 0.9)
    S = tline(bez((3, 36), (-2, 22), (8, 20), (12, 22)), 0.8, 4.0) | tline(bez((28, 4), (36, 4), (40, 10), (37, 26)), 4.0, 0.8)
    return fin(img, down(((F & ~eng) & ~dil(S, 1.0)) | S))

def d_underworld_echo():   # Hit/Avo-15 to foes in 2 spaces -> great crescent moon trailing a dark haze
    img = clean_bg(src('IconSkill_SID_闇呼び'), CREAM, 'ring', thr=110, grow=3)
    M = circle(17, 17, 15) & ~circle(26, 11, 13.5)
    craters = circle(9, 22, 1.6) | circle(13, 28.5, 1.2) | circle(6.5, 15, 1.0)
    H = tline(bez((40, 26), (30, 30), (22, 34), (8, 36)), 0.8, 3.4) | tline(bez((40, 33), (32, 36), (26, 38.5), (16, 39.5)), 0.8, 2.8) \
        | tline(bez((38, 19), (32, 21), (28, 24), (24, 25)), 0.6, 2.0)
    sp = star4(30, 8, 6, 0.18) | star4(35.5, 15.5, 3, 0.25)
    return fin(img, down(((M & ~craters) & ~dil(H, 0.9)) | H | sp))

def d_mounted_archery():   # Bow Knight: Spd+2, Hit+10 -> horse head in profile with an arrow flying past
    img = clean_bg(src('IconSkill_SID_車上の弓術'), CREAM, 'radial', thr=120, grow=3)
    Hh = poly(np.concatenate([[(25, 10), (28.5, 13.5)], bez((28.5, 13.5), (34, 17), (36.5, 26), (36.5, 37)), [(20, 37)],
                              bez((20, 37), (20.5, 32), (19.5, 29), (16.5, 27)), bez((16.5, 27), (14, 29.5), (11, 30), (8, 29)),
                              bez((8, 29), (5.5, 28), (5, 25.5), (6.5, 24)), bez((6.5, 24), (10, 19.5), (15, 14.5), (21.5, 12.5))]))
    Hh |= poly([(20.5, 13.5), (24.5, 3.5), (28.5, 13.5)]) | poly([(24, 13), (28, 4.5), (30, 14.5)])
    cut = circle(19, 17.5, 1.4) | line([(24.2, 13.6), (27.8, 5)], 0.9) | circle(8.6, 26, 0.9) | line(bez((28, 15), (32.5, 19), (33.5, 27), (33.5, 37)), 1.0)
    ax = line([(36, 5.5), (8, 5.5)], 2.2) | poly([(2, 5.5), (9.5, 1.5), (9.5, 9.5)])
    fl = line([(31, 5.5), (35, 2)], 1.6) | line([(31, 5.5), (35, 9)], 1.6) | line([(34, 5.5), (38, 2)], 1.6) | line([(34, 5.5), (38, 9)], 1.6)
    gap = line([(37, 5.5), (2, 5.5)], 6.0)
    return fin(img, down((Hh & ~cut & ~gap) | ax | fl))

def d_orichalcum_drive():   # Orichaldia: Str+2, Spd+2 -> winged spearhead charging, with speed lines
    img = clean_bg(src('IconSkill_SID_黄金騎走'), CREAM, 'vert', thr=70)
    R = lambda p: rot(p, 20, 20, 45)
    blade = poly(R(np.concatenate([bez((20, -1), (25.5, 5), (28, 11), (26, 17)), [(20, 22)], bez((14, 17), (12, 11), (14.5, 5), (20, -1))])))
    rib = line(R([(20, 4), (20, 19)]), 1.1)
    shaft = line(R([(20, 22), (20, 39)]), 3.6) | poly(R([(16, 21.5), (24, 21.5), (23, 25.5), (17, 25.5)]))
    wing = np.zeros(GX.shape, bool)
    for (x1, y1, w) in ((4, 17, 4.6), (4.5, 23.5, 4.2), (7, 29.5, 3.6), (11, 33.5, 3.0)): wing |= tline(R(bez((18.5, 24), (12, y1 - 2), (x1, y1))), w, 1.6)
    sp = streak((0, 34), (10, 24), 2.6) | streak((5, 40), (16, 30), 2.6) | streak((0, 25), (5, 20), 1.8) | star4(8, 8, 4.5, 0.2)
    return fin(img, down((blade & ~rib) | shaft | wing | sp))

def d_divine_channel():   # The Avatar: Mag+3, Res+3 -> two cupped hands raising a radiant orb
    img = clean_bg(src('IconSkill_SID_魔力増幅'), CREAM, 'radial', thr=70)
    Hd = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        X = lambda x: 20 + sgn * x
        palm = poly(np.concatenate([[(X(1), 26)], bez((X(1), 26), (X(6), 27), (X(12), 23), (X(16), 18)), [(X(17.5), 19.5)],
                                    bez((X(17.5), 19.5), (X(15), 26), (X(13), 32), (X(10), 40)), [(X(2), 40)], [(X(1), 34)]]))
        thumb = tline([(X(12), 24), (X(14), 18.5)], 3.4, 2.6)
        Hd |= palm | thumb
    fing = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        for k in (0, 1, 2): fing |= line(bez((20 + sgn * (4 + k * 3.4), 27.2 - k * 1.4), (20 + sgn * (6 + k * 3.6), 30), (20 + sgn * (6 + k * 3.5), 33)), 0.85)
    fing |= line([(20, 27), (20, 40)], 1.0)
    orb = circle(20, 13.5, 6.2)
    rays = np.zeros(GX.shape, bool)
    for d in range(-180, 1, 30):
        c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); rays |= tline([(20 + 8.5 * c, 13.5 + 8.5 * s), (20 + 14.5 * c, 13.5 + 14.5 * s)], 2.4, 0.6)
    img = paint(img, glow(down(orb), 2.2) * 1.3, CREAM, 0.7)
    return fin(img, down((Hd & ~fing) | (orb & ~ring(20, 13.5, 4.2, 0.9)) | rays))

def d_trampling_march():   # Elephant Rider: HP+10, Def+3 -> armoured war elephant head, ears spread, trunk down
    img = clean_bg(src('IconSkill_SID_戦象の装脚'), CREAM, 'radial', thr=70, grow=3)
    head = ell(20, 14, 9, 10.5); ears = ell(6.5, 15, 8, 12, -10) | ell(33.5, 15, 8, 12, 10)
    gap = ell(20, 14, 10.6, 12) & ~head
    trunk = tline(bez((20, 20), (19, 31), (19, 37), (21, 41)), 8, 5)
    tc = tline(bez((15, 23), (13, 29), (9, 32)), 3.2, 1.6); tc2 = tline(bez((25, 23), (27, 29), (31, 32)), 3.2, 1.6)
    tgap = dil(tc | tc2, 1.0)
    eyes = ell(14.5, 14.5, 1.2, 1.6) | ell(25.5, 14.5, 1.2, 1.6)
    plate = line([(20, 4.5), (25.5, 10.5), (20, 17), (14.5, 10.5), (20, 4.5)], 0.9) | circle(20, 10.8, 1.3)
    earl = line(bez((3.5, 8), (1.5, 15), (4, 24)), 0.9) | line(bez((36.5, 8), (38.5, 15), (36, 24)), 0.9)
    ridges = line([(17.5, 27.5), (21.5, 27.5)], 0.8) | line([(17.5, 31), (21.5, 31)], 0.8) | line([(18, 34.5), (22, 34.5)], 0.8)
    A = (((ears & ~gap) | head | trunk) & ~eyes & ~plate & ~earl & ~ridges & ~(tgap & ~trunk & ~head)) | tc | tc2
    return fin(img, down(A))

def d_wheel_fury():   # Charioteer: Str+2, Def+2, Hit+10 -> spiked chariot wheel tearing forward with long streaks
    img = clean_bg(src('IconSkill_Rush^q'), CREAM, 'radial', thr=70, grow=3)
    cx, cy = 25, 19
    W = ring(cx, cy, 12.5, 4.0) | circle(cx, cy, 4.2) | poly([(cx + 3.5, cy - 1.6), (cx + 10, cy), (cx + 3.5, cy + 1.6)])
    for d in range(0, 360, 45): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); W |= tline([(cx + 3 * c, cy + 3 * s), (cx + 11 * c, cy + 11 * s)], 2.8, 1.8)
    hub = circle(cx, cy, 1.5) | ring(cx, cy, 12.5, 0.8)
    S = streak((1, 9), (13, 11), 3.0) | streak((0, 18), (11, 19), 3.4) | streak((1, 27), (13, 26), 3.0) | streak((6, 34.5), (24, 33.5), 2.6)
    dust = circle(33, 35, 2.2) | circle(37, 33, 1.6) | circle(29.5, 37, 1.5)
    return fin(img, down((W & ~hub) | S | dust))

def d_duelists_read():   # Battlemaster (Maxim): Avo after a kill, no counter -> two duelling swords crossing with a clash flare
    img = clean_bg(src('IconSkill_SID_影晦まし'), CREAM, 'radial', thr=100, grow=3)
    A = sword(20, 20, 44, 45, 5.0, 13) | sword(20, 20, 44, -45, 5.0, 13)
    fuller = line(rot([(20, 2), (20, 11)], 20, 20, 45), 1.0) | line(rot([(20, 2), (20, 11)], 20, 20, -45), 1.0)
    fl = star4(20, 12.5, 6.5, 0.18)
    return fin(img, down((A & ~fuller & ~dil(fl, 0.8)) | fl))

def d_crowds_roar():   # Battlemaster (Noctula): the arena crowd confuses foes -> great curved war horn sounding
    img = clean_bg(src('IconSkill_SID_舞台演出家'), CREAM, 'vert', thr=100, grow=3)
    c = bez((4, 33), (16, 41), (30, 34), (27, 13), n=80); d = np.gradient(c, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1); w = (1.4 + 5.2 * np.linspace(0, 1, len(c)) ** 1.6)[:, None]
    Hn = poly(np.concatenate([c + nrm * w, (c - nrm * w)[::-1]]))
    e = c[-1]; ang = np.degrees(np.arctan2(nrm[-1, 1], nrm[-1, 0]))
    bell = ell(e[0], e[1], 8.0, 3.0, ang); mouth = ell(e[0] + d[-1, 0] * 0.4, e[1] + d[-1, 1] * 0.4, 5.6, 1.6, ang)
    bands = np.zeros(GX.shape, bool)
    for t in (0.28, 0.55, 0.78):
        i = int(t * (len(c) - 1)); bands |= line([c[i] + nrm[i] * (w[i, 0] + 1), c[i] - nrm[i] * (w[i, 0] + 1)], 1.0)
    mp = circle(4, 33, 2.2)
    W = np.zeros(GX.shape, bool)
    for (a, L) in ((-120, 9), (-90, 10), (-60, 9)):
        c0, s0 = np.cos(np.radians(a)), np.sin(np.radians(a)); W |= tline([(e[0] + 6.5 * c0, e[1] + 6.5 * s0), (e[0] + (6.5 + L) * c0, e[1] + (6.5 + L) * s0)], 2.8, 0.6)
    sp = star4(8, 9, 5, 0.2)
    return fin(img, down(((Hn | bell | mp) & ~mouth & ~bands) | W | sp))

def d_palma_bulwark():   # Castle Knight (Jasmine): heals after combat, effective vs cavalry -> heater shield with a heart crest
    img = clean_bg(src('IconSkill_SID_女神の恩寵'), CREAM, 'ring', thr=70, grow=3)
    def outline(k):   # shield outline shrunk by k px
        return np.concatenate([bez((5 + k, 4 + k), (13, 6.5 + k), (27, 6.5 + k), (35 - k, 4 + k)), bez((35 - k, 4 + k), (36 - k, 21), (31 - k * 0.7, 32 - k * 0.5), (20, 39 - k * 1.3)),
                               bez((20, 39 - k * 1.3), (9 + k * 0.7, 32 - k * 0.5), (4 + k, 21), (5 + k, 4 + k))])
    Sh = poly(outline(0)); groove = line(outline(2.8), 1.0)
    rivets = circle(9.5, 10, 0.9) | circle(30.5, 10, 0.9) | circle(20, 33.8, 0.9)
    sp = star4(33, 6, 6, 0.16)
    return fin(img, down((Sh & ~groove & ~rivets & ~heart(20, 20.5, 8) & ~dil(sp, 0.8)) | sp))

def d_shepherds_mercy():   # Sentinel (Urtand): Rng+1 healing, regen -> shepherd's crook glowing with healing light
    img = clean_bg(src('IconSkill_SID_無事の祈り＋'), CREAM, 'ring', thr=70, grow=4)
    C = tline([(17, 40), (23, 14)], 4.6, 3.8) | tline(bez((23, 14), (26, 1), (11, -1), (10, 9)), 3.8, 3.0) | circle(10.3, 9.6, 2.2)
    bands = line([(16.5, 28), (22, 29.4)], 1.0) | line([(17.4, 25), (22.8, 26.4)], 1.0)
    img = paint(img, glow(down(circle(16, 7, 5)), 2.5) * 1.4, CREAM, 0.6)
    sp = star4(30, 21, 7.5, 0.18) | star4(8, 26, 4.5, 0.22) | star4(33, 34, 3.5, 0.25)
    S = tline(bez((36, 4), (34, 9), (34, 12), (36, 15)), 0.6, 2.0)
    return fin(img, down((C & ~bands) | sp | S))

def d_raiders_advance():   # Bow Knight (Kiroika): ignores terrain -> arrow streaking over mountain peaks
    img = clean_bg(src('IconSkill_SID_猪突猛進'), CREAM, 'diag', thr=70, grow=3)
    Mt = poly([(0, 40), (0, 32), (9, 22), (15, 29), (25, 16), (40, 34), (40, 40)])
    snow = poly([(25, 16), (29.5, 21.5), (27.5, 20.5), (25.5, 23), (23.5, 20.5), (21.5, 21.5)]) | poly([(9, 22), (12, 25.5), (10, 25), (8.5, 26.5), (6.5, 25)])
    d = np.array([1, -0.62]); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); tip = np.array([38, 4])
    A = line([tip - d * 32, tip - d * 6], 3.0) | poly([tip, tip - d * 9 + n * 4.6, tip - d * 9 - n * 4.6])
    for k in (-1, 1): A |= poly([tip - d * 26, tip - d * 33 + n * 4.2 * k, tip - d * 36 + n * 4.2 * k, tip - d * 30])
    S = streak(tuple(tip - d * 42 + n * 6), tuple(tip - d * 16 + n * 5), 2.2) | streak(tuple(tip - d * 40 - n * 6.5), tuple(tip - d * 20 - n * 5.5), 2.2)
    G = dil(A | S, 1.0)
    return fin(img, down(((Mt & ~snow) & ~G) | A | S))

def d_desert_ghost():   # Shadow Seeker (Nuzzo): silence, light terrain cost -> hooded desert wraith in a sand wind
    img = clean_bg(src('IconSkill_SID_影晦まし'), CREAM, 'radial', thr=100, grow=3)
    Hd = poly(np.concatenate([bez((22, 2), (12, 4), (9, 14), (9, 22)), bez((9, 22), (6, 28), (2, 33), (1, 40)), [(39, 40)],
                              bez((39, 40), (38, 32), (33, 27), (31, 22)), bez((31, 22), (32, 12), (30, 5), (22, 2))]))
    face = poly(np.concatenate([bez((20, 8), (14, 9), (13, 17), (15, 24)), bez((15, 24), (18, 26), (22, 26), (25, 24)), bez((25, 24), (27, 17), (26, 9), (20, 8))]))
    eyes = poly([(15.5, 16), (19, 17.2), (18.6, 18.6), (16, 17.8)]) | poly([(24.5, 16), (21, 17.2), (21.4, 18.6), (24, 17.8)])
    folds = line(bez((20, 26), (19, 32), (20, 40)), 1.0) | line(bez((12, 27), (10, 33), (9, 40)), 1.0) | line(bez((28, 27), (30, 33), (31, 40)), 1.0)
    W = tline(bez((0, 31), (12, 27), (26, 35), (40, 30)), 0.6, 3.0)
    A = ((Hd & ~face & ~folds) | eyes) & ~dil(W, 0.9) | W
    return fin(img, down(A))

def d_field_marshal():   # Great Knight (Krapka): Hit+10, Atk+2 aura -> great swallowtail command banner in the wind
    img = clean_bg(src('IconSkill_SID_攻撃陣形＋'), CREAM, 'radial', thr=70, grow=3)
    P = tline([(8, 6), (8, 40)], 3.0, 3.6) | poly([(8, 0), (10.8, 4.5), (8, 7), (5.2, 4.5)])
    xs = np.linspace(9.5, 39, 50); wv = lambda x: 2.4 * np.sin((x - 9.5) / 29.5 * 2 * np.pi)
    F = poly(np.concatenate([np.stack([xs, 7 + wv(xs)], 1), [(30, 16.5)], np.stack([xs[::-1], 26 + wv(xs[::-1])], 1)]))
    folds = line(bez((19, 9), (17.5, 15), (19, 21)), 1.0)
    crest = star4(15.5, 16.5, 6.5, 0.32)
    S = streak((40, 31), (24, 33), 2.2) | streak((40, 37), (28, 38), 1.8)
    return fin(img, down(P | (F & ~folds & ~crest) | S))

def d_flame_warden():   # Caladrius (Kai): effective vs undead, magic damage 70% -> wrapped torch with a blazing holy flame
    img = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70, grow=3)
    R = lambda p: rot(p, 20, 22, -20)
    T = poly(R([(16.5, 23), (23.5, 23), (21.5, 42), (18.5, 42)])) | poly(R([(13.5, 18), (26.5, 18), (25, 25), (15, 25)]))
    wraps = line(R([(13.8, 20.3), (26.2, 20.3)]), 0.9) | line(R([(14.4, 22.8), (25.6, 22.8)]), 0.9) | line(R([(17, 29), (23, 31)]), 0.9) | line(R([(17.6, 34), (22.6, 36)]), 0.9)
    Fl = flame(17.5, 19, 20, 9); inner = flame(17.5, 18, 9, 3.6)
    img = paint(img, glow(down(Fl), 2.4) * 1.2, CREAM, 0.6)
    sp = star4(31, 9, 5, 0.2) | star4(6, 29, 3.5, 0.25) | circle(27, 3.5, 1.1) | circle(9, 6, 0.9)
    return fin(img, down((T & ~wraps) | (Fl & ~inner) | sp))

def d_upstage():   # Wiseman (Olympia): Confusion, survives at 1 HP -> caped performer flinging out a cloak under a beam of light
    img = clean_bg(src('IconSkill_SID_至高の閃き'), CREAM, 'diag', thr=70, grow=3)
    img = paint(img, down(poly([(15, -1), (25, -1), (36, 40), (4, 40)])), CREAM, 0.16)
    head = circle(20, 10.5, 4.0)
    cape = poly(np.concatenate([[(16.5, 15.5), (23.5, 15.5)], bez((23.5, 15.5), (30, 13), (36, 9), (39, 6)), bez((39, 6), (36, 18), (33, 28), (37, 40)),
                                [(3, 40)], bez((3, 40), (7, 28), (4, 18), (1, 6)), bez((1, 6), (4, 9), (10, 13), (16.5, 15.5))]))
    folds = line(bez((14, 18), (11, 27), (11, 40)), 1.0) | line(bez((26, 18), (29, 27), (29, 40)), 1.0) | line(bez((20, 20), (20, 30), (20, 40)), 1.0)
    collar = line([(15.5, 15.6), (20, 18.5), (24.5, 15.6)], 1.0)
    sp = star4(33, 30, 4, 0.22) | star4(7, 30, 3, 0.25)
    return fin(img, down(head | (cape & ~folds & ~collar) & ~dil(sp, 0.7) | sp))

def d_iron_palm():   # The Godhand (Ron): at least 8 damage, no follow-up taken -> open palm thrust bursting with force
    img = clean_bg(src('IconSkill_SID_抑えつけ＋'), CREAM, 'radial', thr=70, grow=3)
    R = lambda p: rot(np.asarray(p, float) * 1.1 - (2, 4), 20, 20, 35)
    Hd = poly(R([(12, 17), (28, 17), (28, 30), (25, 36), (24, 48), (14, 48), (13, 36), (12, 30)])) | circle(*R([(16, 30)])[0], 4.9) | circle(*R([(24, 30)])[0], 4.9)
    for x, top in ((14, 7), (18.3, 4), (22.6, 4.5), (26.4, 8)): Hd |= line(R([(x, top), (x, 20)]), 4.2)
    Hd |= tline(R([(13.5, 28), (7, 19.5)]), 5.0, 4.0)
    cut = line(R([(16.15, 4), (16.15, 18)]), 0.9) | line(R([(20.45, 4), (20.45, 18)]), 0.9) | line(R([(24.5, 4), (24.5, 18)]), 0.9) | line(R([(14, 46), (24, 46)]), 0.9)
    crease = line(R(bez((15, 27), (19, 25), (24, 28))), 0.9)
    c = R([(20, 18)])[0]; rays = np.zeros(GX.shape, bool)
    for dd in range(-90, 181, 30):
        co, si = np.cos(np.radians(dd - 55)), np.sin(np.radians(dd - 55)); rays |= tline([(c[0] + 14 * co, c[1] + 14 * si), (c[0] + 22 * co, c[1] + 22 * si)], 2.6, 0.6)
    return fin(img, down((Hd & ~cut & ~crease) | (rays & ~dil(Hd, 1.2))))

def d_coiled_strike():   # The Eternal (Tahounia): counter at any range -> great serpent coiled and rearing to strike
    img = clean_bg(src('IconSkill_SID_戦神の眼'), CREAM, 'ring', thr=70, grow=3)
    th = np.linspace(0.3, 2.3 * np.pi, 140); r = 2.5 + th * 2.0
    sp = np.stack([16 + r * np.cos(th), 29 + r * 0.62 * np.sin(th)], 1)
    S = tline(sp, 3.0, 7.0)
    end = sp[-1]; neck = bez(end, (end[0] + 10, end[1] - 2), (33, 17), (27, 12)); S |= tline(neck, 7.0, 5.0)
    head = poly(np.concatenate([bez((29, 15), (24, 13), (16, 9), (11, 7.5)), [(12, 4.5)], bez((12, 4.5), (18, 1.5), (27, 1.5), (32, 7))]))
    jaw = poly([(12, 8), (22, 11), (15, 13)])
    mouth = poly([(11, 7.6), (21, 9.6), (21, 10.6), (12, 8.6)])
    eye = ell(24.5, 5.5, 1.5, 1.0)
    belly = line(neck[8:], 0.9) & ~dil(head, 0.5)
    gap = dil(S, 0) & False
    return fin(img, down((S | head | jaw) & ~eye & ~mouth & ~belly))

def d_elephants_weight():   # Elephant Rider (Theodora): strikes first on enemy phase, Bld+5 -> armoured war elephant charging
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70, grow=3)
    body = ell(25, 21, 13, 10.5); head = ell(11.5, 17, 7.5, 8.5)
    trunk = tline(bez((7, 20), (2, 17), (2, 9), (5.5, 5)), 5.0, 2.6)
    legs = rrect(12, 24, 19, 39, 2) | rrect(30, 24, 37, 40, 2) | rrect(21, 27, 27, 38, 2)
    tusk = tline(bez((9, 23), (5, 26), (1, 24)), 2.8, 1.2); tgap = dil(tusk, 0.9)
    ear = line(bez((16, 11), (21, 15), (19, 25), (15, 25)), 1.0)
    eye = circle(9.5, 14.5, 1.1)
    howdah = line(bez((18, 11), (25, 13), (32, 12)), 1.0) | line([(21, 12.2), (21, 20)], 0.9) | line([(29, 12.6), (29, 20)], 0.9) | line(bez((18, 20), (25, 22), (34, 19)), 1.0)
    legcut = line([(19.5, 26), (19.5, 39)], 1.0) | line([(29.5, 26), (29.5, 40)], 1.0)
    E = (body | head | trunk | legs) & ~ear & ~eye & ~howdah & ~legcut & ~(tgap & ~head)
    D = streak((40, 33), (36, 37), 2.4) | circle(39, 28, 1.3)
    return fin(img, down(E | tusk | D))

def d_gladiators_finish():   # Swordmaster (Gladius): crit +12, heal on kill -> short sword inside a victor's laurel
    img = clean_bg(src('IconSkill_SID_直撃'), CREAM, 'diag', thr=70, grow=3)
    S = sword(20, 19, 36, 0, 6.0, 14) & ~line([(20, 4.5), (20, 20)], 1.1)
    L = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        c = bez((20 + sgn * 5, 36), (20 + sgn * 17, 33), (20 + sgn * 17, 15), (20 + sgn * 11, 5), n=60); L |= tline(c, 2.2, 1.4)
        for k, i in enumerate((14, 24, 34, 44, 54)):
            p = c[i]; d = c[i + 1] - c[i - 1]; ang = np.degrees(np.arctan2(d[1], d[0]))
            for side in (-1, 1):
                if k == 4 and side == -1: continue
                nx, ny = -d[1] / np.hypot(*d), d[0] / np.hypot(*d)
                L |= ell(p[0] + side * nx * 2.4, p[1] + side * ny * 2.4, 3.2, 1.5, ang - side * 35)
    return fin(img, down(S | L))
def d_furnace_heart():   # Def/Res x1.5 after combat -> great heart with a blazing core and rising embers
    img = clean_bg(src('IconSkill_SID_速さの呪縛'), CREAM, 'radial', thr=70, grow=3)
    Hh = heart(20, 21, 18.5); Fl = flame(20, 34, 20, 7.2); inner = flame(20, 33, 8, 3.0)
    rim = line(np.stack([20 + 15.5 * np.sin(np.linspace(0, 2 * np.pi, 120)) ** 3,
                         21 - 15.5 * (13 * np.cos(np.linspace(0, 2 * np.pi, 120)) - 5 * np.cos(2 * np.linspace(0, 2 * np.pi, 120)) - 2 * np.cos(3 * np.linspace(0, 2 * np.pi, 120)) - np.cos(4 * np.linspace(0, 2 * np.pi, 120))) / 16], 1), 0.9)
    em = circle(31, 4, 1.2) | circle(35.5, 8, 0.9) | circle(5, 6, 1.0)
    return fin(img, down((Hh & ~Fl & ~(rim & ~dil(Fl, 0.8))) | inner | em))

def d_price_in_flesh():   # follow-up when foe strikes first -> blade dripping blood after the clash
    img = clean_bg(src('IconSkill_SID_血の騒ぎ'), CREAM, 'diag', thr=70, grow=3)
    R = lambda p: rot(p, 20, 20, -140)
    B = poly(R([(20, -6), (25, 0), (25, 27), (15, 27), (15, 0)]))
    B |= poly(R([(9, 27), (31, 27), (31, 30.5), (9, 30.5)])) | line(R([(20, 30.5), (20, 40)]), 3.4)
    fuller = line(R([(20, 0), (20, 24)]), 1.2)
    def drop(x, y, s): return poly(np.concatenate([bez((x, y - 2.6 * s), (x + 1.2 * s, y - 0.6 * s), (x + 1.6 * s, y + 0.4 * s), (x + 1.4 * s, y + 1.1 * s)),
                                                bez((x + 1.4 * s, y + 1.1 * s), (x + 1 * s, y + 2.1 * s), (x - 1 * s, y + 2.1 * s), (x - 1.4 * s, y + 1.1 * s)),
                                                bez((x - 1.4 * s, y + 1.1 * s), (x - 1.6 * s, y + 0.4 * s), (x - 1.2 * s, y - 0.6 * s), (x, y - 2.6 * s))]))
    D = drop(9, 31, 2.6) | drop(16, 36.5, 1.7) | drop(4, 22, 1.5)
    S = tline(bez((38, 30), (30, 26), (24, 30), (19, 39)), 0.6, 2.6)
    return fin(img, down((B & ~fuller & ~dil(S, 0.8)) | D | S))

def d_wrathful_visage():   # swaps Str/Mag, follow-up -> horned wrathful guardian face wreathed in flame
    img = clean_bg(src('IconSkill_SID_ピュトーンの流儀'), CREAM, 'diag', thr=70, grow=3)
    F = ell(20, 25, 14, 15)
    horns = poly(np.concatenate([bez((8, 18), (3, 11), (2, 5), (4, -1)), bez((4, -1), (7, 6), (11, 9), (15, 12))])) \
        | poly(np.concatenate([bez((32, 18), (37, 11), (38, 5), (36, -1)), bez((36, -1), (33, 6), (29, 9), (25, 12))]))
    fl = poly([(14, 12), (15, 5), (17.5, 9), (20, 1), (22.5, 9), (25, 5), (26, 12)])
    eyes = poly([(9, 19), (18, 23), (17, 26), (10.5, 23.5)]) | poly([(31, 19), (22, 23), (23, 26), (29.5, 23.5)])
    brow = line(bez((15, 15.5), (18, 17), (20, 19)), 0.9) | line(bez((25, 15.5), (22, 17), (20, 19)), 0.9) | line([(20, 13.5), (20, 17.5)], 0.9)
    mouth = poly([(10.5, 30), (29.5, 30), (27, 37), (13, 37)])
    fangs = poly([(13.5, 30), (17, 30), (15.2, 35)]) | poly([(23, 30), (26.5, 30), (24.8, 35)])
    return fin(img, down((F | horns | fl) & ~eyes & ~brow & ~(mouth & ~fangs)))

def d_chief_scholar():   # Mag+5 to allies -> great open tome blazing with light
    img = clean_bg(src('IconSkill_SID_魔力増幅'), CREAM, 'radial', thr=70)
    Lp = poly(np.concatenate([bez((19.2, 20), (13, 16), (6, 16.5), (1, 19.5)), [(1, 37)], bez((1, 37), (7, 34), (13, 34.5), (19.2, 38.5))]))
    Rp = poly(np.concatenate([bez((20.8, 20), (27, 16), (34, 16.5), (39, 19.5)), [(39, 37)], bez((39, 37), (33, 34), (27, 34.5), (20.8, 38.5))]))
    lines = np.zeros(GX.shape, bool)
    for k in range(4):
        y = 22.8 + k * 3.3; lines |= line(bez((4, y), (10, y - 2), (16.5, y + 0.6)), 0.9) | line(bez((23.5, y + 0.6), (30, y - 2), (36, y)), 0.9)
    edge = line(bez((1, 37), (7, 34), (13, 34.5), (19.2, 38.5)), 0.0)
    rays = np.zeros(GX.shape, bool)
    for d in range(-160, -19, 20):
        c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); rays |= tline([(20 + 7 * c, 17 + 7 * s), (20 + 17 * c, 17 + 17 * s)], 2.4, 0.6)
    img = paint(img, glow(down(circle(20, 16, 5)), 2.5) * 1.5, CREAM, 0.7)
    sp = star4(20, 9, 6.5, 0.2)
    return fin(img, down(((Lp | Rp) & ~lines) | (rays & ~dil(sp, 0.8)) | sp))

def d_sucker_punch():   # War Monk (Hyoushi): strikes first on enemy phase -> monk lunging into a straight punch
    img = clean_bg(src('IconSkill_SID_後の先'), CREAM, 'diag', thr=70, grow=3)
    F = circle(14, 9.5, 4.0) | poly([(10, 13.5), (19, 13), (21, 25), (12, 26)])
    F |= tline([(18, 15.5), (30, 14.5)], 4.2, 3.6) | rrect(28.5, 11, 35.5, 18.5, 2.4)
    F |= tline([(11.5, 15.5), (6.5, 20), (10, 23)], 3.6, 3.0)
    F |= tline([(19.5, 24), (27, 30), (27, 40)], 5.2, 4.2) | tline([(13, 25), (7, 32), (0, 38)], 5.2, 4.0)
    eng = line([(31.5, 11.5), (31.5, 15)], 0.8) | line([(33.8, 11.8), (33.8, 15)], 0.8) | line([(13, 17), (18, 18.5)], 0.9) | line([(11, 19.5), (19.5, 21)], 0.0)
    B = burst(38, 15, 2.5, 6.5, 8, 0) & ~dil(rrect(28.5, 11, 35.5, 18.5, 2.4), 0.8)
    S = streak((0, 7), (9, 12), 2.2) | streak((24, 23), (37, 24), 2.4) | streak((22, 7.5), (34, 8), 2.0)
    return fin(img, down((F & ~eng) | B | (S & ~dil(F, 0.8))))

def d_steward_of_solomon():   # Wiseman (Orpheus): allies cannot suffer crits, no silence -> King Solomon's crown set with his seal
    img = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'ring', thr=70, grow=3)
    C = poly([(4, 31), (4, 14), (11.5, 22), (20, 8), (28.5, 22), (36, 14), (36, 31)]) | rrect(3, 29, 37, 37, 1.5)
    C |= circle(4, 12.5, 2.6) | circle(20, 6, 2.8) | circle(36, 12.5, 2.6)
    band = line([(3.5, 29.5), (36.5, 29.5)], 1.0) | line([(3.5, 36.4), (36.5, 36.4)], 0.0)
    gems = circle(10, 33, 1.4) | circle(30, 33, 1.4)
    a = np.radians(np.arange(0, 360, 120) - 90); r = 5.6; cy = 21
    t1 = np.stack([20 + r * np.cos(a), cy + r * np.sin(a)], 1); t2 = np.stack([20 - r * np.cos(a), cy - r * np.sin(a)], 1)
    hexa = line(np.vstack([t1, t1[:1]]), 1.3) | line(np.vstack([t2, t2[:1]]), 1.3)
    sp = star4(33, 4, 4.5, 0.2) | star4(7, 4, 3, 0.25)
    return fin(img, down((C & ~band & ~gems & ~hexa) | sp))

def d_blows_not_words():   # foe strikes first: Avo/Crit up -> armoured gauntlet fist driving up through an impact burst
    img = clean_bg(src('IconSkill_SID_熟練の反撃術'), CREAM, 'diag', thr=70, grow=3)
    R = lambda p: rot(p, 20, 20, 30)
    F = poly(R([(10, 18), (30, 18), (30, 30), (10, 30)]))
    for i in range(4): F |= rrect(*R([(10 + i * 5, 7)])[0], *R([(10 + i * 5, 7)])[0], 0) & False
    fing = np.zeros(GX.shape, bool)
    for i in range(4): fing |= line(R([(12.5 + i * 5, 9.5), (12.5 + i * 5, 19)]), 4.6)
    thumb = tline(R([(8, 26), (12, 20), (22, 20)]), 4.4, 3.6)
    cuff = poly(R([(9, 30), (31, 30), (34, 42), (6, 42)]))
    plates = line(R([(15, 9), (15, 19)]), 0.9) | line(R([(20, 9), (20, 19)]), 0.9) | line(R([(25, 9), (25, 19)]), 0.9) \
        | line(R([(9.5, 30.6), (30.5, 30.6)]), 1.0) | line(R([(8, 35.5), (32, 35.5)]), 1.0) | line(R([(10.5, 24.5), (29, 24.5)]), 0.0)
    tg = dil(thumb, 0.9) & ~thumb
    G = (F | fing | cuff) & ~plates & ~tg | thumb
    B = burst(30, 7, 4, 10, 9, 5) & ~dil(G, 1.0)
    return fin(img, down(G | B))

DESIGNS = [('流気功', d_prestige_flow), ('月下の余韻', d_underworld_echo), ('cls_ボウナイト', d_mounted_archery),
           ('cls_オリハルディア', d_orichalcum_drive), ('cls_ジ・アヴァタール', d_divine_channel), ('cls_戦象兵', d_trampling_march),
           ('cls_戦車兵', d_wheel_fury), ('ucls_マクシム', d_duelists_read), ('ucls_ノクチュラ', d_crowds_roar),
           ('ucls_ジャスミン', d_palma_bulwark), ('ucls_ウルタンド', d_shepherds_mercy), ('ucls_キロイカ', d_raiders_advance),
           ('ucls_ヌッツォ', d_desert_ghost), ('ucls_クラプカ', d_field_marshal), ('ucls_カイ', d_flame_warden),
           ('ucls_オリンピア', d_upstage), ('ucls_ロン', d_iron_palm), ('ucls_タホウニア', d_coiled_strike),
           ('ucls_セオドラ', d_elephants_weight), ('ucls_グラディウス', d_gladiators_finish), ('炉心', d_furnace_heart),
           ('血の代償', d_price_in_flesh), ('忿怒相', d_wrathful_visage), ('学頭', d_chief_scholar), ('ucls_ヒョウシ', d_sucker_punch),
           ('ucls_オルフェウス', d_steward_of_solomon), ('拳語', d_blows_not_words)]
