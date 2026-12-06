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
def streak(p0, p1, p2, w=2.6):        # long tapered motion stroke
    return tline(bez(p0, p1, p2, n=24), w, 0.5)
def closed(pts): pts = np.asarray(pts, float); return np.vstack([pts, pts[:1]])

# ---------------- designs
def d_sleight_of_hand():    # Anna: buffs after Foul Play -> a dagger flipped through the air, long arc streaks (teal streaks)
    a = src('IconSkill_SID_影晦まし'); a[..., :3] = paint(a.copy(), down(poly([(3, 3), (24, 3), (24, 27), (38, 38), (38, 41), (3, 41)])), CREAM)[..., :3]
    img = clean_h(a, CREAM, thr=80, grow=2)
    R = lambda p: rot(p, 20, 20, -40)
    D = poly(R([(20, -1), (24, 5), (23.6, 23), (16.4, 23), (16, 5)])) | poly(R(rrect(20, 24.5, 18, 3.6, 1.5)))
    D |= poly(R(rrect(20, 30.5, 4.6, 9, 1.8))) | circle(*R([(20, 36.5)])[0], 3.0)
    cuts = line(R([(20, 5), (20, 21)]), 1.2) | line(R([(18.5, 28.5), (21.5, 30)]), 0.9) | line(R([(18.5, 31.5), (21.5, 33)]), 0.9)
    arc = streak((9, 37), (1, 22), (10, 7), 3.0) | streak((31, 4), (40, 16), (31, 32), 3.0)
    sp = star4(33, 33, 4.5, 0.2)
    img = paint(img, down(arc), CREAM, 0.75)
    img = paint(img, down((D & ~cuts) | sp), CREAM)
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
    L = line([(20, 1), (20, 25)], 3.6) | poly([(15, 23.5), (25, 23.5), (20, 38)])
    W = np.zeros(GX.shape, bool); bones = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        X = lambda p: [(20 + sgn * (x - 20), y) for x, y in p]
        pts = np.concatenate([X(bez((22, 10), (27, 3.5), (36, 3.5))), X([(34.5, 16)]), X(bez((34.5, 16), (32, 12.5), (29, 16))),
                              X(bez((29, 16), (27, 13), (24, 19)))])
        W |= poly(pts)
        bones |= line(X([(25, 9.5), (32, 6)]), 1.0) | line(X([(25.5, 12), (31.5, 13)]), 1.0)
    img = paint(img, down(over(W & ~bones, L, 1.0)), CREAM)
    img = paint(img, down(line([(20, 26.5), (20, 33)], 1.0)), (90, 80, 72), 0.7)
    return img

def d_quick_fingers():      # Trickster: Lck, Hit, Avo -> a gloved hand palming a cut gem, glint and sleight streak (olive)
    img = clean_bg(src('IconSkill_SID_悪運'), CREAM, 'ring', thr=70, grow=3)
    R = lambda p: rot(np.asarray(p, float) + (0, 3), 20, 27, -15)
    palm = poly(R(rrect(20, 29, 17, 14, 4.5)))
    fing = np.zeros(GX.shape, bool)
    for x0, x1, top in ((13.4, 12.8, 17), (17.8, 17.6, 14.5), (22.2, 22.5, 14.5), (26.6, 27.4, 16.5)):
        fing |= line(R([(x0, 27), (x1, top)]), 4.3)
    thumb = line(R([(12.5, 32), (7, 24.5)]), 4.4)
    cuff = poly(R(rrect(20, 38.5, 19, 6, 1.6)))
    splits = line(R([(15.6, 26), (15.3, 18)]), 0.9) | line(R([(20, 26), (20, 16)]), 0.9) | line(R([(24.4, 26), (24.7, 17)]), 0.9)
    H = over(palm | fing | thumb, cuff, 1.0)
    cuffline = line(R([(12, 38.5), (28, 38.5)]), 1.0)
    gem = poly([(15, 2), (25, 2), (28.5, 6.5), (20, 16), (11.5, 6.5)])
    facets = line([(12, 6.5), (28, 6.5)], 1.0) | line([(15, 2.3), (17.5, 6.5), (20, 15)], 1.0) | line([(25, 2.3), (22.5, 6.5), (20, 15)], 1.0)
    st = streak((3, 22), (3, 12), (9, 4), 2.6)
    sp = star4(31, 15, 5, 0.18)
    img = paint(img, down(st), CREAM, 0.7)
    img = paint(img, down((H & ~splits & ~cuffline) & ~dil(gem, 1.5)), CREAM)
    img = paint(img, down((gem & ~facets) | sp), CREAM)
    return img

def d_undying_might():      # The Eternal: HP+10, Str+3 -> a phoenix rising out of flames, wings raised (red rays)
    img = clean_bg(noplus(src('IconSkill_SID_鉄血＋')), CREAM, 'radial', thr=110, grow=3)
    W = np.zeros(GX.shape, bool); cuts = np.zeros(GX.shape, bool)
    for sgn in (-1, 1):
        X = lambda p: [(20 + sgn * (x - 20), y) for x, y in p]
        W |= poly(np.concatenate([X(bez((23, 18), (27, 9), (33, 4), (39, 2))), X([(38, 8), (40, 11), (36, 14.5), (37.5, 18), (32, 20.5), (32.5, 24)]), X([(23.5, 24)])]))
        cuts |= line(X([(25.5, 18.5), (35, 7.5)]), 1.1) | line(X([(26, 21), (34.5, 14.5)]), 1.1) | line(X([(26, 23), (31, 20.5)]), 1.1)
    body = ellipse(20, 21.5, 3.8, 7.5)
    head = circle(20, 11, 3.4) | poly([(22.8, 9.8), (27.5, 11.5), (22.8, 13.2)])
    crest = tline([(18.6, 8.5), (14.5, 2)], 2.4, 0.7) | tline([(20.3, 8), (19, 0.5)], 2.4, 0.7)
    eye = circle(21.2, 10.5, 0.75)
    fl = poly(np.concatenate([[(5, 41)], bez((5, 35), (8, 32), (10, 27)), bez((10, 27), (12, 31.5), (14, 32.5), (15.5, 30.5)),
                              bez((15.5, 30.5), (17, 33), (18.5, 33), (20, 29.5)), bez((20, 29.5), (21.5, 33), (23, 33), (24.5, 30.5)),
                              bez((24.5, 30.5), (26, 32.5), (28, 31.5), (30, 27)), bez((30, 27), (32, 32), (35, 35), (35, 41))]))
    finner = line(bez((12, 40), (13, 36), (15, 34.5)), 1.1) | line(bez((28, 40), (27, 36), (25, 34.5)), 1.1) | line([(20, 41), (20, 35.5)], 1.1)
    Bd = body | head | crest
    B = over(W & ~cuts, Bd, 1.1)
    img = paint(img, down(fl & ~finner & ~dil(body, 1.2)), CREAM)
    img = paint(img, down(B & ~eye), CREAM)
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
    S = poly(R(rrect(20, 29.5, 7.2, 23, 2.6))) | poly(R([(18.3, 18.4), (21.7, 18.4), (21.7, 13.6), (18.3, 13.6)]))
    S |= poly(R(rrect(20, 12, 13.5, 3.4, 1.4))) | poly(R(rrect(20, 2.5, 5.4, 15, 2.0)))
    cuts = np.zeros(GX.shape, bool)
    for y in (-2, 2, 6):
        cuts |= line(R([(17.8, y - 1.2), (22.2, y + 1.2)]), 1.0) | line(R([(22.2, y - 1.2), (17.8, y + 1.2)]), 1.0)
    cuts |= line(R([(16.6, 20.5), (23.4, 20.5)]), 1.0) | line(R([(18.8, 23), (18.8, 39)]), 0.9)
    (gx, gy), = R([(20, 16)]); sp = star4(gx + 4, gy + 4, 7, 0.15)
    st = streak((3, 22), (8, 14), (16, 8), 2.4) | streak((22, 36), (30, 32), (36, 24), 2.4)
    img = paint(img, down(st), CREAM, 0.7)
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
    l = poly(rrect(9, 19, 12, 24, 2.5)); r = poly(rrect(31, 19, 12, 24, 2.5)); m = poly(rrect(20, 21.5, 15, 30, 3))
    M = over(l | r, m, 1.4)
    rims = line(closed(rrect(20, 21.5, 11, 26, 2)), 1.0) | line(closed(rrect(9, 19, 8, 20, 1.6)), 0.9) | line(closed(rrect(31, 19, 8, 20, 1.6)), 0.9)
    boss = ring(20, 21.5, 3.0, 1.4) | line([(20, 9.5), (20, 18)], 1.0) | line([(20, 25), (20, 33.5)], 1.0)
    img = paint(img, down(M & ~boss & ~(rims & M)), CREAM)
    img = paint(img, down(rims & l & ~dil(m, 1.4) | rims & r & ~dil(m, 1.4)), (110, 45, 45), 0.0)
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
    b1 = rrect(13.5, 21, 14, 25, 1.6, -12); b2 = rrect(27, 19, 14, 25, 1.6, 12)
    M = over(poly(b1), poly(b2), 1.4)
    R2 = lambda p: rot(p, 27, 19, 12); R1 = lambda p: rot(p, 13.5, 21, -12)
    cuts = line(R2([(23.2, 7), (23.2, 31)]), 1.1) | line(R1([(9.7, 9), (9.7, 33)]), 1.1)
    cuts |= line(R2([(28.5, 13), (28.5, 25)]), 2.0) | line(R2([(24.8, 17), (32.2, 17)]), 2.0)
    cuts |= line(R2([(25, 29), (32, 29)]), 0.9) | line(R1([(11.5, 31), (18.5, 31)]), 0.9) | line(R1([(11.5, 13), (18.5, 13)]), 0.9)
    sp = star4(35, 5, 4, 0.2)
    img = paint(img, down((M & ~cuts) | sp), CREAM)
    return img

def d_careful_nurse():      # Wiseman: free healing, no crits taken -> heart glowing with a healing light (teal rays)
    img = clean_bg(src('IconSkill_White^q'), CREAM, 'radial', thr=70, grow=3)
    H = poly(heart_pts(20, 21, 16.5))
    star = star4(20, 19, 9, 0.2)
    shine = line(bez((9, 13), (9.5, 9), (13, 8)), 1.5)
    sp = star4(34, 6, 4.5, 0.2) | star4(5.5, 33, 3.2, 0.25)
    img = paint(img, glow(down(H), 1.8) * 0.9, CREAM, 0.5)
    img = paint(img, down((H & ~star & ~shine) | sp), CREAM)
    img = paint(img, down(star & ~star4(20, 19, 5.5, 0.2)), (150, 190, 175), 0.5)
    return img

def d_time_slip():          # The Apsara: attacks first, follow-up before counter -> tilted hourglass swept by motion streaks (blue rays)
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70)
    R = lambda p: rot((np.asarray(p, float) - 20) * 1.06 + 20, 20, 20, -25)
    bars = poly(R(rrect(20, 5, 21, 4, 1.5))) | poly(R(rrect(20, 35, 21, 4, 1.5)))
    posts = np.zeros(GX.shape, bool)
    glass = np.concatenate([bez((13, 7), (13, 16), (19, 18), (19, 20)), bez((19, 20), (19, 22), (13, 24), (13, 33)),
                            bez((27, 33), (27, 24), (21, 22), (21, 20)), bez((21, 20), (21, 18), (27, 16), (27, 7))])
    G = line(R(closed(glass)), 2.4)
    sand = poly(R(np.concatenate([[(14.5, 31.5)], bez((16, 27), (20, 25), (24, 27)), [(25.5, 31.5)]]))) | poly(R([(16, 10), (24, 10), (20, 15)]))
    sand |= line(R([(20, 18), (20, 26)]), 1.0)
    st = streak((6, 39), (0, 26), (4, 12), 2.8) | streak((35, 1), (40, 14), (36, 28), 2.8)
    img = paint(img, down(st), CREAM, 0.75)
    img = paint(img, down(bars | G | sand | posts), CREAM)
    return img

def d_heavy_draw():         # Bow Adept: bow damage x1.5 -> heavy bow drawn to full, arrow nocked, with a power streak (dark teal)
    img = clean_bg(src('IconSkill_SID_血の騒ぎ'), CREAM, 'vert', thr=70, grow=3)
    R = lambda p: rot((np.asarray(p, float) - 20) * 1.08 + 20, 20, 20, -45)
    limb = R(bez((4, 26), (8, 4), (32, 4), (36, 26)))
    B = tline(limb[:20], 2.4, 5.4) | tline(limb[19:], 5.4, 2.4)
    grip = line(R([(20, 5.5), (20, 8.5)]), 6.5)
    S = line(R([(4, 26), (20, 35), (36, 26)]), 1.4)
    A = line(R([(20, 37), (20, 4)]), 2.8) | poly(R([(15.5, 8), (20, -0.5), (24.5, 8)]))
    A |= poly(R([(20, 31), (16, 34.5), (16, 39), (20, 35.5)])) | poly(R([(20, 31), (24, 34.5), (24, 39), (20, 35.5)]))
    cuts = line(R([(20, 6), (20, 8)]), 0.0)
    st = streak(tuple(R([(26, 34)])[0]), tuple(R([(26, 22)])[0]), tuple(R([(25, 9)])[0]), 2.2)
    img = paint(img, down(st), CREAM, 0.6)
    img = paint(img, down(B | grip | S | A), CREAM)
    img = paint(img, down(line(limb[3:17], 0.9) | line(limb[23:37], 0.9)), (60, 80, 80), 0.6)
    return img

def d_supply_line():        # Valkyrium: magic uses x2, heals -> a chalice overflowing with light (teal rays)
    img = clean_bg(src('IconSkill_Black^q'), CREAM, 'radial', thr=70, grow=3)
    bowl = poly(np.concatenate([[(6.5, 9)], bez((6.5, 9), (7, 22), (13, 25), (20, 25)), bez((20, 25), (27, 25), (33, 22), (33.5, 9))]))
    stem = poly([(18.3, 24), (21.7, 24), (21.2, 33), (18.8, 33)]) | ellipse(20, 28.5, 3.6, 2.0)
    base = poly(np.concatenate([[(11, 38.5)], bez((11, 38.5), (13, 34), (17, 33), (20, 33)), bez((20, 33), (23, 33), (27, 34), (29, 38.5))]))
    mouth = ellipse(20, 9, 13.2, 2.6)
    band = line(bez((8, 15), (20, 18.5), (32, 15)), 1.2) | line(bez((9.5, 19.5), (20, 22.5), (30.5, 19.5)), 1.0)
    spill = drop(6, 15.5, 1.6) | drop(34, 19, 1.4)
    light = poly([(14, 8), (26, 8), (32, -2), (8, -2)])
    sp = star4(20, 3.5, 5, 0.2) | star4(35, 30, 3.2, 0.25) | star4(5, 28, 3.0, 0.25)
    img = paint(img, down(light), CREAM, 0.35)
    C = (bowl | stem | base) & ~band
    img = paint(img, down(C | spill | sp), CREAM)
    img = paint(img, down(mouth), (95, 135, 125)); img = paint(img, down(ellipse(20, 9.8, 9, 1.2)), CREAM, 0.8)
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

def d_ember_mark():         # magic hit inflicts Def/Res Shift -> a flame with a branded rune cut into it, sparks rising
    # background and frame: vanilla IconSkill_SID_ぶっ壊し (crimson radial), picture cleaned out; the source texture
    # (OnMap_IconBadStatus_Invert) is a map status glyph with no background, owner: match the other icons' background.
    img = clean_bg(src('IconSkill_SID_ぶっ壊し'), CREAM, 'radial', thr=90, grow=3)
    fl = poly(np.concatenate([bez((20, 39), (8, 38), (6, 27), (12, 18)), bez((12, 18), (12.5, 23), (14.5, 24.5), (16, 22.5)),
                              bez((16, 22.5), (14, 15), (18, 8), (23, 2)), bez((23, 2), (23, 10), (34, 16), (32, 28)),
                              bez((32, 28), (31, 36), (26, 39), (20, 39))]))
    rune = line([(20.5, 20), (20.5, 35)], 2.0) | line([(20.5, 27), (15, 21.5)], 2.0) | line([(20.5, 27), (26, 21.5)], 2.0)
    sparks = star4(8, 9, 3.5, 0.25) | circle(31, 7, 1.3) | circle(35, 13, 1.0) | circle(6, 16, 1.0)
    img = paint(img, glow(down(fl), 1.8), (255, 170, 140), 0.5)
    img = paint(img, down((fl & ~rune) | sparks), CREAM)
    img = paint(img, down(rune & dil(fl, 0)), (150, 25, 60), 0.9)
    return img

def d_tyrants_command():    # Great Knight: Atk+3 attacking first, acts again after a kill -> a horned great helm (red rays)
    img = clean_bg(noplus(src('IconSkill_SID_攻撃陣形＋')), CREAM, 'radial', thr=70, grow=3)
    helm = poly(np.concatenate([[(10, 39)], [(9.5, 18)], bez((9.5, 18), (9.5, 7), (15, 5), (20, 5)), bez((20, 5), (25, 5), (30.5, 7), (30.5, 18)), [(30, 39)]]))
    horns = tline(bez((11, 14), (3, 14), (2, 8), (4, 1), n=20), 5.0, 1.2) | tline(bez((29, 14), (37, 14), (38, 8), (36, 1), n=20), 5.0, 1.2)
    slit = line([(11.5, 20), (28.5, 20)], 2.4) | line([(20, 20), (20, 31)], 1.4)
    holes = np.zeros(GX.shape, bool)
    for x in (14, 16.5, 23.5, 26):
        for y in (25, 28.5): holes |= circle(x, y, 0.8)
    ridge = line([(20, 6), (20, 17)], 1.0) | line([(10, 34), (30, 34)], 1.2)
    img = paint(img, down(over(helm, horns & ~helm, 0) & ~slit & ~holes & ~ridge | horns), CREAM)
    img = paint(img, down(line(bez((12, 17), (12, 9), (17, 7)), 1.2) & helm), (140, 60, 60), 0.6)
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

def d_flawless_plan():      # Hit+20, Crit+10 attacking first -> brass drafting dividers standing on a sealed parchment (blue rays)
    img = clean_bg(src('IconSkill_SID_臨戦態勢'), CREAM, 'radial', thr=70)
    sheet_ = poly(np.concatenate([[(3, 39)], bez((3, 27), (12, 24), (22, 27)), bez((22, 27), (30, 29.5), (37, 25)), [(37.5, 38.5)]]))
    curl = line(bez((3, 27.5), (12, 24.5), (22, 27.5)), 0.0)
    lines = line(bez((7, 32), (14, 30.5), (20, 32)), 1.1) | line(bez((7, 35.5), (14, 34), (20, 35.5)), 1.1)
    seal = circle(29.5, 33.5, 4.6)
    sealcut = ring(29.5, 33.5, 2.8, 0.9) | star4(29.5, 33.5, 2.2, 0.3)
    P = (sheet_ & ~lines & ~dil(seal, 1.1)) | (seal & ~sealcut)
    legs = tline([(20, 6), (9.5, 33)], 4.0, 1.4) | tline([(20, 6), (30.5, 33)], 4.0, 1.4)
    hinge = circle(20, 6.5, 4.2); knob = line([(20, 2), (20, -1)], 3.0)
    arc = line(bez((13.2, 22), (20, 25.5), (26.8, 22)), 1.6)
    D = legs | hinge | knob | arc
    img = paint(img, down(P & ~dil(D, 1.1)), CREAM)
    img = paint(img, down((D & ~circle(20, 6.5, 1.4)) | star4(33, 9, 5, 0.18)), CREAM)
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
