"""Batch b3 of the borrowed-icon redesign (same method and toolkit as the approved pilot in redesign.py): the source's
background with its picture removed, then one new cream symbol. Cut-outs (pips, gaps, slits) subtract from the symbol so
the cleaned background shows through."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *

def cb(name, key, thr=60, grow=2, pre=()):
    """clean_bg with an extra 'horiz' key (row stripes, done by transposing) and optional rectangles (x0, y0, x1, y1)
    painted cream first so badges with dark outlines (the '+' corner) are removed with the picture."""
    a = src(name).copy()
    for x0, y0, x1, y1 in pre: a[y0:y1, x0:x1, :3] = CREAM
    if key == 'horiz': return clean_bg(a.transpose(1, 0, 2).copy(), CREAM, 'vert', thr, grow).transpose(1, 0, 2).copy()
    return clean_bg(a, CREAM, key, thr, grow)
def ellipse(cx, cy, rx, ry, deg=0):
    t = np.radians(deg); c, s = np.cos(t), np.sin(t); u = (GX - cx) * c + (GY - cy) * s; v = -(GX - cx) * s + (GY - cy) * c
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1
def rrect(cx, cy, w, h, r, deg=0):
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + qx * (w / 2 - r), cy + qy * (h / 2 - r)
        for a in np.radians(np.linspace(a0, a0 + 90, 8)): pts.append((ox + r * np.cos(a), oy + r * np.sin(a)))
    return poly(rot(pts, cx, cy, deg))
def grow_m(m, px):   # dilate a supersampled mask by px (40-space pixels)
    for _ in range(int(px * SS)):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def arcpts(cx, cy, r, a0, a1, n=40):
    a = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)
def star5(cx, cy, r, k=0.45, deg=0):
    pts = [(cx + (r if i % 2 == 0 else r * k) * np.cos(np.radians(deg - 90 + 36 * i)), cy + (r if i % 2 == 0 else r * k) * np.sin(np.radians(deg - 90 + 36 * i))) for i in range(10)]
    return poly(pts)
def ringr(cx, cy, w, h, r, t, deg=0):   # rounded-rectangle outline (chain link) of stroke t
    return rrect(cx, cy, w, h, r, deg) & ~rrect(cx, cy, w - 2 * t, h - 2 * t, max(r - t, 0.3), deg)
PLUS = [(23, 22, 40, 40)]   # the '+' badge corner of the ＋ skill icons

def d_frozen_mirror():      # crit damage cut, Ddg+20 -> hexagonal ice mirror with a snowflake (teal hex barrier)
    img = cb('IconSkill_Barrier^q', 'ring')
    hexp = arcpts(20, 20, 15, -90, 270, 7)[:-1]
    H = line(np.vstack([hexp, hexp[:1]]), 3.0)
    F = np.zeros(GX.shape, bool)
    for k in range(6):
        a = np.radians(-90 + 60 * k); d = np.array([np.cos(a), np.sin(a)]); p = lambda r: (20 + d[0] * r, 20 + d[1] * r)
        F |= line([p(0), p(10)], 2.4)
        for s in (-1, 1):
            b = np.radians(-90 + 60 * k + 45 * s); q = (p(6)[0] + 3.4 * np.cos(b), p(6)[1] + 3.4 * np.sin(b)); F |= line([p(6), q], 1.9)
    F |= circle(20, 20, 2.2)
    sp = star4(31.5, 8.5, 5.5, 0.2)
    return paint(img, down(H | F | sp), CREAM)

def d_warriors_momentum():  # Battlemaster: Str+2, Crit+10 -> double-bitted battle axe with a crit gleam (rose)
    img = cb('IconSkill_SID_歴戦の強者', 'horiz', 110)
    R = lambda p: rot(p, 20, 21, 35)
    A = line(R([(20, 37), (20, 7)]), 3.0) | circle(*R([(20, 6.2)])[0], 2.1) | circle(*R([(20, 37)])[0], 2.0)
    for s in (-1, 1):
        X = lambda x: 20 + s * x
        bl = np.concatenate([[(X(1), 10.5), (X(5.5), 9.5)], bez((X(5.5), 9.5), (X(10), 8.5), (X(13), 3.5)), bez((X(13), 3.5), (X(18.5), 14), (X(13), 24.5)),
                             bez((X(13), 24.5), (X(10), 19.5), (X(5.5), 18.5)), [(X(1), 17.5)]])
        bl = np.stack([20 + (bl[:, 0] - 20) * 0.74, 14 + (bl[:, 1] - 14) * 0.8], 1)
        A |= poly(R(bl))
    sp = star4(32, 31.5, 5.5, 0.2) | star4(8, 32, 3.2, 0.25)
    return paint(img, down(A | sp), CREAM)

def d_unseen_step():        # Shadow Seeker: Avo+15, Crit+10 -> dagger stepping aside, leaving fading afterimages (blue streaks)
    img = cb('IconSkill_SID_影晦まし', 'horiz', 120, 3)
    def dagger(ox, oy):
        R = lambda p: rot(np.asarray(p, float), 20, 20, 45) + (ox, oy)
        D = poly(R([(20, 5), (23.2, 10), (23, 22), (17, 22), (16.8, 10)]))
        D |= poly(R([(14.5, 22), (25.5, 22), (25.5, 24.6), (14.5, 24.6)])) | line(R([(20, 24), (20, 30)]), 3.0) | circle(*R([(20, 31.4)])[0], 2.2)
        return D
    Dm = dagger(3, 3); D1 = dagger(-3, -3) & ~grow_m(Dm, 0.8); D2 = dagger(-9, -9) & ~grow_m(dagger(-3, -3), 0.8)
    img = paint(img, down(D2), CREAM, 0.25); img = paint(img, down(D1), CREAM, 0.5)
    return paint(img, down(Dm), CREAM)

def d_sages_grace():        # Wiseman: Mag+2, Res+3 -> sage's staff holding a glowing orb in a crescent (teal radial)
    img = cb('IconSkill_White^q', 'radial')
    S = line([(8.5, 35.5), (23, 15)], 3.0) | circle(8.5, 35.5, 1.9)
    cr = tline(arcpts(26.5, 11.5, 8.0, 115, 395, 50), 3.2, 1.0)
    orb = circle(26.5, 11.5, 4.4)
    sp = star4(11, 11, 5.5, 0.2) | star4(33, 26, 4, 0.22)
    G = down(S | cr | orb | sp)
    img = paint(img, glow(down(orb), 1.6) * 1.1, CREAM, 0.6)
    return paint(img, G, CREAM)

def d_deadeye():            # Bow Adept: Dex+3, Hit+15, Crit+5 -> target with an arrow in the bullseye (teal radial)
    img = cb('IconSkill_Bow^q', 'radial')
    T = ring(17, 23, 12.0, 2.8) | ring(17, 23, 6.6, 2.8) | circle(17, 23, 2.6)
    sh = line([(17, 23), (32.5, 7.5)], 2.4)
    fl = np.zeros(GX.shape, bool)
    for t in (0, 3.4):
        bx, by = 30.5 - t * 0.7, 9.5 + t * 0.7
        fl |= poly([(bx, by), (bx + 2.6, by - 2.6), (bx + 2.6, by - 7.2)]) | poly([(bx, by), (bx + 2.6, by - 2.6), (bx + 7.2, by - 2.6)])
    gap = grow_m(sh | fl, 1.2)
    return paint(img, down((T & ~gap) | sh | fl), CREAM)

def d_ravens_hex():         # Badhbh Cath: Mag+2, Avo+10 -> perched raven in profile under hex sparkles (dark brown)
    img = cb('IconSkill_SID_闇呼び', 'ring', 100)
    body = poly(np.concatenate([bez((10, 15), (8, 24), (14, 30), (21, 30)), [(35, 37), (36.5, 34)], bez((36.5, 34), (30, 27), (28, 21), (23, 16)),
                                bez((23, 16), (19, 10), (15, 8), (12, 8.5))]))
    head = circle(13.5, 11.5, 4.6) | poly([(10, 9.5), (2, 13.5), (10, 14.5)])
    legs = line([(17, 29), (16, 36)], 1.8) | line([(20.5, 30), (21, 36)], 1.8) | line([(13, 36), (24, 36)], 1.8)
    wing = line(bez((15, 18), (19, 26), (31, 32)), 1.0)
    eye = circle(13.5, 10.6, 1.1)
    sp = star4(29, 8, 5.0, 0.2) | star4(34.5, 17.5, 3.2, 0.25)
    return paint(img, down(((body | head | legs) & ~(eye | wing)) | sp), CREAM)

def d_qi_gong():            # gauntlet strike physical then magical -> fist wrapped in a qi spiral (gold)
    img = cb('IconSkill_FlowQigong^q', 'radial', 90)
    F = rrect(18, 23, 15, 13, 3.5) | rrect(18, 33, 9, 7, 1.5)
    for i, x in enumerate((12.6, 16.2, 19.8, 23.4)): F |= ellipse(x, 16.8, 2.2, 2.9)
    cuts = line([(14.4, 15), (14.4, 21)], 0.9) | line([(18, 15), (18, 21)], 0.9) | line([(21.6, 15), (21.6, 21)], 0.9) \
        | line(bez((10.5, 25.5), (16, 22.5), (21.5, 24.5)), 1.0)
    F &= ~cuts
    t = np.linspace(0, 1, 80); ang = np.radians(200 + 420 * t); r = 4 + 13.5 * t
    sp = np.stack([20 + r * np.cos(ang), 21 + r * 0.9 * np.sin(ang)], 1)
    Sp = tline(sp[28:], 1.4, 3.2) & ~grow_m(F, 1.2)
    st = star4(33, 8, 4.5, 0.22)
    return paint(img, down(F | Sp | st), CREAM)

def d_gamblers_edge():      # Battlemaster: chance to double damage (Lck) -> two dice (rose)
    img = cb('IconSkill_SID_血の騒ぎ', 'horiz', 165)
    D1 = rrect(14.5, 25.5, 15, 15, 3.2, -14); D2 = rrect(27, 13.5, 13, 13, 2.8, 18)
    D1 &= ~grow_m(D2, 1.4)
    P = np.zeros(GX.shape, bool)
    for dx, dy in ((-4, -4), (4, -4), (0, 0), (-4, 4), (4, 4)):
        p = rot([(14.5 + dx, 25.5 + dy)], 14.5, 25.5, -14)[0]; P |= circle(p[0], p[1], 1.55)
    for dx, dy in ((-3.2, -3.4), (3.2, -3.4), (-3.2, 0), (3.2, 0), (-3.2, 3.4), (3.2, 3.4)):
        p = rot([(27 + dx, 13.5 + dy)], 27, 13.5, 18)[0]; P |= circle(p[0], p[1], 1.35)
    sp = star4(32.5, 31.5, 4.5, 0.22)
    return paint(img, down(((D1 | D2) & ~P) | sp), CREAM)

def d_veterans_banner():    # Battlemaster: Atk+3 to allies, survives at 1 HP -> star medal hanging from a ribbon (dark red)
    img = cb('IconSkill_SID_攻撃陣形＋', 'horiz', 60, 3, PLUS)
    rib = poly([(10, 2), (17.5, 2), (23, 17), (18.5, 19)]) | poly([(30, 2), (22.5, 2), (17, 17), (21.5, 19)])
    med = circle(20, 26.5, 10.0)
    cut = ring(20, 26.5, 8.2, 1.0) | star5(20, 27, 6.4, 0.45)
    rib &= ~grow_m(med, 1.0)
    rib &= ~line([(17.5, 2), (21.2, 12)], 0.9)
    return paint(img, down(rib | (med & ~cut)), CREAM)

def d_field_tactician():    # Druid: Res-4 to foes, +1 gambit use -> chess knight (dark red)
    img = cb('IconSkill_SID_陽動＋', 'horiz', 60, 3, PLUS)
    head = np.concatenate([[(14.5, 29.5), (15.5, 24.5)], bez((15.5, 24.5), (11, 24.5), (8.5, 22.5)), [(8, 19.5)],
                           bez((8, 19.5), (11, 14), (15, 11)), [(16.5, 6.5), (19, 10)], bez((19, 10), (28, 10), (29, 21)), [(27.5, 29.5)]])
    K = poly(head) | rrect(21, 31.2, 16, 3.2, 1.2) | rrect(21, 35, 20, 3.6, 1.2)
    cut = circle(16, 15.5, 1.3) | line(bez((19.5, 12), (25, 14), (25.5, 25)), 1.0)
    sp = star4(32, 9, 4.5, 0.22)
    return paint(img, down((K & ~cut) | sp), CREAM)

def d_spirit_breath():      # Sentinel: effective vs. undead, heals +10 -> holy spirit wisp with a cross (gold)
    img = cb('IconSkill_SID_秘伝の技', 'radial')
    W = poly(np.concatenate([bez((20, 35), (9, 35), (8, 23), (15, 17)), bez((15, 17), (20, 12), (17, 7), (24, 3)),
                             bez((24, 3), (22, 9), (31, 13), (31, 24)), bez((31, 24), (31, 32), (26, 35), (20, 35))]))
    cr = line([(20, 20), (20, 31)], 2.6) | line([(15.5, 24.5), (24.5, 24.5)], 2.6)
    sp = star4(8.5, 9.5, 4.5, 0.22) | star4(33, 7, 3.2, 0.25)
    return paint(img, down((W & ~cr) | sp), CREAM)

def d_vultures_dive():      # Bau Lord: axe damage x1.5, effective vs. flying -> bird of prey diving head-first, wings swept up (rose)
    img = cb('IconSkill_SID_血の騒ぎ', 'horiz', 165)
    B = ellipse(20, 23, 3.4, 7.5) | circle(20, 31.5, 3.0) | poly([(18.6, 33.5), (21.4, 33.5), (20, 37)])
    B |= poly([(18.2, 16.5), (21.8, 16.5), (23, 9.5), (20, 11), (17, 9.5)])
    for s in (-1, 1):
        X = lambda x: 20 + s * x
        B |= poly(np.concatenate([[(X(2), 19)], bez((X(2), 19), (X(8), 13), (X(15.5), 3)), [(X(14.5), 9), (X(16), 10), (X(12.5), 15), (X(14), 16.5), (X(9.5), 21), (X(10.5), 22.5), (X(3), 27)]]))
    L = tline([(4.5, 24), (4.5, 34)], 0.6, 2.2) | tline([(35.5, 24), (35.5, 34)], 0.6, 2.2) | tline([(20, 1.5), (20, 7)], 0.6, 2.0)
    return paint(img, down(B | (L & ~grow_m(B, 1.0))), CREAM)
def d_gathering_gale():     # Celestial Trooper: Spd+1 per combat (max +5), Mov+1 -> curling wind gusts (dark teal)
    img = cb('IconSkill_SID_加速＋', 'horiz', 140, 2, PLUS)
    G = tline(np.concatenate([[(4, 13)], bez((4, 13), (20, 13), (27, 13)), bez((27, 13), (34, 13), (34, 5), (28, 5.5)), bez((28, 5.5), (25, 6), (25.5, 9.5), (28, 9.5))]), 2.6, 3.4)
    G |= tline(np.concatenate([[(8, 21)], bez((8, 21), (24, 21), (31, 21)), bez((31, 21), (37, 21.5), (37, 28), (32.5, 28)), bez((32.5, 28), (30, 28), (30, 25), (32, 24.8))]), 2.6, 3.4)
    G |= tline(np.concatenate([[(3, 29)], bez((3, 29), (13, 29), (19, 29)), bez((19, 29), (25, 29), (25.5, 36), (20.5, 35.5))]), 2.6, 3.2)
    ch = line([(6, 37.5), (9.5, 34), (13, 37.5)], 2.2)
    return paint(img, down(G), CREAM)

def d_diva():               # Dancer: +2 combat arts, avoids attacks -> star on a small stage under a spotlight cone (rose)
    img = cb('IconSkill_SID_大技', 'horiz')
    cone = poly([(16.5, 1), (23.5, 1), (35, 33), (5, 33)])
    img = paint(img, down(cone), CREAM, 0.32)
    stage = ellipse(20, 33.5, 15, 3.2) | poly([(5, 33.5), (35, 33.5), (34, 37.5), (6, 37.5)])
    st = star5(20, 19.5, 11.5, 0.45)
    sp = star4(8, 9, 3.6, 0.25) | star4(32.5, 11, 3.0, 0.25)
    return paint(img, down(st | (stage & ~grow_m(st, 1.0)) | sp), CREAM)

def d_lone_wolf():          # Swordmaster: counters at any range, avoids attacks -> wolf's head, front view (blue)
    img = cb('IconSkill_SID_戦神の眼', 'ring', 130, 3)
    rh = [(20, 11.5), (24, 10.5), (30.5, 2.5), (31.5, 13), (36, 19.5), (32, 20.5), (34.5, 25.5), (28, 26.5), (23.5, 33), (20, 36.5)]
    W = poly(rh + [(40 - x, y) for x, y in rh[::-1]])
    cut = np.zeros(GX.shape, bool)
    for s in (-1, 1):
        cut |= poly([(20 + s * 3.2, 21.2), (20 + s * 8.5, 17.8), (20 + s * 7.5, 20.8)])          # slanted eyes
        cut |= poly([(20 + s * 26.5 / 2.65 + s * 0, 12.5), (20 + s * 10.2, 6.5), (20 + s * 8.4, 13.5)]) if False else poly([(20 + s * 5.2, 11), (20 + s * 9.6, 6.5), (20 + s * 10.4, 12.5)])
    cut |= poly([(17.6, 30.2), (22.4, 30.2), (20, 32.8)]) | line([(20, 22), (20, 28)], 0.9)
    return paint(img, down(W & ~cut), CREAM)

def d_radiance():           # Cavalier: attacks first in enemy phase, Res+3 to allies -> radiant sun (blue radial)
    img = cb('IconSkill_SID_臨戦態勢', 'radial')
    S = circle(20, 20, 7.0)
    for k in range(16):
        a = np.radians(k * 22.5 - 90); L = 17 if k % 2 == 0 else 12.5; w = 2.4 if k % 2 == 0 else 1.6
        b = np.array([np.cos(a), np.sin(a)]); n = np.array([-b[1], b[0]])
        S |= poly([20 + 9 * b + w * n, 20 + L * b, 20 + 9 * b - w * n])
    S &= ~ring(20, 20, 8.2, 1.0)
    return paint(img, down(S), CREAM)

def d_huntress_arrowhead(): # The Apsara: bow Rng+1, Dex+1 per combat -> large barbed arrowhead reaching far (teal radial)
    img = cb('IconSkill_Bow^q', 'radial')
    R = lambda p: rot(p, 20, 20, 45)
    A = poly(R([(20, 1.5), (29, 17), (23.5, 15), (21.5, 17), (18.5, 17), (16.5, 15), (11, 17)]))
    A |= line(R([(20, 16), (20, 33)]), 3.0)
    for s in (-1, 1): A |= poly(R([(20, 29), (20 + s * 5, 32.5), (20 + s * 5, 38), (20, 35)]))
    ridge = line(R([(20, 5.5), (20, 13.5)]), 1.0)
    L = tline([(5, 25), (12, 18)], 0.6, 2.0) | tline([(15, 35), (22, 28)], 0.6, 2.0)
    return paint(img, down((A & ~ridge) | L), CREAM)

def d_queens_command():     # Bow Adept: +1 gambit use, can't be countered -> royal sceptre with an orb-and-cross head (dark red diamond)
    img = cb('IconSkill_SID_前線計略術', 'horiz')
    S = line([(20, 18), (20, 34.5)], 3.6) | circle(20, 35.5, 2.5) | rrect(20, 21.5, 9, 2.8, 1.2)
    orb = circle(20, 13, 6.0)
    cr = line([(20, 1.2), (20, 7.5)], 2.6) | line([(16.8, 3.8), (23.2, 3.8)], 2.6)
    band = line([(14, 13), (26, 13)], 1.0)
    sp = star4(9, 10, 5.2, 0.2) | star4(31, 13, 4.0, 0.22) | star4(30, 29.5, 3.4, 0.25) | star4(10, 28, 2.8, 0.25)
    return paint(img, down(S | cr | (orb & ~band) | sp), CREAM)

def d_ravens_shadow():      # Badhbh Cath: halves foe's Hit, heals on avoid -> faceless hooded cloak with a shadow offset (dark)
    img = cb('IconSkill_SID_冒険王の英運＋', 'diag', 175, 2, PLUS)
    def cloak(ox, oy):
        P = lambda pts: [(x + ox, y + oy) for x, y in pts]
        C = poly(P(np.concatenate([[(20, 3)], bez((20, 3), (28, 6), (28.5, 15)), bez((28.5, 15), (31, 25), (34, 36)), [(27, 34), (20, 37), (13, 34), (6, 36)],
                                   bez((6, 36), (9, 25), (11.5, 15)), bez((11.5, 15), (12, 6), (20, 3))])))
        face = poly(P(np.concatenate([bez((20, 8.5), (25, 10), (24.5, 17)), bez((24.5, 17), (22, 21), (20, 21.5)), bez((20, 21.5), (18, 21), (15.5, 17)), bez((15.5, 17), (15, 10), (20, 8.5))])))
        folds = line(P([(16, 26), (14.5, 34.5)]), 0.9) | line(P([(24, 26), (25.5, 34.5)]), 0.9)
        return C, face, folds
    Cs, _, _ = cloak(-5, 2); C, face, folds = cloak(2, 0)
    img = paint(img, down(Cs & ~grow_m(C, 1.0)), CREAM, 0.3)
    return paint(img, down(C & ~face & ~folds), CREAM)

def d_defense_chant():      # combat art: Def+ to all allies -> shield bearing a music note (red starburst)
    img = cb('IconSkill_Enemy^q', 'radial')
    Sh = poly(np.concatenate([[(8, 7.5)], bez((8, 7.5), (14, 9), (20, 5.5)), bez((20, 5.5), (26, 9), (32, 7.5)),
                              bez((32, 7.5), (33, 24), (26, 31), (20, 36)), bez((20, 36), (14, 31), (7, 24), (8, 7.5))]))
    N_ = ellipse(16.5, 26, 3.6, 2.7, -20) | line([(19.6, 25), (19.6, 12)], 2.2) | tline(bez((19.6, 12), (25, 13), (25, 19.5)), 3.0, 1.4)
    return paint(img, down(Sh & ~N_), CREAM)

def d_silent_liturgy():     # The Avatar: min 8 damage, magic hit inflicts Silence -> bell struck through (gold)
    img = cb('IconSkill_SID_抑えつけ＋', 'horiz', 60, 3, PLUS)
    B = poly(np.concatenate([bez((20, 7), (13, 7), (13, 15), (12.5, 20)), bez((12.5, 20), (12, 25), (8, 27), (7.5, 29)), [(32.5, 29)],
                             bez((32.5, 29), (32, 27), (28, 25), (27.5, 20)), bez((27.5, 20), (27, 15), (27, 7), (20, 7))]))
    B |= ring(20, 5.5, 2.0, 1.8) | circle(20, 32, 2.8)
    sl = line([(6, 35), (34, 5)], 3.0)
    return paint(img, down((B & ~grow_m(sl, 1.5)) | sl), CREAM)

def d_off_the_leash():      # Mov+1 per defeat (max +3) -> chain snapping apart in the middle with a small burst (dark teal)
    img = cb('IconSkill_SID_加速＋', 'horiz', 140, 2, PLUS)
    d = np.array([1, -1]) / np.sqrt(2); P = lambda t, o=(0, 0): (20 + d[0] * t + o[0], 20 + d[1] * t + o[1])
    def link(t, deg, open_side=0, o=(0, 0)):
        cx, cy = P(t, o); L = ringr(cx, cy, 12, 8.2, 4.1, 2.7, deg)
        if open_side:
            a = np.radians(-deg); u = (GX - cx) * np.cos(a) - (GY - cy) * np.sin(a); v = (GX - cx) * np.sin(a) + (GY - cy) * np.cos(a)
            L &= ~((open_side * u > 2.0) & (np.abs(v) < 1.6))
        return L
    A = link(-17, -45) | link(17, -45)
    B = link(-9, -58, 1); C = link(9, -32, -1)
    A &= ~grow_m(B | C, 0.9)
    ch = A | B | C
    burst = star4(20, 20, 6.5, 0.3) | circle(25.5, 25.5, 1.1) | circle(14.5, 14.5, 1.1)
    return paint(img, down(ch | (burst & ~grow_m(ch, 0.8))), CREAM)

def d_killing_angle():      # Crit+10, effective vs. armored -> spearhead piercing a crested helm (crimson)
    img = cb('IconSkill_SID_直撃', 'diag', 130)
    H = poly(np.concatenate([[(14, 37)], bez((14, 37), (8, 33), (6, 26), (7, 20)), bez((7, 20), (8, 11), (14, 9), (19, 9)),
                             bez((19, 9), (24, 9), (30, 11), (31, 20)), bez((31, 20), (32, 26), (30, 33), (24, 37))]))
    H |= poly(np.concatenate([bez((9, 13), (10, 0.5), (28, 0.5), (29, 13)), [(26, 11)], bez((26, 11), (19, 6.5), (12, 11))]))
    H &= ~line(bez((8.5, 14.5), (19, 6.8), (29.5, 14.5)), 1.1)
    opening = rrect(19, 20.5, 18, 3.4, 1.4) | rrect(19, 29, 4.2, 17, 1.4)
    R = lambda p: rot(np.asarray(p, float) * 1.2, 0, 0, 45) + (27, 17)
    sp = poly(R([(0, 0), (4, -8), (1.6, -14), (-1.6, -14), (-4, -8)])) | line(R([(0, -13), (0, -30)]), 3.0) | poly(R([(-3.5, -14), (3.5, -14), (3.5, -16), (-3.5, -16)]))
    crack = line([(27, 17), (25, 20), (26, 25)], 1.0)
    H &= ~grow_m(sp, 1.1)
    gl = star4(34, 31, 4.0, 0.22)
    return paint(img, down((H & ~(opening | crack)) | sp | gl), CREAM)

def d_sophists_gaze():      # Hit-10 to foes within 2 spaces -> eye with a spiral iris and ripple arcs (dark brown)
    img = cb('IconSkill_SID_技の呪縛', 'ring', 130)
    E = poly(np.concatenate([bez((3, 20), (12, 9), (28, 9), (37, 20)), bez((37, 20), (28, 31), (12, 31), (3, 20))]))
    E &= ~circle(20, 20, 7.6)
    t = np.linspace(0, 1, 90); a = 4.2 * np.pi * t; r = 0.8 + 5.6 * t
    Sp = tline(np.stack([20 + r * np.cos(a), 20 + r * np.sin(a)], 1), 1.9, 2.2)
    Ar = line(arcpts(20, 23, 17, 225, 315), 1.8) | line(arcpts(20, 17, 17, 45, 135), 1.8)
    return paint(img, down(E | Sp | Ar), CREAM)

def d_hamstring():          # sword hit inflicts Spd-4 -> boot cut through at the ankle (dark teal)
    img = cb('IconSkill_SID_速さの呪縛', 'ring', 160)
    Bt = poly(np.concatenate([[(15, 4), (27.5, 4), (27.5, 26)], bez((27.5, 26), (29.5, 28), (30, 31), (30, 36)), [(9, 36)],
                              bez((9, 36), (4, 36), (4, 31), (8, 30)), bez((8, 30), (12, 29), (14.5, 27), (15, 22))]))
    cuts = line([(13.5, 8.5), (29, 8.5)], 1.1) | ellipse(23, 37, 3.6, 1.8)
    sl = tline([(3, 12), (20, 19), (37.5, 25)], 1.0, 3.2)
    gap = grow_m(line([(-2, 11), (20, 19), (42, 26.5)], 0.1), 1.8)
    return paint(img, down((Bt & ~gap & ~cuts) | sl), CREAM)

def d_imperial_decree():    # The Trident: attacks first in enemy phase, Res+3 to allies -> rolled scroll with a wax seal (blue radial)
    img = cb('IconSkill_SID_臨戦態勢', 'radial')
    S = poly([(8, 9), (32, 9), (32, 27), (8, 27)]) | rrect(20, 8, 30, 5.6, 2.8) | rrect(20, 28, 30, 5.6, 2.8)
    cut = line([(6, 10.9), (34, 10.9)], 1.0) | line([(6, 26.1), (34, 26.1)], 1.0) | line([(12, 15.5), (28, 15.5)], 1.2) | line([(12, 19.5), (22, 19.5)], 1.2)
    seal = circle(25, 27.5, 5.6)
    rb = poly([(22.5, 31), (25, 31.5), (22.5, 38), (19.5, 36.5)]) | poly([(27.5, 31), (25, 31.5), (27.5, 38), (30.5, 36.5)])
    S &= ~grow_m(seal | rb, 1.0)
    sc = ring(25, 27.5, 3.4, 1.0)
    return paint(img, down((S & ~cut) | rb | (seal & ~sc)), CREAM)


DESIGNS = [('氷鏡の加護', d_frozen_mirror), ('cls_バトルマスター', d_warriors_momentum), ('cls_シャドーシーカー', d_unseen_step),
           ('cls_ワイズマン', d_sages_grace), ('cls_マスターアーチ', d_deadeye), ('cls_バイヴ・カハ', d_ravens_hex), ('気功', d_qi_gong),
           ('ucls_シモン', d_gamblers_edge), ('ucls_カストール', d_veterans_banner), ('ucls_ティアラ', d_field_tactician),
           ('ucls_ニネ', d_spirit_breath), ('ucls_ザーコネ', d_vultures_dive), ('ucls_カターニャ', d_gathering_gale), ('ucls_マーナ', d_diva),
           ('ucls_ディートリヒ', d_lone_wolf), ('ucls_イシュマール', d_radiance), ('ucls_カーラ', d_huntress_arrowhead),
           ('ucls_アスワン', d_queens_command), ('ucls_フィアナ', d_ravens_shadow), ('守りの歌', d_defense_chant),
           ('ucls_ガンシン', d_silent_liturgy), ('放犬', d_off_the_leash), ('殺角', d_killing_angle), ('詭弁', d_sophists_gaze),
           ('断筋', d_hamstring), ('ucls_ソレル', d_imperial_decree)]
