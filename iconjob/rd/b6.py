"""Batch b6 of the borrowed-icon redesign (style of the approved pilot, redesign.py): 26 designs, each on its source's
background with the old picture removed, new symbol in the source's own cream."""
import sys, json; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *
INV = {f['key']: f for f in json.load(open('/home/claude/iconjob/rd/inventory.json'))}
def clean(a, sym, key, thr=60, grow=2, extra=None):
    """clean_bg plus a horizontal-stripe key ('horiz') and an extra forced-refill mask (old '+' badge with its outline)."""
    rgb = a[..., :3]; m = np.sqrt(((rgb - sym) ** 2).sum(-1)) < thr
    lum = rgb.mean(-1); m |= lum > np.percentile(lum[a[..., 3] > 200], 97) - 5
    for _ in range(grow):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    if extra is not None: m |= extra
    yy, xx = np.mgrid[0:N, 0:N] + 0.5; cx = cy = N / 2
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
BADGE = np.zeros((N, N), bool); BADGE[22:, 23:] = True   # bottom-right '+' badge of the "+" source icons
CL = {
    '狩猟の歌': ('radial', dict(thr=70)),
    'cls_ホーリーランサー': ('radial', dict(thr=70)),
    'cls_踊り子': ('diag', dict(thr=130, grow=3)),
    'cls_ジ・アプサラス': ('diag', dict(thr=130, grow=3)),
    'cls_セーレ': ('ring', dict(thr=120)),
    'cls_ザ・ブレイド': ('adiag', dict(thr=130, grow=3)),
    'ucls_ベルトラン': ('diag', dict(thr=130, grow=3)),
    'ucls_ハルヴィン': ('radial', dict(thr=170, grow=3)),
    'ucls_ダイトウ': ('radial', dict(thr=180, grow=3, extra=BADGE)),
    'ucls_コウカ': ('radial', dict(thr=160, grow=3)),
    'ucls_リリアン': ('radial', dict(thr=100, grow=3)),
    'ucls_ペペ': ('radial', dict(thr=120, grow=3)),
    'ucls_ライサンダー': ('horiz', dict(thr=100, grow=3)),
    'ucls_キリーク': ('radial', dict(thr=120, grow=3)),
    'ucls_アンナ': ('horiz', dict(thr=100, grow=3)),
    'ucls_ヨーカイ': ('radial', dict(thr=100, grow=3)),
    'ucls_クレール': ('adiag', dict(thr=130, grow=3)),
    'ucls_セテス': ('ring', dict(thr=70, grow=3)),
    'ucls_ベンディッツ': ('ring', dict(thr=70, grow=3)),
    'ucls_イシエト': ('ring', dict(thr=120)),
    '王命': ('ring', dict(thr=130, grow=2)),
    '鉄経': ('horiz', dict(thr=200, grow=3, extra=BADGE)),
    'ucls_チェイエン': ('radial', dict(thr=70, grow=3)),
    '奇手': ('diag', dict(thr=130, grow=3)),
    '王鍵': ('ring', dict(thr=180, grow=3)),
    '神力の覚醒_習得': ('radial', dict(thr=70)),
}
def base(key): k, kw = CL[key]; return clean(src(INV[key]['src']), CREAM, k, **kw)
def dark(img, f=0.75):   # detail colour: the cleaned background's own median, darkened
    return tuple(np.median(img[img[..., 3] > 200][:, :3], 0) * f)
def rect(x0, y0, x1, y1): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def ellipse(cx, cy, rx, ry, deg=0, n=80):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return poly(rot(np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1), cx, cy, deg))
def dil(m, px):
    for _ in range(int(px * SS)):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m

def d_hunting_chant():     # Atk to all allies (song) -> hunting horn with a music note (red burst, generic Enemy icon)
    img = base('狩猟の歌')
    c = bez((5, 15), (9, 36), (26, 36), (33, 20), n=60)
    H = tline(c, 2.6, 11.0) | circle(5, 14.5, 2.3)
    bands = line([(13.5, 27.5), (11, 31.5)], 1.0) | line([(22, 28), (22.5, 34)], 1.0)
    bell = ellipse(33.2, 20.5, 1.8, 5.2, 22)
    note = ellipse(19, 13, 3.2, 2.4, -20) | line([(21.8, 12.5), (21.8, 3)], 2.0) | tline(bez((21.8, 3), (26.5, 4.5), (28, 9.5)), 2.8, 1.4)
    img = paint(img, down(H | note), CREAM)
    img = paint(img, down((bands | bell) & H), dark(img, 0.6), 0.9)
    return img
def d_sacred_vigil():      # Sentinel: Def+2, Res+3 -> holy lance with a halo (purple)
    img = base('cls_ホーリーランサー')
    sp = poly([(20, 2.5), (24, 9), (22.4, 14), (17.6, 14), (16, 9)]) | line([(20, 14), (20, 37.5)], 2.8)
    sp |= line([(13.5, 13), (15.5, 15.5), (24.5, 15.5), (26.5, 13)], 2.4)
    halo = ring(20, 10.5, 9.5, 2.2) & ~dil(sp, 1.2)
    st = star4(8, 28, 4.5, 0.22) | star4(32, 29, 4.5, 0.22)
    img = paint(img, down(sp | halo | st), CREAM)
    return img
def d_encore_step():       # Dancer: Cha+3, Avo+15 -> open folding fan with a sparkle (red dance)
    img = base('cls_踊り子')
    px, py = 19, 33
    t = np.radians(np.linspace(-160, -20, 15)); outer = []
    for i, a in enumerate(t): r = 25 if i % 2 == 0 else 23.6; outer.append((px + r * np.cos(a), py + r * np.sin(a)))
    F = poly([(px, py)] + outer) & ~circle(px, py, 6) | circle(px, py, 2.8)
    F &= ~circle(px, py, 6) | circle(px, py, 2.8)
    pleats = np.zeros(GX.shape, bool)
    for a in t[1:-1]: pleats |= line([(px + 7 * np.cos(a), py + 7 * np.sin(a)), (px + 24 * np.cos(a), py + 24 * np.sin(a))], 0.9)
    F |= line([(px, py), (px + 6 * np.cos(t[0]), py + 6 * np.sin(t[0]))], 2.0) | line([(px, py), (px + 6 * np.cos(t[-1]), py + 6 * np.sin(t[-1]))], 2.0)
    img = paint(img, down(F), CREAM); img = paint(img, down(pleats & F), dark(img, 0.9), 0.85)
    img = paint(img, down(star4(34, 8, 5, 0.2)), CREAM)
    return img
def d_celestial_rhythm():  # The Apsara: Spd+2, Cha+3, Avo+15 -> crescent moon, stars and a flowing ribbon (blue-grey)
    img = base('cls_ジ・アプサラス')
    moon = circle(16, 17, 11) & ~circle(21.5, 13, 9.5)
    rib = tline(bez((3, 33), (14, 22), (24, 40), (37, 26)), 3.4, 1.6)
    st = star4(29, 9, 5.5, 0.2) | star4(33, 19, 3.2, 0.25)
    img = paint(img, down(moon | rib | st), CREAM)
    return img
def d_blessed_flight():    # Seere: Res+3, Avo+10 -> a single feather with a sparkle (dark teal ring)
    img = base('cls_セーレ')
    vane = np.concatenate([bez((20, 2.5), (29, 10), (28, 23), (21, 30)), bez((21, 30), (12, 24), (11, 11), (20, 2.5))])
    R = lambda p: rot(p, 20, 20, -35)
    V = poly(R(vane)) & ~poly(R([(28.5, 15), (24, 18), (29, 17)])) & ~poly(R([(11, 19), (16, 22.5), (11, 21.5)]))
    Q = line(R([(20.5, 27), (20.5, 37)]), 2.2); shaft = line(R([(20.2, 6), (20.6, 28)]), 1.0)
    img = paint(img, down(V | Q), CREAM); img = paint(img, down(shaft & V), dark(img, 0.8), 0.9)
    img = paint(img, down(star4(9, 9, 5.5, 0.2) | star4(31, 32, 3.5, 0.25)), CREAM)
    return img
def d_blade_gods_edge():   # The Blade: Str+3, Crit+15 -> curved katana with a crit flash at its tip (olive)
    img = base('cls_ザ・ブレイド')
    B = tline(bez((13, 28), (18, 17), (25, 10), (34, 5), n=60), 7.0, 2.0)
    B |= ellipse(12.5, 28.5, 4.4, 1.6, -45) | line([(11.5, 29.5), (5, 36)], 3.4)
    edge = line(bez((14.5, 26), (19.5, 17.5), (25.5, 11.5), (32, 6.5)), 0.9)
    img = paint(img, glow(down(B), 1.3) * 1.3, dark(img, 0.55), 0.55)
    img = paint(img, down(B), CREAM); img = paint(img, down(edge & B), dark(img, 0.85), 0.35)
    st = down(star4(31, 9, 7.5, 0.16) | star4(31, 30, 4, 0.22))
    img = paint(img, glow(st, 1.2) * 1.3, dark(img, 0.55), 0.5); img = paint(img, st, CREAM)
    img = paint(img, down(line([(22, 33), (30, 37)], 1.6) | line([(34, 22), (37.5, 30)], 1.6)), CREAM, 0.7)
    return img
def d_headsmans_finish():  # Battlemaster: crit +15 damage, effective vs armored -> executioner's axe with a crit spark (crimson)
    img = base('ucls_ベルトラン')
    R = lambda p: rot(p, 20, 20, -18) + (1.5, 4)
    hf = line(R([(24, 2), (24, 30)]), 3.2) | circle(*R([(24, 30.5)])[0], 2.2) | circle(*R([(24, 2)])[0], 2.2)
    hd = poly(R(np.concatenate([bez((24, 7), (16, 8.5), (9, 2)), bez((9, 2), (4, 10), (4, 18), (9, 27)), bez((9, 27), (16, 18.5), (24, 18))])))
    img = paint(img, down(hf | hd), CREAM)
    img = paint(img, down(line(R(bez((10, 5.5), (7, 12), (7, 16.5), (10, 23.5))), 0.9)), dark(img, 0.75), 0.75)
    img = paint(img, down(star4(32, 8, 5.5, 0.18)), CREAM)
    return img
def d_tumblers_exit():     # Battlemaster/Infantry: move 3 after combat -> leaping arc arrow over three steps (olive)
    img = base('ucls_ハルヴィン')
    arc = bez((7, 30), (9, 6), (29, 4), (31, 23))
    A = line(arc, 3.2) | poly([(25.5, 21), (36.5, 21), (31, 29.5)])
    steps = ellipse(7, 35, 3.2, 1.8) | ellipse(19, 35, 3.2, 1.8) | ellipse(31, 35, 3.2, 1.8)
    img = paint(img, down(A | steps), CREAM)
    return img
def d_immovable_blade():   # Castle Knight: Shld+3 to allies, sure hit -> sword driven into a castle stone block (dark red)
    img = base('ucls_ダイトウ')
    S = circle(20, 3, 2.6) | line([(20, 4), (20, 9)], 3.2) | rect(11.5, 8.6, 28.5, 11.2) | poly([(16.3, 11.2), (23.7, 11.2), (23.2, 30), (16.8, 30)])
    blk = rect(8, 29.5, 32, 37.5)
    dk = dark(img, 0.6)
    mort = line([(8, 33.5), (32, 33.5)], 1.1) | line([(13, 29.5), (13, 33.5)], 1.1) | line([(27, 29.5), (27, 33.5)], 1.1) | line([(20, 33.5), (20, 37.5)], 1.1)
    img = paint(img, down(S | blk), CREAM)
    img = paint(img, down(mort | rect(15, 29.2, 25, 30.4)), dk, 0.95)
    img = paint(img, down(poly([(16.3, 11.2), (23.7, 11.2), (23.2, 29.2), (16.8, 29.2)])), CREAM)
    img = paint(img, down(line([(20, 12.5), (20, 27.5)], 1.0)), dk, 0.8)
    return img
def d_crimson_requiem():   # Druid: hits inflict Slow; survive at 1 HP -> rose with two petals falling (dark teal swirl)
    img = base('ucls_コウカ')
    head = poly(np.concatenate([bez((9, 9), (8, 20), (13, 23), (17, 23.5)), bez((17, 23.5), (22, 23), (26, 20), (25, 9)),
                                bez((25, 9), (22, 11), (21, 5), (17, 4)), bez((17, 4), (13, 5), (12, 11), (9, 9))]))
    stem = line(bez((17, 23), (18, 30), (15, 38)), 2.4)
    leaf = poly(np.concatenate([bez((17.5, 30), (21, 25), (27, 27)), bez((27, 27), (23, 32), (17.5, 30))]))
    sep = poly([(13, 22), (17, 26), (21, 22)])
    pet = ellipse(31, 23, 3.0, 1.8, 35) | ellipse(33, 32.5, 2.6, 1.6, -25)
    det = line(bez((11, 13), (17, 20), (23, 13)), 1.0) | line(bez((13.5, 9.5), (17, 14), (20.5, 9.5)), 1.0) | line(bez((15, 7), (17, 9), (19, 7)), 1.0)
    img = paint(img, down(head | stem | leaf | sep | pet), CREAM)
    img = paint(img, down(det & head), dark(img, 0.7), 0.9)
    return img
def d_unseen_arrow():      # Bow Knight: cannot be countered, Slow -> arrow fading to nothing behind (blue)
    img = base('ucls_リリアン')
    R = lambda p: rot(p, 20, 20, 40)
    head = poly(R([(36, 20), (27, 14.5), (29, 20), (27, 25.5)]))
    sh = line(R([(15, 20), (29, 20)]), 2.6)
    img = paint(img, down(head | sh), CREAM)
    for i, (x0, x1, al) in enumerate(((10, 13.5, 0.75), (5.5, 8.5, 0.5), (1.5, 4, 0.28))):
        img = paint(img, down(line(R([(x0, 20), (x1, 20)]), 2.6)), CREAM, al)
    for i, (x, al) in enumerate(((9, 0.45),)):
        fl = poly(R([(x, 20), (x - 4, 14.5), (x + 1, 14.5), (x + 5, 20), (x + 1, 25.5), (x - 4, 25.5)]))
        img = paint(img, down(fl), CREAM, al)
    for (a, b) in (((22, 10), (30, 10)), ((20, 30), (27, 30))):
        img = paint(img, down(line(R([a, b]), 1.4)), CREAM, 0.55)
    return img
def d_kings_road():        # Shadow Seeker: -2 terrain cost, avoid -> winding road to a bright horizon (olive)
    img = base('ucls_ペペ')
    c = bez((20, 40), (34, 28), (6, 21), (21, 10), n=60)
    road = tline(c, 17, 3.0)
    dash = np.zeros(GX.shape, bool)
    for i in range(0, 52, 8): dash |= tline(c[i:i + 5], 1.8, 1.0)
    img = paint(img, down(road), CREAM); img = paint(img, down(dash & road), dark(img, 0.75), 0.95)
    img = paint(img, down(star4(21, 6, 5.5, 0.2) | star4(33, 11, 3, 0.25)), CREAM)
    return img
def d_unstoppable():       # Great Knight: sure hit, no crits taken -> charging ram's head with curled horns (red, horizontal)
    img = base('ucls_ライサンダー')
    R = lambda p: rot(p, 20, 20, -15)
    head = poly(R(np.concatenate([[(12, 11)], bez((12, 11), (22, 8), (30, 12), (37, 19)), bez((37, 19), (38.5, 22), (37, 25), (33, 25)),
                                  bez((33, 25), (28, 25), (25, 28), (21, 33)), bez((21, 33), (17, 34), (13, 30), (11, 24))])))
    th = np.radians(np.linspace(-100, -100 - 330, 80)); r = np.linspace(8.5, 3.2, 80)
    horn = tline(R(np.stack([15 + r * np.cos(th), 18 + r * np.sin(th)], 1)), 5.2, 2.6)
    sp = line([(1.5, 9), (8, 9)], 2.0) | line([(1.5, 33), (8, 33)], 2.0) | line([(1.5, 21), (5, 21)], 1.6)
    dk = dark(img, 0.6)
    img = paint(img, down(head | sp), CREAM)
    img = paint(img, down(dil(horn, 0.9) & head), dk, 0.9)
    img = paint(img, down(horn), CREAM)
    img = paint(img, down(circle(*R([(27, 15.5)])[0], 1.5) | line(R([(35.5, 20.5), (37, 21.5)]), 1.0) | line(R([(30, 25.5), (33.5, 25.2)]), 0.9)), dk, 1.0)
    return img
def d_sure_footed_steed(): # Orichaldia: -2 terrain cost, no crits taken -> horseshoe with sparkles (olive)
    img = base('ucls_キリーク')
    ang = np.degrees(np.arctan2(GY - 19, GX - 20))
    U = ring(20, 19, 10.5, 6.5) & ~((ang < -55) & (ang > -125))
    U |= rect(8.6, 9, 14.5, 12.5) & ring(20, 19, 10.5, 9) | rect(25.5, 9, 31.4, 12.5) & ring(20, 19, 10.5, 9)
    holes = np.zeros(GX.shape, bool)
    for a in (-20, 20, 60, 120, 160, 200):
        r = np.radians(a); holes |= ellipse(20 + 10.5 * np.cos(r), 19 + 10.5 * np.sin(r), 1.1, 1.1)
    img = paint(img, down(U), CREAM); img = paint(img, down(holes), dark(img, 0.7), 0.95)
    img = paint(img, down(star4(20, 7, 5, 0.2) | star4(33, 33, 3.5, 0.25) | star4(7, 33, 3.5, 0.25)), CREAM)
    return img
def d_profit_margin():     # Trickster: Lck+2 per kill -> coin stack with a rising arrow (dark teal, horizontal)
    img = base('ucls_アンナ')
    dk = dark(img, 0.8); C = np.zeros(GX.shape, bool); sep = np.zeros(GX.shape, bool)
    for i in range(4):
        y = 33 - 5 * i; C |= ellipse(13, y, 9, 3.2) | rect(4, y - 5, 22, y); 
        if i: sep |= line(bez((4, y), (13, y + 4.4), (22, y)), 0.9)
    top = ellipse(13, 13, 9, 3.2); C |= top
    face = (ellipse(13, 13, 6.6, 2.0) & ~ellipse(13, 13, 5.2, 1.2))
    arw = line([(24, 30), (28, 22), (31, 25), (34.5, 13)], 2.6) | poly([(30.5, 13.5), (37.5, 8), (37.5, 16.5)])
    img = paint(img, down(C | arw), CREAM); img = paint(img, down((sep | face) & C), dk, 0.95)
    return img
def d_drunken_fist():      # War Monk: free healing, avoid -> tilted sake gourd with a cord (teal burst)
    img = base('ucls_ヨーカイ')
    R = lambda p: rot(p, 20, 21, -20)
    def C(x, y, r): return circle(*R([(x, y)])[0], r)
    G = C(20, 13, 6) | C(20, 27, 9.5) | poly(R([(16.5, 15), (23.5, 15), (24.5, 21), (15.5, 21)])) | poly(R([(18.5, 3), (21.5, 3), (21.5, 8), (18.5, 8)]))
    cord = line(R([(14.5, 19.2), (25.5, 19.2)]), 1.4)
    tas = line(R([(25, 19.5), (30, 23), (29, 28)]), 1.6)
    bub = circle(7, 10, 1.8) | circle(10.5, 5, 1.3) | circle(33, 31, 1.5)
    img = paint(img, down(G | tas | bub), CREAM); img = paint(img, down(cord & G), dark(img, 0.7), 0.95)
    return img
def d_forge_hammer():      # The Eternal: effective vs armored, Wt 50% -> blacksmith tongs gripping a glowing ingot (olive)
    img = base('ucls_クレール')
    P = (13, 26)
    A = line([(3, 34), P, (18, 8), (25, 8)], 3.0)
    B = line([(8.5, 38), P, (19, 18.5), (25, 18.5)], 3.0)
    ing = rect(21, 9.8, 37, 16.7)
    dk = dark(img, 0.5)
    G = down(ing)
    img = paint(img, glow(G, 2.0) * 1.6, (255, 200, 110), 0.9)
    img = paint(img, down(dil(A | B, 0.9)), dk, 0.6)
    img = paint(img, down(A), CREAM)
    img = paint(img, down(dil(B, 0.8) & A), dk, 0.9); img = paint(img, down(B), CREAM)
    img = paint(img, down(circle(*P, 2.6)), CREAM); img = paint(img, down(circle(*P, 1.0)), dk, 1.0)
    img = paint(img, G, CREAM)
    img = paint(img, down(rect(26, 11.6, 35, 14.9)), (255, 170, 90), 0.75)
    sp = star4(33, 4.5, 3.8, 0.25) | star4(35, 23, 3.2, 0.25) | circle(29, 27, 1.0) | circle(9, 9, 1.0) | star4(26, 30, 2.6, 0.3)
    img = paint(img, down(sp), CREAM)
    return img
def d_bishops_blessing():  # Seere: heal +12 HP, healing Rng+1 -> bishop's mitre with a cross, sparkles (teal ring)
    img = base('ucls_セテス')
    M = poly(np.concatenate([bez((11, 31), (9, 18), (13, 10), (20, 3)), bez((20, 3), (27, 10), (31, 18), (29, 31))]))
    lap = rect(13, 31, 16.5, 38) | rect(23.5, 31, 27, 38)
    dk = dark(img, 0.65)
    cross = line([(20, 11), (20, 25)], 2.4) | line([(15.5, 16), (24.5, 16)], 2.4)
    band = line([(10.5, 27.5), (29.5, 27.5)], 1.1)
    img = paint(img, down(M | lap), CREAM)
    img = paint(img, down((cross | band) & M), dk, 0.95)
    img = paint(img, down(line([(10.5, 31.5), (29.5, 31.5)], 1.0) & lap), dk, 0.7)
    img = paint(img, down(star4(33, 9, 5.5, 0.2) | star4(6.5, 13, 4, 0.25) | star4(34, 30, 3.2, 0.25)), CREAM)
    return img
def d_rolling_fortress():  # Charioteer: no crits taken, counter at any range -> siege tower with battlements on two wheels (purple)
    img = base('ucls_ベンディッツ')
    T = rect(11, 10, 29, 30) | rect(9, 8, 31, 11.5)
    for x0 in (9, 16.5, 24): T |= rect(x0, 3.5, x0 + 7, 8.5)
    dk = dark(img, 0.6)
    det = rect(18, 21, 22, 30) | circle(20, 21, 2) | rect(14, 13.5, 16, 18) | rect(24, 13.5, 26, 18)
    wh = circle(14, 32.5, 5) | circle(26, 32.5, 5)
    img = paint(img, down(T), CREAM); img = paint(img, down(det), dk, 0.95)
    img = paint(img, down(dil(wh, 1.0)), dk, 0.9); img = paint(img, down(wh), CREAM)
    img = paint(img, down(circle(14, 32.5, 1.6) | circle(26, 32.5, 1.6)), dk, 0.95)
    img = paint(img, down(line([(1.5, 18), (6.5, 18)], 1.8) | line([(1.5, 25), (6, 25)], 1.8)), CREAM)
    return img
def d_unending_vigil():    # The Eternal: heal after combat, no follow-up taken -> lit candle on a dish (dark teal ring)
    img = base('ucls_イシエト')
    fl = poly(np.concatenate([bez((20, 3), (25.5, 9), (24.5, 14.5), (20, 15.5)), bez((20, 15.5), (15.5, 14.5), (14.5, 9), (20, 3))]))
    body = rect(14.5, 18, 25.5, 33) | ellipse(20, 18, 5.5, 1.6) | ellipse(15.5, 22, 1.5, 3)
    dish = ellipse(20, 34.5, 13, 2.6)
    G = down(fl)
    img = paint(img, glow(G, 2.0) * 1.0, CREAM, 0.5)
    img = paint(img, down(fl | body | dish), CREAM)
    img = paint(img, down(poly(np.concatenate([bez((20, 9), (22.5, 12), (21.5, 14), (20, 14.3)), bez((20, 14.3), (18.5, 14), (17.5, 12), (20, 9))]))), dark(img, 0.8), 0.7)
    img = paint(img, down(line([(14.5, 33), (25.5, 33)], 0.9)), dark(img, 0.8), 0.8)
    return img
def d_kings_order():       # King's Order: allies within 2 spaces act again -> radiant crown (red round combat art)
    img = base('王命')
    cr = poly([(9, 30), (8, 15), (14, 21), (20, 11.5), (26, 21), (32, 15), (31, 30)]) | rect(9, 30.5, 31, 33.5)
    cr |= circle(8, 14, 2.2) | circle(20, 10.5, 2.4) | circle(32, 14, 2.2)
    rays = line([(20, 3), (20, 5.5)], 1.8) | line([(11, 6), (12.5, 8)], 1.6) | line([(29, 6), (27.5, 8)], 1.6)
    G = down(cr | rays)
    img = paint(img, glow(G, 1.6) * 1.2, (255, 150, 120), 0.8); img = paint(img, G, CREAM)
    img = paint(img, down(circle(20, 25.5, 2.2) | line([(9, 30.2), (31, 30.2)], 0.9)), (170, 40, 40), 0.95)
    return img
def d_iron_litany():       # Iron Litany: Str+2, Mag+2 per kill -> loop of prayer beads with a tassel (dark teal)
    img = base('鉄経')
    B = np.zeros(GX.shape, bool)
    for i in range(14):
        a = np.radians(90 + i * 360 / 14 + 360 / 28)
        B |= circle(20 + 11 * np.cos(a), 16.5 + 11 * np.sin(a), 2.35)
    B |= circle(20, 28.5, 2.9)
    tas = poly([(20, 30), (24, 38), (16, 38)])
    img = paint(img, down(B | tas), CREAM)
    img = paint(img, down(line([(20, 33), (20, 37.5)], 0.8)), dark(img, 0.7), 0.8)
    return img
def d_huntress_tally():    # Bow Adept: strikes first, Dex+2 per kill -> tally marks under an arrow (blue)
    img = base('ucls_チェイエン')
    T = np.zeros(GX.shape, bool)
    for x in (11, 17, 23, 29): T |= line([(x, 18), (x, 35)], 2.8)
    sl = line([(6, 32), (34, 21)], 2.8)
    ar = line([(6, 9), (29, 9)], 2.6) | poly([(36, 9), (28, 4.5), (28, 13.5)]) | poly([(4, 4.5), (9, 4.5), (12, 9), (9, 13.5), (4, 13.5), (7, 9)])
    dk = dark(img, 0.6)
    img = paint(img, down(T), CREAM); img = paint(img, down(dil(sl, 1.0) & T), dk, 0.95); img = paint(img, down(sl | ar), CREAM)
    return img
def d_cheap_shot():        # Cheap Shot: halves foe's Def -> shield broken in two halves (crimson)
    img = base('奇手')
    sh = poly(np.concatenate([[(8, 7)], bez((8, 7), (14, 9), (20, 5.5)), bez((20, 5.5), (26, 9), (32, 7)), bez((32, 7), (33, 24), (20, 36)), bez((20, 36), (7, 24), (8, 7))]))
    crack = [(19, 0), (22, 10), (17.5, 17), (22.5, 24), (19, 40)]
    lft = poly([(0, 0)] + crack + [(0, 40)]); L = sh & lft; Rr = sh & ~lft
    sx = lambda m, dx, dy: np.roll(np.roll(m, int(dy * SS), 0), int(dx * SS), 1)
    S = sx(L & ~dil(Rr, 0.6), -2.2, 1.2) | sx(Rr & ~dil(L, 0.6), 2.2, -1.0)
    img = paint(img, down(S), CREAM)
    img = paint(img, down(star4(20, 3.5, 4, 0.25)), CREAM)
    return img
def d_solomons_key():      # Solomon's Key: act again after healing -> ornate key with a sparkle (green)
    img = base('王鍵')
    bow = ring(12.5, 12.5, 6.4, 3.4)
    for a in (45 + 180, 45 + 90, 45 - 90): r = np.radians(a); bow |= circle(12.5 + 7.6 * np.cos(r), 12.5 + 7.6 * np.sin(r), 2.4)
    sh = line([(17, 17), (33, 33)], 3.4)
    teeth = line([(30.5, 30.5), (35, 26)], 3.2) | line([(26, 26), (29.5, 22.5)], 3.0)
    img = paint(img, down(bow | sh | teeth), CREAM)
    img = paint(img, down(star4(31, 9, 5.5, 0.2) | star4(8, 31, 3.5, 0.25)), CREAM)
    return img
def d_divine_awakening():  # Divine Awakening: all stats up -> halo ring with two small wings and rays (red burst, generic Enemy icon)
    img = base('神力の覚醒_習得')
    halo = ellipse(20, 24, 9.5, 4.4) & ~ellipse(20, 24, 6.8, 2.3)
    W = np.zeros(GX.shape, bool); notch = np.zeros(GX.shape, bool)
    for sg in (-1, 1):
        X = lambda x: 20 + sg * x
        W |= poly(np.concatenate([bez((X(9.5), 21), (X(12), 13), (X(16), 11), (X(19.5), 10)),
                                  bez((X(19.5), 10), (X(19), 15), (X(17.5), 17), (X(16.5), 17.5)),
                                  bez((X(16.5), 17.5), (X(16.5), 20), (X(15), 21.5), (X(13.5), 22)),
                                  bez((X(13.5), 22), (X(13), 24.5), (X(11.5), 26), (X(9.5), 25))]))
        notch |= line(bez((X(16.5), 17.5), (X(14), 17), (X(12.5), 18)), 0.9) | line(bez((X(13.5), 22), (X(12), 21.5), (X(11), 22)), 0.9)
    W &= ~dil(halo, 0.9) | halo
    rays = np.zeros(GX.shape, bool)
    for a in (-90, -118, -62):
        r = np.radians(a); rays |= tline([(20 + 7 * np.cos(r), 18 + 7 * np.sin(r)), (20 + 14 * np.cos(r), 18 + 14 * np.sin(r))], 2.6, 1.4)
    img = paint(img, down(W & ~dil(halo, 0.9)), CREAM); img = paint(img, down(notch & W), dark(img, 0.6), 0.85)
    img = paint(img, down(halo | rays), CREAM)
    img = paint(img, down(star4(20, 34, 4.5, 0.22)), CREAM)
    return img
DESIGNS = [('狩猟の歌', d_hunting_chant), ('cls_ホーリーランサー', d_sacred_vigil), ('cls_踊り子', d_encore_step),
           ('cls_ジ・アプサラス', d_celestial_rhythm), ('cls_セーレ', d_blessed_flight), ('cls_ザ・ブレイド', d_blade_gods_edge),
           ('ucls_ベルトラン', d_headsmans_finish), ('ucls_ハルヴィン', d_tumblers_exit), ('ucls_ダイトウ', d_immovable_blade),
           ('ucls_コウカ', d_crimson_requiem), ('ucls_リリアン', d_unseen_arrow), ('ucls_ペペ', d_kings_road),
           ('ucls_ライサンダー', d_unstoppable), ('ucls_キリーク', d_sure_footed_steed), ('ucls_アンナ', d_profit_margin),
           ('ucls_ヨーカイ', d_drunken_fist), ('ucls_クレール', d_forge_hammer), ('ucls_セテス', d_bishops_blessing),
           ('ucls_ベンディッツ', d_rolling_fortress), ('ucls_イシエト', d_unending_vigil), ('王命', d_kings_order),
           ('鉄経', d_iron_litany), ('ucls_チェイエン', d_huntress_tally), ('奇手', d_cheap_shot), ('王鍵', d_solomons_key),
           ('神力の覚醒_習得', d_divine_awakening)]
