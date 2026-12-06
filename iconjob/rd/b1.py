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

def d_prestige_flow():   # Avo+40, Atk+5 after a dodge -> flowing dodge swooshes around a rising arrow
    img = clean_bg(src('IconSkill_FlowQigong^q'), CREAM, 'ring', thr=150, grow=3)
    A = tline(bez((13, 35), (1, 28), (2, 10), (14, 5)), 1.2, 4.2) | tline(bez((27, 5), (39, 12), (38, 30), (26, 35)), 1.2, 4.2)
    A |= line([(20, 35), (20, 14)], 4.0) | poly([(20, 4), (28, 15.5), (12, 15.5)])
    return paint(img, down(A), CREAM)
def d_underworld_echo():   # Hit/Avo-15 to foes in 2 spaces -> crescent moon sending out echo rings
    img = clean_bg(src('IconSkill_SID_闇呼び'), CREAM, 'ring', thr=110, grow=3)
    M = circle(20, 17, 10) & ~circle(25, 13, 9)
    E = (ring(20, 17, 14, 2.4) & (GY > 21)) | (ring(20, 17, 18.5, 2.2) & (GY > 26))
    sp = star4(29, 8, 4.5, 0.2)
    return paint(img, down(M | E | sp), CREAM)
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
    return paint(img, down((Hh & ~cut & ~gap) | ax | fl), CREAM)

def d_orichalcum_drive():   # Orichaldia: Str+2, Spd+2 -> winged spearhead charging, with speed lines
    img = clean_bg(src('IconSkill_SID_黄金騎走'), CREAM, 'vert', thr=70)
    R = lambda p: rot(p, 20, 20, 45)
    blade = poly(R(np.concatenate([bez((20, -1), (25.5, 5), (28, 11), (26, 17)), [(20, 22)], bez((14, 17), (12, 11), (14.5, 5), (20, -1))])))
    rib = line(R([(20, 4), (20, 19)]), 1.1)
    shaft = line(R([(20, 22), (20, 39)]), 3.6) | poly(R([(16, 21.5), (24, 21.5), (23, 25.5), (17, 25.5)]))
    wing = np.zeros(GX.shape, bool)
    for (x1, y1, w) in ((4, 17, 4.6), (4.5, 23.5, 4.2), (7, 29.5, 3.6), (11, 33.5, 3.0)): wing |= tline(R(bez((18.5, 24), (12, y1 - 2), (x1, y1))), w, 1.6)
    sp = tline([(2, 30), (8, 24)], 1.0, 2.4) | tline([(10, 38), (16, 32)], 1.0, 2.4) | star4(8, 8, 4.5, 0.2)
    return paint(img, down((blade & ~rib) | shaft | wing | sp), CREAM)

def d_divine_channel():   # The Avatar: Mag+3, Res+3 -> radiant crystal inside a halo
    img = clean_bg(src('IconSkill_SID_魔力増幅'), CREAM, 'radial', thr=70)
    D = poly([(20, 6), (27.5, 20), (20, 34), (12.5, 20)])
    fac = line([(12.5, 20), (27.5, 20)], 1.0) | line([(20, 6), (20, 34)], 1.0)
    H = ring(20, 20, 14, 2.4)
    rays = np.zeros(GX.shape, bool)
    for d in (45, 135, 225, 315): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); rays |= tline([(20 + 9 * c, 20 + 9 * s), (20 + 11.5 * c, 20 + 11.5 * s)], 2.2, 1.2)
    return paint(img, down((D & ~fac) | H | rays), CREAM)
def d_trampling_march():   # Elephant Rider: HP+10, Def+3 -> elephant head, ears spread, trunk down
    img = clean_bg(src('IconSkill_SID_戦象の装脚'), CREAM, 'radial', thr=70, grow=3)
    head = ell(20, 15, 7.5, 8.5); ears = ell(9.5, 15, 7, 9.5, -10) | ell(30.5, 15, 7, 9.5, 10)
    gap = ell(20, 15, 9, 10) & ~head
    trunk = tline(bez((20, 20), (19.5, 30), (21, 34), (25, 33.5)), 6, 3)
    tusk = tline(bez((15.5, 22), (14, 27), (11, 29)), 2.6, 1.4) | tline(bez((24.5, 22), (26, 27), (29, 29)), 2.6, 1.4)
    tgap = tline(bez((15.5, 22), (14, 27), (11, 29)), 4.6, 3.2) | tline(bez((24.5, 22), (26, 27), (29, 29)), 4.6, 3.2)
    eyes = circle(16.5, 14, 1.2) | circle(23.5, 14, 1.2)
    A = ((ears & ~gap) | head | trunk) & ~eyes & ~(tgap & ~trunk & ~head) | tusk
    return paint(img, down(A), CREAM)
def d_wheel_fury():   # Charioteer: Str+2, Def+2, Hit+10 -> spoked chariot wheel racing with speed lines
    img = clean_bg(src('IconSkill_Rush^q'), CREAM, 'radial', thr=70, grow=3)
    W = ring(24, 20, 10.5, 3.2) | circle(24, 20, 3.2)
    for d in range(0, 180, 30): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); W |= line([(24 - 10 * c, 20 - 10 * s), (24 + 10 * c, 20 + 10 * s)], 2.0)
    W &= ~circle(24, 20, 1.2)
    sp = tline([(2, 13), (10, 13)], 1.0, 2.4) | tline([(1, 20), (11, 20)], 1.0, 2.6) | tline([(2, 27), (10, 27)], 1.0, 2.4) | line([(10, 33), (36, 33)], 2.0)
    return paint(img, down(W | sp), CREAM)
def d_duelists_read():   # Battlemaster (Maxim): Avo after a kill, no counter -> two crossed duelling swords
    img = clean_bg(src('IconSkill_SID_影晦まし'), CREAM, 'radial', thr=100, grow=3)
    A = sword(20, 20, 34, 45, 4.0, 11) | sword(20, 20, 34, -45, 4.0, 11)
    return paint(img, down(A), CREAM)
def d_crowds_roar():   # Battlemaster (Noctula): crowd confuses foes -> blaring horn with sound waves
    img = clean_bg(src('IconSkill_SID_舞台演出家'), CREAM, 'vert', thr=100, grow=3)
    H = poly([(5, 16.5), (10, 16.5), (23, 8), (23, 32), (10, 23.5), (5, 23.5)]) | ell(23, 20, 2.2, 12)
    ang = np.abs(np.degrees(np.arctan2(GY - 20, GX - 22)))
    Wv = (ring(22, 20, 7.5 + 4, 2.4) | ring(22, 20, 7.5 + 9.5, 2.4)) & (ang < 42) & (GX > 26)
    return paint(img, down(H | Wv), CREAM)
def d_palma_bulwark():   # Castle Knight (Jasmine): heals after combat, effective vs cavalry -> heater shield with a heart cut-out
    img = clean_bg(src('IconSkill_SID_女神の恩寵'), CREAM, 'ring', thr=70, grow=3)
    def outline(k):   # shield outline shrunk by k px
        return np.concatenate([bez((8 + k, 6 + k), (14, 8 + k), (26, 8 + k), (32 - k, 6 + k)), bez((32 - k, 6 + k), (33 - k, 20), (29 - k * 0.7, 30 - k * 0.5), (20, 36.5 - k * 1.3)),
                               bez((20, 36.5 - k * 1.3), (11 + k * 0.7, 30 - k * 0.5), (7 + k, 20), (8 + k, 6 + k))])
    Sh = poly(outline(0)); groove = line(outline(2.6), 1.0)
    return paint(img, down(Sh & ~groove & ~heart(20, 20.5, 6.5)), CREAM)
def d_shepherds_mercy():   # Sentinel (Urtand): Rng+1 healing, regen -> shepherd's crook with healing sparkles
    img = clean_bg(src('IconSkill_SID_無事の祈り＋'), CREAM, 'ring', thr=70, grow=4)
    C = line([(23, 36), (23, 14)], 3.2) | tline(bez((23, 14), (23.5, 3), (12, 2.5), (12, 11)), 3.2, 2.6) | circle(12.2, 11.5, 1.8)
    sp = star4(11, 26, 6, 0.2) | star4(32, 20, 4, 0.22) | star4(31, 32, 3, 0.25)
    return paint(img, down(C | sp), CREAM)
def d_raiders_advance():   # Bow Knight (Kiroika): ignores terrain -> arrow arcing over mountain peaks
    img = clean_bg(src('IconSkill_SID_猪突猛進'), CREAM, 'diag', thr=70, grow=3)
    Mt = poly([(2, 37), (13, 21), (18, 27), (26, 15), (38, 37)])
    snow = poly([(26, 15), (29.5, 21), (27.5, 20), (26, 22), (24, 20), (22.5, 21)])
    pts = bez((4, 20), (12, 2), (28, 2), (34, 13)); A = line(pts[:-3], 2.8)
    d = pts[-1] - pts[-4]; d /= np.hypot(*d); n = np.array([-d[1], d[0]]); tip = pts[-1] + d * 2
    A |= poly([tip, tip - d * 7 + n * 4, tip - d * 7 - n * 4])
    return paint(img, down((Mt & ~snow) | A), CREAM)
def d_desert_ghost():   # Shadow Seeker (Nuzzo): silence, light terrain cost -> ghost drifting over dunes
    img = clean_bg(src('IconSkill_SID_影晦まし'), CREAM, 'radial', thr=70, grow=3)
    t = np.linspace(np.pi, 2 * np.pi, 40); top = np.stack([20 + 9.5 * np.cos(t), 15 + 9.5 * np.sin(t)], 1)
    xs = np.linspace(29.5, 10.5, 60); bot = np.stack([xs, 28 + 2.2 * np.sin((xs - 10.5) / 19 * 3 * 2 * np.pi)], 1)
    G = poly(np.concatenate([top, [(29.5, 15)], bot, [(10.5, 15)]]))
    eyes = ell(16.5, 15, 1.6, 2.4) | ell(23.5, 15, 1.6, 2.4)
    dune = line(bez((2, 36), (12, 31), (22, 36)), 2.2) | line(bez((18, 37), (28, 31.5), (38, 35)), 2.2)
    return paint(img, down((G & ~eyes) | dune), CREAM)
def d_field_marshal():   # Great Knight (Krapka): Hit+10, Atk+2 aura -> command banner
    img = clean_bg(src('IconSkill_SID_攻撃陣形＋'), CREAM, 'radial', thr=70, grow=3)
    P = line([(10, 6), (10, 37)], 2.8) | circle(10, 4.5, 2.2)
    xs = np.linspace(11, 34, 40)
    F = poly(np.concatenate([np.stack([xs, 7 + 2 * np.sin((xs - 11) / 23 * 2 * np.pi)], 1), [(30, 15.5)],
                             np.stack([xs[::-1], 24 + 2 * np.sin((xs[::-1] - 11) / 23 * 2 * np.pi)], 1)]))
    F &= ~star4(21, 15.5, 6, 0.3)
    return paint(img, down(P | F), CREAM)
def d_flame_warden():   # Caladrius (Kai): effective vs undead, magic damage 70% -> holy torch
    img = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=70, grow=3)
    T = poly([(15.5, 21), (24.5, 21), (22, 37), (18, 37)]) | rrect(13, 18, 27, 22.5, 1.2)
    Fl = flame(20, 17, 15, 6.5); inner = flame(20, 16, 7, 3)
    sp = star4(8, 9, 4, 0.22) | star4(32, 26, 3.5, 0.22)
    return paint(img, down((T & ~line([(14, 23.7), (26, 23.7)], 1.0)) | (Fl & ~inner) | sp), CREAM)
def d_upstage():   # Wiseman (Olympia): Confusion, survives at 1 HP -> grinning theatre mask
    img = clean_bg(src('IconSkill_SID_至高の閃き'), CREAM, 'diag', thr=70, grow=3)
    M = poly(np.concatenate([bez((7, 9), (14, 5), (26, 5), (33, 9)), bez((33, 9), (35, 24), (28, 35), (20, 35)), bez((20, 35), (12, 35), (5, 24), (7, 9))]))
    eyes = poly(np.concatenate([bez((10.5, 17), (13, 12.5), (16.5, 13), (18, 16.5)), bez((18, 16.5), (15, 15), (13, 15.5), (10.5, 17))])) \
        | poly(np.concatenate([bez((29.5, 17), (27, 12.5), (23.5, 13), (22, 16.5)), bez((22, 16.5), (25, 15), (27, 15.5), (29.5, 17))]))
    mouth = poly(np.concatenate([bez((11.5, 23), (16, 25), (24, 25), (28.5, 23)), bez((28.5, 23), (26, 31.5), (14, 31.5), (11.5, 23))]))
    return paint(img, down(M & ~eyes & ~mouth), CREAM)
def d_iron_palm():   # The Godhand (Ron): at least 8 damage, no follow-up taken -> open palm strike with impact lines
    img = clean_bg(src('IconSkill_SID_抑えつけ＋'), CREAM, 'radial', thr=70, grow=3)
    Hd = rrect(12, 17, 28, 35, 4)
    for x, top in ((14, 9), (18.3, 6), (22.6, 6.5), (26.4, 10)): Hd |= line([(x, top), (x, 20)], 3.6)
    Hd |= tline([(14, 28), (8, 20.5)], 4.4, 3.4)
    cut = line([(16.15, 6), (16.15, 19)], 0.8) | line([(20.45, 6), (20.45, 19)], 0.8) | line([(24.5, 6), (24.5, 19)], 0.8)
    imp = tline([(6, 9), (9.5, 12.5)], 1.2, 2.4) | tline([(34, 7), (31, 11)], 1.2, 2.4) | tline([(36, 18), (31.5, 19)], 1.2, 2.4)
    return paint(img, down((Hd & ~cut) | imp), CREAM)
def d_coiled_strike():   # The Eternal (Tahounia): counter at any range -> coiled serpent rearing to strike
    img = clean_bg(src('IconSkill_SID_戦神の眼'), CREAM, 'ring', thr=70, grow=3)
    th = np.linspace(0.6, 2.6 * np.pi, 120); r = 2 + th * 1.45
    sp = np.stack([18 + r * np.cos(th), 25 + r * np.sin(th)], 1)
    S = tline(sp, 2.4, 4.2)
    end = sp[-1]; neck = bez(end, (end[0] + 6, end[1] - 2), (31, 18), (28, 10)); S |= line(neck, 4.0)
    head = ell(29, 8.5, 5, 3.4, -20)
    eye = circle(30, 7.6, 0.9)
    tongue = line([(24.5, 10.5), (21.5, 12), (20, 11)], 0.9) | line([(21.5, 12), (20.5, 13.6)], 0.9)
    return paint(img, down((S | head) & ~eye | tongue), CREAM)
def d_elephants_weight():   # Elephant Rider (Theodora): strikes first on enemy phase, Bld+5 -> heavy weight slamming down
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70, grow=3)
    Wt = poly([(13, 15), (27, 15), (32, 32), (8, 32)]) | rrect(7, 30, 33, 34, 1.5) | ring(20, 11, 4.5, 3)
    Wt &= ~line([(13, 21), (27, 21)], 1.0)
    imp = tline([(6, 37), (2, 34)], 2.2, 1.0) | tline([(34, 37), (38, 34)], 2.2, 1.0) | tline([(8, 26), (3, 23)], 2.0, 1.0) | tline([(32, 26), (37, 23)], 2.0, 1.0)
    return paint(img, down(Wt | imp), CREAM)
def d_gladiators_finish():   # Swordmaster (Gladius): crit +12, heal on kill -> short sword inside a victor's laurel
    img = clean_bg(src('IconSkill_SID_直撃'), CREAM, 'diag', thr=70, grow=3)
    S = sword(20, 19, 31, 0, 5.4, 12)
    L = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        c = bez((20 + sgn * 5, 36), (20 + sgn * 17, 33), (20 + sgn * 17, 15), (20 + sgn * 11, 5), n=60); L |= tline(c, 2.2, 1.4)
        for k, i in enumerate((14, 24, 34, 44, 54)):
            p = c[i]; d = c[i + 1] - c[i - 1]; ang = np.degrees(np.arctan2(d[1], d[0]))
            for side in (-1, 1):
                if k == 4 and side == -1: continue
                nx, ny = -d[1] / np.hypot(*d), d[0] / np.hypot(*d)
                L |= ell(p[0] + side * nx * 2.4, p[1] + side * ny * 2.4, 3.2, 1.5, ang - side * 35)
    return paint(img, down(S | L), CREAM)
def d_furnace_heart():   # Def/Res x1.5 after combat -> heart with a burning core
    img = clean_bg(src('IconSkill_SID_速さの呪縛'), CREAM, 'radial', thr=70, grow=3)
    Hh = heart(20, 19.5, 15.5); Fl = flame(20, 30, 17, 6.2)
    return paint(img, down(Hh & ~Fl), CREAM)
def d_price_in_flesh():   # follow-up when foe strikes first -> blood drop marked with a double chevron
    img = clean_bg(src('IconSkill_SID_血の騒ぎ'), CREAM, 'diag', thr=70, grow=3)
    D = poly(np.concatenate([bez((20, 3), (24, 12), (31, 18), (31, 25)), bez((31, 25), (31, 32), (26, 36.5), (20, 36.5)),
                             bez((20, 36.5), (14, 36.5), (9, 32), (9, 25)), bez((9, 25), (9, 18), (16, 12), (20, 3))]))
    ch = line([(14, 18.5), (20, 23.5), (26, 18.5)], 2.6) | line([(14, 25), (20, 30), (26, 25)], 2.6)
    return paint(img, down(D & ~ch), CREAM)
def d_wrathful_visage():   # swaps Str/Mag, follow-up -> horned wrathful demon face
    img = clean_bg(src('IconSkill_SID_ピュトーンの流儀'), CREAM, 'diag', thr=70, grow=3)
    F = ell(20, 22, 12, 13)
    horns = poly(np.concatenate([bez((9, 16), (5, 10), (5, 6), (7, 2)), bez((7, 2), (9, 7), (12, 9), (15, 11))])) \
        | poly(np.concatenate([bez((31, 16), (35, 10), (35, 6), (33, 2)), bez((33, 2), (31, 7), (28, 9), (25, 11))]))
    eyes = poly([(11, 17), (18, 20.5), (17, 23), (12, 21)]) | poly([(29, 17), (22, 20.5), (23, 23), (28, 21)])
    mouth = poly([(12, 27), (28, 27), (26, 32.5), (14, 32.5)])
    fangs = poly([(14.5, 27), (17.5, 27), (16, 31)]) | poly([(22.5, 27), (25.5, 27), (24, 31)])
    return paint(img, down((F | horns) & ~eyes & ~(mouth & ~fangs)), CREAM)
def d_chief_scholar():   # Mag+5 to allies -> open tome radiating sparkles
    img = clean_bg(src('IconSkill_SID_魔力増幅'), CREAM, 'radial', thr=70)
    Lp = poly(np.concatenate([bez((19, 18), (14, 15), (8, 15.5), (4, 17.5)), [(4, 33)], bez((4, 33), (9, 31), (14, 31.5), (19, 34.5))]))
    Rp = poly(np.concatenate([bez((21, 18), (26, 15), (32, 15.5), (36, 17.5)), [(36, 33)], bez((36, 33), (31, 31), (26, 31.5), (21, 34.5))]))
    lines = np.zeros(GX.shape, bool)
    for k in range(3):
        y = 21.5 + k * 3.5; lines |= line(bez((7, y), (12, y - 1.5), (16.5, y + 0.5)), 0.9) | line(bez((23.5, y + 0.5), (28, y - 1.5), (33, y)), 0.9)
    sp = star4(20, 8, 6.5, 0.2) | star4(10, 8.5, 3.2, 0.25) | star4(30, 8.5, 3.2, 0.25)
    return paint(img, down(((Lp | Rp) & ~lines) | sp), CREAM)
def d_sucker_punch():   # War Monk (Hyoushi): strikes first on enemy phase -> fist punching with speed lines
    img = clean_bg(src('IconSkill_SID_後の先'), CREAM, 'diag', thr=70, grow=3)
    F = rrect(10, 17, 30, 34, 4)
    for i in range(4): F |= rrect(10 + i * 5, 9, 15 + i * 5, 21, 2.4)
    cuts = line([(15, 10), (15, 19)], 0.9) | line([(20, 10), (20, 19)], 0.9) | line([(25, 10), (25, 19)], 0.9)
    thumb = rrect(8.5, 20.5, 24, 26, 2.7); tcut = rrect(7.6, 19.6, 24.9, 26.9, 3.2) & ~thumb
    A = (F & ~cuts & ~tcut) | thumb
    imp = np.zeros(GX.shape, bool)
    for d in (-150, -120, -90, -60, -30, 0, 180): c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); imp |= tline([(20 + 15 * c, 21 + 15 * s), (20 + 19 * c, 21 + 19 * s)], 2.4, 1.0)
    return paint(img, down(A | imp), CREAM)
def d_steward_of_solomon():   # Wiseman (Orpheus): allies cannot suffer crits, no silence -> Seal of Solomon
    img = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'ring', thr=70, grow=3)
    A = ring(20, 20, 15.5, 2.6) | hexagram(20, 20, 11.5) | circle(20, 20, 2.6)
    return paint(img, down(A), CREAM)
def d_blows_not_words():   # foe strikes first: Avo/Crit up -> speech bubble cracked apart
    img = clean_bg(src('IconSkill_SID_熟練の反撃術'), CREAM, 'diag', thr=70, grow=3)
    B = ell(20, 17, 15, 11) | poly([(11, 24), (19, 26), (8, 35)])
    cr = line([(22, 5), (18, 12), (23, 16), (17, 22), (21, 29)], 1.8)
    return paint(img, down(B & ~cr), CREAM)

DESIGNS = [('流気功', d_prestige_flow), ('月下の余韻', d_underworld_echo), ('cls_ボウナイト', d_mounted_archery),
           ('cls_オリハルディア', d_orichalcum_drive), ('cls_ジ・アヴァタール', d_divine_channel), ('cls_戦象兵', d_trampling_march),
           ('cls_戦車兵', d_wheel_fury), ('ucls_マクシム', d_duelists_read), ('ucls_ノクチュラ', d_crowds_roar),
           ('ucls_ジャスミン', d_palma_bulwark), ('ucls_ウルタンド', d_shepherds_mercy), ('ucls_キロイカ', d_raiders_advance),
           ('ucls_ヌッツォ', d_desert_ghost), ('ucls_クラプカ', d_field_marshal), ('ucls_カイ', d_flame_warden),
           ('ucls_オリンピア', d_upstage), ('ucls_ロン', d_iron_palm), ('ucls_タホウニア', d_coiled_strike),
           ('ucls_セオドラ', d_elephants_weight), ('ucls_グラディウス', d_gladiators_finish), ('炉心', d_furnace_heart),
           ('血の代償', d_price_in_flesh), ('忿怒相', d_wrathful_visage), ('学頭', d_chief_scholar), ('ucls_ヒョウシ', d_sucker_punch),
           ('ucls_オルフェウス', d_steward_of_solomon), ('拳語', d_blows_not_words)]
