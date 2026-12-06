"""Batch b2 of the borrowed-icon redesign (same method as redesign.py's pilot): the source's background with its picture
removed, then one new symbol in the source's own symbol colour."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *
# ---------------- local helpers
def dil(m, px):                     # grow a supersampled mask by px pixels (40x40 units)
    m = m.copy()
    for _ in range(int(round(px * SS))):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def over(base, top, gap=1.2): return (base & ~dil(top, gap)) | top
def ellipse(cx, cy, rx, ry, deg=0):
    a = np.radians(deg); x = GX - cx; y = GY - cy; u = x * np.cos(a) + y * np.sin(a); v = -x * np.sin(a) + y * np.cos(a)
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1
def rrect(cx, cy, w, h, r, deg=0):
    pts = []
    for (qx, qy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for t in np.radians(np.linspace(a0, a0 + 90, 8)): pts.append((cx + qx + r * np.cos(t), cy + qy + r * np.sin(t)))
    return rot(pts, cx, cy, deg)
def heart_pts(cx, cy, s):
    t = np.linspace(0, 2 * np.pi, 120)
    return np.stack([cx + s * 16 * np.sin(t) ** 3 / 16, cy - s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1)
def drop(cx, cy, r): return circle(cx, cy, r) | poly([(cx - r * 0.95, cy - r * 0.3), (cx, cy - r * 2.3), (cx + r * 0.95, cy - r * 0.3)])
def clean_h(a, sym, thr=60, grow=2):  # horizontal streak backgrounds: clean along rows (transpose, 'vert', transpose back)
    return clean_bg(a.transpose(1, 0, 2).copy(), sym, 'vert', thr, grow).transpose(1, 0, 2).copy()
def mapstyle(srcname, F, ow=2.0):     # map status style: coloured fill, dark outline, no background
    a = src(srcname); img = np.zeros_like(a)
    fill = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) > 120)][:, :3], 0); dark = np.median(a[(a[..., 3] > 250) & (a[..., :3].mean(-1) < 60)][:, :3], 0)
    O = dil(F, ow); img[..., 3] = down(O) * 255; img[..., :3] = dark
    return paint(img, down(F), fill)
def noplus(a):                       # paint over the source's '+' badge so clean_bg removes it with the picture
    a = a.copy(); a[26:39, 26:39, :3] = CREAM; return a
def closed(pts): pts = np.asarray(pts, float); return np.vstack([pts, pts[:1]])

# ---------------- designs
def d_sleight_of_hand():    # Anna: buffs after Foul Play -> three fanned playing cards, front card with a diamond (teal streaks)
    a = src('IconSkill_SID_影晦まし'); a[..., :3] = paint(a.copy(), down(poly([(3, 3), (24, 3), (24, 27), (38, 38), (38, 41), (3, 41)])), CREAM)[..., :3]
    img = clean_h(a, CREAM, thr=80, grow=2)
    M = np.zeros(GX.shape, bool)
    for deg in (-28, 28, 0):
        c = rrect(20, 18, 14, 20, 2.2); c = rot(c, 20, 35, deg); M = over(M, poly(c), 1.3)
    dia = poly([(20, 12), (24, 18), (20, 24), (16, 18)])
    sp = star4(33, 7, 5, 0.2)
    img = paint(img, down((M & ~dia) | sp), CREAM)
    return img

def d_moonlit_refrain():    # song buff -> beamed eighth notes under a small crescent moon (blue rings)
    img = clean_bg(src('IconSkill_SID_暗月'), CREAM, 'ring', thr=70)
    N_ = ellipse(13, 31, 4.6, 3.4, -20) | ellipse(28, 28, 4.6, 3.4, -20)
    N_ |= line([(17, 30), (17, 13)], 2.6) | line([(32, 27), (32, 10)], 2.6)
    N_ |= poly([(15.7, 12), (33.3, 8), (33.3, 12.4), (15.7, 16.4)])
    moon = circle(8.5, 9, 5.2) & ~circle(11, 7.2, 4.4)
    sp = star4(24.5, 20, 3.2, 0.25)
    img = paint(img, down(N_ | moon | sp), CREAM)
    return img

def d_dragons_descent():    # Bau Lord: Str+3, Def+2 -> lance diving down between dragon wings (dark dragon frame)
    img = clean_bg(src('IconDragon^q'), CREAM, 'ring')
    L = line([(20, 3), (20, 25)], 3.2) | poly([(15.5, 24), (24.5, 24), (20, 37)])
    W = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        X = lambda p: [(20 + sgn * (x - 20), y) for x, y in p]
        pts = np.concatenate([X(bez((22, 10), (27, 4), (36, 4))), X([(34.5, 16)]), X(bez((34.5, 16), (32, 12.5), (29, 16))),
                              X(bez((29, 16), (27, 13), (24, 19)))])
        W |= poly(pts)
    img = paint(img, down(over(W, L, 1.0)), CREAM)
    return img

def d_quick_fingers():      # Trickster: Lck, Hit, Avo -> open hand snatching a flipped coin (olive)
    img = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'ring', thr=70)
    palm = poly(rrect(20, 31, 19, 14, 4.5))
    fing = line([(12.5, 27), (10, 17.5)], 3.8) | line([(17.5, 26), (16.5, 15)], 3.8) | line([(22.5, 26), (23.5, 15)], 3.8) | line([(27.5, 27), (30, 18.5)], 3.6)
    thumb = line([(12, 33), (6, 26.5)], 4.0)
    H = palm | fing | thumb
    coin = circle(20, 7, 5.0) & ~ring(20, 7, 3.0, 1.1)
    mot = line([(8, 4), (12.5, 5.5)], 1.8) | line([(7, 9), (12, 9)], 1.8) | line([(27.5, 5.5), (32, 4)], 1.8) | line([(28, 9), (33, 9)], 1.8)
    img = paint(img, down(H | coin | mot), CREAM)
    return img

def d_undying_might():      # The Eternal: HP+10, Str+3 -> ankh, the sign of everlasting life (red rays)
    img = clean_bg(noplus(src('IconSkill_SID_鉄血＋')), CREAM, 'radial', thr=70, grow=3)
    loop = ellipse(20, 11.5, 6.6, 8.2) & ~ellipse(20, 12, 3.0, 4.6)
    bar = poly([(7, 18.5), (33, 18.5), (33, 23), (7, 23)]) | poly([(5.5, 17), (8, 20.75), (5.5, 24.5)]) | poly([(34.5, 17), (32, 20.75), (34.5, 24.5)])
    stem = poly([(17.6, 22), (22.4, 22), (24.5, 37), (15.5, 37)])
    sp = star4(32, 8, 4.5, 0.2) | star4(8.5, 31, 3.2, 0.25)
    img = paint(img, down(loop | bar | stem | sp), CREAM)
    return img

def d_rune_blade():         # Valkyrium: Mag+2, Spd+2 -> upright sword with glowing rune cuts (dark red panes)
    img = clean_bg(src('IconSkill_SID_至高の閃き'), CREAM, 'diag', thr=70)
    S = poly([(20, 2), (23.6, 6.5), (23.4, 26), (16.6, 26), (16.4, 6.5)])
    S |= poly(rrect(20, 27.3, 17, 3, 1.2)) | line([(20, 28.8), (20, 34)], 3.2) | circle(20, 35.4, 2.2)
    runes = poly([(20, 7), (22, 10), (20, 13), (18, 10)]) | line([(17.8, 15), (20, 17.6), (22.2, 15)], 1.4) | line([(20, 19.8), (20, 24.5)], 1.4) | line([(17.8, 22), (22.2, 22)], 1.4)
    sp = star4(9, 11, 5.5, 0.2) | star4(31.5, 17, 4, 0.22) | star4(9.5, 25, 2.6, 0.25)
    img = paint(img, glow(down(S), 1.5) * 0.8, CREAM, 0.6)
    img = paint(img, down((S & ~runes) | sp), CREAM)
    return img

def d_ever_ready():         # Shido: Spd+2, Crit+10 -> katana half drawn from its scabbard, glint on the blade (blue rays)
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70)
    R = lambda p: rot(p, 20, 20, 45)
    pts_sc = R(rrect(20, 28.5, 5.6, 20, 2.0)); pts_bl = R([(18.6, 18.8), (21.4, 18.8), (21.4, 13.4), (18.6, 13.4)])
    pts_gd = R(rrect(20, 12, 11, 2.8, 1.1)); pts_gp = R(rrect(20, 3.5, 4.4, 13, 1.6))
    S = poly(pts_sc) | poly(pts_bl) | poly(pts_gd) | poly(pts_gp)
    cuts = np.zeros(GX.shape, bool)
    for y in (0, 3.5, 7):
        cuts |= line(R([(18.2, y - 1), (21.8, y + 1)]), 0.9)
    cuts |= line(R([(17.2, 19.8), (22.8, 19.8)]), 0.9)
    (gx, gy), = R([(20, 16)]); sp = star4(gx + 4, gy + 4, 6, 0.16)
    img = paint(img, down((S & ~cuts) | sp), CREAM)
    return img

def d_red_harvest():        # Battlemaster: heals a third of damage dealt -> scythe with a drop of blood (red rays)
    img = clean_bg(noplus(src('IconSkill_SID_鉄血＋')), CREAM, 'radial', thr=70, grow=3)
    blade = circle(21, 17, 13.5) & ~circle(24.5, 20.5, 10.8) & ~poly([(12, 31), (36, 21), (40, 40), (12, 40)])
    shaft = line([(13.5, 27.5), (5.5, 36.5)], 4.4) | line([(11, 26), (16, 30.5)], 2.4)
    d = drop(29, 32, 4.0)
    img = paint(img, down(shaft | blade | d), CREAM)
    return img

def d_berserkers_feast():   # Battlemaster: Bld+6, heals on hit -> meat drumstick with a bite taken out (red streaks)
    img = clean_bg(src('IconSkill_SID_ピュトーンの流儀'), CREAM, 'radial', thr=70, grow=3)
    meat = ellipse(16, 16, 11, 8.5, 45)
    bite = circle(9.5, 6.5, 3.4) | circle(6, 10.5, 3.0) | circle(5.5, 5.5, 3.5)
    bone = line([(22, 22), (30, 30)], 4.0) | circle(29.5, 33, 3.0) | circle(33, 29.5, 3.0)
    sp = star4(32, 9, 5, 0.2)
    M = (meat & ~bite) | bone
    shine = line(bez((10, 17), (11, 12), (15, 9.5)), 1.4)
    img = paint(img, down(M | sp), CREAM); img = paint(img, down(shine & M), (150, 70, 70), 0.6)
    return img

def d_legion_shield():      # Castle Knight: magic damage x0.7, +1 gambit use -> a wall of three tower shields (dark red)
    img = clean_bg(src('IconSkill_SID_猛盾'), CREAM, 'diag')
    l = poly(rrect(9.5, 19, 11, 22, 2.5)); r = poly(rrect(30.5, 19, 11, 22, 2.5)); m = poly(rrect(20, 21, 13.5, 27, 3))
    M = over(l | r, m, 1.4)
    boss = ring(20, 21, 3.2, 1.6) | ring(9.5, 19, 2.2, 1.3) | ring(30.5, 19, 2.2, 1.3)
    img = paint(img, down(M & ~boss), CREAM)
    return img

def d_sea_tyrant():         # Sentinel: heals on defeat, effective vs. flying -> trident rising from a wave (green)
    img = clean_bg(src('IconSkill_SID_破戒の法'), CREAM, 'adiag', thr=70, grow=3)
    T = line([(20, 15), (20, 31)], 3.2)
    T |= line(np.concatenate([bez((10.5, 6), (10.5, 17), (20, 17)), bez((20, 17), (29.5, 17), (29.5, 6))]), 3.0)
    T |= line([(20, 17), (20, 5)], 3.0)
    for x, y in ((10.5, 6.5), (20, 5.5), (29.5, 6.5)): T |= poly([(x - 3.2, y + 1), (x, y - 5), (x + 3.2, y + 1)])
    wave = poly(np.concatenate([[(3, 38)], bez((3, 31), (9, 27), (15, 31)), bez((15, 31), (20, 34), (25, 31)), bez((25, 31), (31, 27), (37, 31)), [(37, 38)]]))
    img = paint(img, down(over(T, wave, 1.2)), CREAM)
    return img

def d_cliffside_fang():     # Bau Lord: effective vs. dragons, Atk+5 after a kill -> a great curved fang (olive streaks)
    img = clean_bg(src('IconSkill_SID_秘伝の技'), CREAM, 'radial', thr=95, grow=3)
    jaw = line(bez((3, 6), (20, 16), (37, 6)), 5.0)
    F = jaw
    for sgn in (-1, 1):
        X = lambda p: [(20 + sgn * (x - 20), y) for x, y in p]
        F |= poly(np.concatenate([X(bez((6, 8), (5.5, 21), (9, 29), (15, 36))), X(bez((15, 36), (13, 27), (13.5, 18), (16.5, 11)))]))
    img = paint(img, down(F), CREAM)
    return img

def d_sky_drill():          # Celestial Trooper: +2 combat arts, heals -> spiralled drill lance driving upward (red rays)
    img = clean_bg(src('IconSkill_SID_大技'), CREAM, 'radial', thr=70, grow=3)
    R = lambda p: rot(p, 20, 20, -35)
    cone = poly(R([(20, 1), (29, 27), (11, 27)]))
    grooves = np.zeros(GX.shape, bool)
    for y in (8, 14, 20, 26):
        grooves |= line(R([(10, y + 2.5), (30, y - 2.5)]), 1.3)
    base = poly(R(rrect(20, 29.5, 12, 4, 1.5))) | line(R([(20, 31), (20, 37)]), 4.0)
    speed = line([(4, 26), (11, 33)], 1.8) | line([(3, 33), (7, 37)], 1.8) | line([(9, 37), (12, 39)], 1.8)
    img = paint(img, down((cone & ~grooves) | over(base, cone, 0.9) & ~cone | speed), CREAM)
    img = paint(img, down(cone & ~grooves), CREAM)
    return img

def d_crowds_darling():     # Dancer: Cha up, Confusion on hit -> heart lit by two spotlight beams from above (teal streaks)
    img = clean_h(src('IconSkill_SID_加速'), CREAM)
    beams = poly([(2, 0), (8, 0), (25, 33), (10, 37)]) | poly([(32, 0), (38, 0), (30, 37), (15, 33)])
    H = poly(heart_pts(20, 25, 10.5))
    sp = star4(8, 31, 3.6, 0.22) | star4(33, 30, 3.0, 0.25)
    img = paint(img, down(beams & ~dil(H, 1.2)), CREAM, 0.4)
    img = paint(img, down(H | sp), CREAM)
    return img

def d_twin_tomes():         # Caladrius: sure hit, white magic uses x2 -> two tomes side by side (olive)
    img = clean_bg(src('IconSkill_SID_安全策'), CREAM, 'ring', thr=70, grow=3)
    b1 = rrect(14, 21, 13, 22, 1.5, -12); b2 = rrect(26.5, 19, 13, 22, 1.5, 12)
    M = over(poly(b1), poly(b2), 1.4)
    sp1 = line(rot([(23.5, 9), (23.5, 29)], 26.5, 19, 12), 1.0)
    (cx, cy), = rot([(28, 18)], 26.5, 19, 12)
    cross = line(rot([(28, 14), (28, 22)], 26.5, 19, 12), 1.8) | line(rot([(24.8, 17.2), (31.2, 17.2)], 26.5, 19, 12), 1.8)
    img = paint(img, down(M & ~sp1 & ~cross), CREAM)
    return img

def d_careful_nurse():      # Wiseman: free healing, no crits taken -> heart with a healer's cross (teal rays)
    img = clean_bg(src('IconSkill_White^q'), CREAM, 'radial', thr=70, grow=3)
    H = poly(heart_pts(20, 21, 15.5))
    cross = poly(rrect(20, 19.5, 4.2, 13, 0.8)) | poly(rrect(20, 19.5, 13, 4.2, 0.8))
    sp = star4(33, 7, 4.5, 0.2)
    img = paint(img, down((H & ~cross) | sp), CREAM)
    return img

def d_time_slip():          # The Apsara: attacks first, follow-up before counter -> tilted hourglass with motion arcs (blue rays)
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70)
    R = lambda p: rot(p, 20, 20, -25)
    bars = poly(R(rrect(20, 5, 20, 3.6, 1.4))) | poly(R(rrect(20, 35, 20, 3.6, 1.4)))
    glass = np.concatenate([bez((12.5, 7), (12.5, 16), (19, 18), (19, 20)), bez((19, 20), (19, 22), (12.5, 24), (12.5, 33)),
                            bez((27.5, 33), (27.5, 24), (21, 22), (21, 20)), bez((21, 20), (21, 18), (27.5, 16), (27.5, 7))])
    G = line(R(closed(glass)), 2.2)
    sand = poly(R(np.concatenate([[(14, 31.5)], bez((15.5, 27), (20, 25), (24.5, 27)), [(26, 31.5)]]))) | poly(R([(16, 10), (24, 10), (20, 15)]))
    sand |= line(R([(20, 18), (20, 26)]), 1.0)
    arcs = line(bez((5, 14), (3, 22), (7, 30)), 2.0) | line(bez((34, 10), (37, 18), (34.5, 26)), 2.0)
    img = paint(img, down(bars | G | sand | arcs), CREAM)
    return img

def d_heavy_draw():         # Bow Adept: bow damage x1.5 -> fully drawn bow with a nocked arrow (dark teal)
    img = clean_bg(src('IconSkill_SID_血の騒ぎ'), CREAM, 'vert', thr=70, grow=3)
    R = lambda p: rot(p, 20, 20, -45)
    limb = R(bez((5, 25), (9, 5), (31, 5), (35, 25)))
    B = tline(limb[:20], 2.0, 3.8) | tline(limb[19:], 3.8, 2.0)
    S = line(R([(5, 25), (20, 34), (35, 25)]), 1.3)
    A = line(R([(20, 36), (20, 4)]), 2.2) | poly(R([(16, 8), (20, 0.5), (24, 8)]))
    A |= poly(R([(20, 31), (16.5, 34), (16.5, 38), (20, 35)])) | poly(R([(20, 31), (23.5, 34), (23.5, 38), (20, 35)]))
    img = paint(img, down(B | S | A), CREAM)
    return img

def d_supply_line():        # Valkyrium: magic uses x2, heals -> supply crate in 3/4 view (teal rays)
    img = clean_bg(src('IconSkill_Black^q'), CREAM, 'radial', thr=70, grow=3)
    front = poly([(6, 17), (26, 17), (26, 35), (6, 35)])
    top = poly([(6, 17), (14, 9), (34, 9), (26, 17)]); side = poly([(26, 17), (34, 9), (34, 27), (26, 35)])
    edges = line([(6, 17), (26, 17), (34, 9)], 1.2) | line([(26, 17), (26, 35)], 1.2)
    planks = line([(8, 23), (24, 23)], 1.0) | line([(8, 29), (24, 29)], 1.0) | line([(8.5, 19.5), (23.5, 32.5)], 2.6)
    frame = line(closed([(8, 19), (24, 19), (24, 33), (8, 33)]), 1.0)
    M = front | top | side
    img = paint(img, down(M & ~edges & ~frame), CREAM)
    img = paint(img, down((planks & front) & ~edges & ~frame), (95, 120, 115), 0.75)
    img = paint(img, down(side & ~edges), (60, 100, 98), 0.25)
    return img

def d_song_of_warding():    # Mana: Underworld Boon to allies -> music note in front of a shield (purple orb, combat art)
    a = src('IconBlazeArts_HellPoint^q'); img = clean_bg(a, (255, 230, 240), 'ring', thr=110, grow=2)
    sh = poly(np.concatenate([[(17, 8), (34, 8)], bez((34, 8), (35, 22), (31, 29), (25.5, 33)), bez((25.5, 33), (20, 29), (16, 22), (17, 8))]))
    note = circle(12.5, 29, 4.2) | line([(16.2, 29), (16.2, 8)], 2.4) | tline(bez((16.2, 8), (22, 10), (23, 16)), 3.6, 1.6)
    M = over(sh, note, 1.4)
    core = poly(np.concatenate([[(21.5, 11.5), (31, 11.5)], bez((31, 11.5), (31.5, 21), (29, 25.5), (25.8, 28.5)), bez((25.8, 28.5), (22.5, 25.5), (20.5, 21), (21.5, 11.5))])) & ~dil(note, 1.4)
    G = down(M)
    img = paint(img, glow(G, 1.6) * 1.2, (255, 90, 160), 0.9); img = paint(img, G, (255, 236, 240)); img = paint(img, down(core), (255, 120, 150))
    return img

def d_ember_mark():         # magic hit inflicts Def/Res Shift -> flame inside a branding seal ring (map status style)
    fl = poly(np.concatenate([bez((20, 33), (12, 32), (11, 24), (15, 18)), bez((15, 18), (15.5, 22), (17, 23), (18, 21.5)),
                              bez((18, 21.5), (17, 16), (19, 12), (22, 8)), bez((22, 8), (22.5, 14), (29, 18), (28, 26)),
                              bez((28, 26), (27.5, 31), (24, 33), (20, 33))]))
    core = poly(np.concatenate([bez((20.5, 31), (17, 30), (17.5, 26), (20, 23)), bez((20, 23), (21, 26), (24.5, 26.5), (24, 29)), bez((24, 29), (23.5, 31), (22, 31.2), (20.5, 31))]))
    F = ring(20, 20, 15.5, 3.2) | (fl & ~core)
    return mapstyle('OnMap_IconBadStatus_Invert^q', F)

def d_tyrants_command():    # Great Knight: Atk+3 attacking first, acts again after a kill -> armoured gauntlet pointing forward (red rays)
    img = clean_bg(noplus(src('IconSkill_SID_攻撃陣形＋')), CREAM, 'radial', thr=70, grow=3)
    cuff = poly([(2.5, 12.5), (11.5, 16), (11.5, 33), (2.5, 36.5)])
    hand = poly(rrect(18.5, 25, 13, 15, 3.5))
    curl = poly(rrect(24, 24.5, 7, 4.6, 2.1)) | poly(rrect(23.5, 29, 7, 4.6, 2.1)) | poly(rrect(22.5, 33.2, 6, 4.2, 2.0))
    idx = poly(rrect(28.5, 18.8, 18, 5.4, 2.6))
    thumb = poly(rrect(19, 14.5, 9, 4.8, 2.3))
    M = over(cuff, hand, 1.1)
    for p in (curl, thumb, idx): M = over(M, p, 1.0)
    cuts = line([(30.5, 16), (30.5, 21.6)], 1.1) | line([(7, 15.5), (7, 33.5)], 1.1)
    img = paint(img, down(M & ~cuts), CREAM)
    return img
def d_pilgrims_fist():      # Awakened: Mag-4 aura, heals on defeat -> raised fist with prayer beads at the wrist (dark red)
    img = clean_bg(src('IconSkill_SID_技の呪縛'), CREAM, 'radial', thr=80, grow=3)
    F = poly(rrect(20, 16, 21, 19, 4.5))
    knuck = line([(14.8, 7.5), (14.8, 17)], 1.2) | line([(20, 7), (20, 17)], 1.2) | line([(25.2, 7.5), (25.2, 17)], 1.2)
    thumb = poly(rrect(17, 20, 15, 5.5, 2.6))
    wrist = poly([(13, 25), (27, 25), (26, 38), (14, 38)])
    M = over(F & ~knuck, thumb, 1.0) | wrist & ~dil(F, 1.0)
    beads = np.zeros(GX.shape, bool)
    for x in np.linspace(12, 28, 4): beads |= circle(x, 30.5, 2.6)
    M = over(M, beads, 1.0)
    img = paint(img, down(M), CREAM)
    return img

def d_scholars_rebuke():    # magic hit inflicts Res-5 -> open book struck by a teacher's rod (dark red)
    img = clean_bg(src('IconSkill_SID_技の呪縛'), CREAM, 'radial', thr=80, grow=3)
    lp = np.concatenate([bez((4, 22), (10, 20), (16, 21), (19.2, 24)), [(19.2, 36)], bez((19.2, 36), (16, 33), (10, 32), (4, 34))])
    rp = [(40 - x, y) for x, y in lp]
    B = poly(lp) | poly(rp)
    lines = np.zeros(GX.shape, bool)
    for k in (0, 4, 8):
        lines |= line(bez((7, 25.5 + k * 0.85 - 0.5 + k * 0.0), (11, 24 + k), (16.5, 25.5 + k)), 1.0)
        lines |= line(bez((33, 25.5 + k * 0.85 - 0.5), (29, 24 + k), (23.5, 25.5 + k)), 1.0)
    rod = tline([(35, 3), (15, 17)], 3.4, 2.2) | circle(35, 3, 2.0)
    burst = line([(7, 11), (11, 15)], 2.0) | line([(13, 6.5), (14.5, 12)], 2.0) | line([(5, 18.5), (10.5, 18.5)], 2.0)
    img = paint(img, down((B & ~lines) | rod | burst), CREAM)
    return img

def d_flawless_plan():      # Hit+20, Crit+10 attacking first -> bold check mark inside a ring, small sparkle (blue rays)
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70)
    C = ring(19, 22, 14, 3.2) | line([(11.5, 22), (17.5, 28.5), (28.5, 14)], 4.6)
    sp = star4(33, 7, 5.5, 0.18)
    img = paint(img, down(over(C, sp, 1.2)), CREAM)
    return img

def d_augury():             # halves foe's Hit -> crystal ball with an eye inside, on a stand (red-brown)
    img = clean_bg(noplus(src('IconSkill_SID_冒険王の英運＋')), CREAM, 'adiag', thr=70, grow=3)
    ball = circle(20, 17, 12)
    eye = poly(np.concatenate([bez((11, 17), (15, 11), (25, 11), (29, 17)), bez((29, 17), (25, 23), (15, 23), (11, 17))]))
    pupil = circle(20, 17, 3.0)
    stand = poly([(11, 37), (14, 29), (26, 29), (29, 37)])
    sp = star4(33, 7, 4.5, 0.2) | star4(6.5, 8, 3.2, 0.25)
    M = over(stand, ball, 1.2)
    img = paint(img, down((M & ~(eye & ~pupil)) | sp), CREAM)
    return img

DESIGNS = [('妙手', d_sleight_of_hand), ('月下の余韻曲', d_moonlit_refrain), ('cls_ドラゴンマスター', d_dragons_descent),
           ('cls_トリックスター', d_quick_fingers), ('cls_ジ・エターナル', d_undying_might), ('cls_ヴァルキュリウム', d_rune_blade),
           ('cls_シドー', d_ever_ready), ('ucls_ミカエラ', d_red_harvest), ('ucls_マジーデ', d_berserkers_feast),
           ('ucls_セントリオン', d_legion_shield), ('ucls_エスメラルダ', d_sea_tyrant), ('ucls_ゲイツ', d_cliffside_fang),
           ('ucls_ロレッタ', d_sky_drill), ('ucls_レダ', d_crowds_darling), ('ucls_ヌディーヌ', d_twin_tomes),
           ('ucls_ソフィア', d_careful_nurse), ('ucls_フォトナ', d_time_slip), ('ucls_イニオニ', d_heavy_draw),
           ('ucls_ボナパルテ', d_supply_line), ('冥護の歌', d_song_of_warding), ('燼印', d_ember_mark),
           ('ucls_ギルキルス', d_tyrants_command), ('ucls_シンラ', d_pilgrims_fist), ('叱責', d_scholars_rebuke),
           ('万全', d_flawless_plan), ('預兆', d_augury)]
