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
import redesign as RD
_G0 = (RD.GX.copy(), RD.GY.copy())
def zoom(fn, s, cx=20, cy=20):
    """Style pass: draw a design's symbol s times larger about (cx, cy) (every shape primitive reads the global grid)."""
    def f():
        gx, gy = cx + (_G0[0] - cx) / s, cy + (_G0[1] - cy) / s
        RD.GX, RD.GY = gx, gy; g = globals(); g['GX'], g['GY'] = gx, gy
        try: return fn()
        finally: RD.GX, RD.GY = _G0; g['GX'], g['GY'] = _G0
    return f
def streak(p0, p1, w=2.4):   # long tapered motion streak, thin at p0
    return tline(np.linspace(p0, p1, 12), 0.4, w)
def rays(img, cx, cy, n=12, alpha=0.18, r0=4, r1=30, w=3.0, off=0):   # soft light rays behind a figure
    m = np.zeros(GX.shape, bool)
    for i in range(n):
        a = np.radians(off + i * 360 / n); m |= tline([(cx + r0 * np.cos(a), cy + r0 * np.sin(a)), (cx + r1 * np.cos(a), cy + r1 * np.sin(a))], w, 0.6)
    return paint(img, down(m), CREAM, alpha)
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
def d_tumblers_exit():     # Battlemaster/Infantry: moves again after combat, crit after a kill -> acrobat in a leap with a somersault streak (olive)
    img = base('ucls_ハルヴィン')
    img = paint(img, down(tline(bez((34, 39), (5, 41), (2, 15), n=40), 4.5, 0.6)), CREAM, 0.5)
    head = circle(30.5, 7.5, 4.4)
    torso = poly(np.concatenate([bez((25, 10.5), (29, 11), (33, 14), (32, 16)), [(24.5, 26)], bez((24.5, 26), (19, 26), (16, 24), (16.5, 21))]))
    arms = tline([(30, 13.5), (36, 18), (39.5, 14)], 4.4, 3.2) | tline([(26.5, 12), (19, 9), (14, 2.5)], 4.4, 3.2)
    legs = tline([(19, 23.5), (10, 22), (3, 26.5)], 5.6, 3.6) | tline([(21.5, 24.5), (16.5, 32), (9, 36.5)], 5.6, 3.6)
    F = head | torso | arms | legs
    img = paint(img, down(F), CREAM)
    dk = dark(img, 0.65)
    img = paint(img, down(line([(27, 14), (21.5, 22.5)], 0.9) | line([(17, 22), (23.5, 24.8)], 0.9) | line([(29.5, 12.5), (32.5, 14.5)], 0.8)), dk, 0.75)
    img = paint(img, down(streak((1, 8), (12, 12), 2.4) | streak((23, 39), (33, 33), 2.2)), CREAM, 0.8)
    img = paint(img, down(star4(35, 30, 4.5, 0.2)), CREAM)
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
def d_unseen_arrow():      # Bow Knight: cannot be countered, Slow -> arrow whose tail fades into long streaks (blue)
    img = base('ucls_リリアン')
    R = lambda p: rot(p, 20, 20, 40)
    head = poly(R([(39, 20), (28, 13), (30.5, 20), (28, 27)]))
    sh = line(R([(12, 20), (31, 20)]), 3.2)
    img = paint(img, down(head | sh), CREAM)
    img = paint(img, down(line(R([(30, 20), (36, 20)]), 0.9)), dark(img, 0.7), 0.7)
    fl = poly(R([(9, 20), (3, 13), (9, 13.5), (15, 20), (9, 26.5), (3, 27)]))
    img = paint(img, down(fl), CREAM, 0.45)
    for (a, b, w, al) in (((-2, 20), (11, 20), 3.0, 0.6), ((2, 11), (22, 11), 2.2, 0.55), ((0, 29), (19, 29), 2.2, 0.55), ((10, 6), (24, 6), 1.6, 0.4)):
        img = paint(img, down(tline(R(np.linspace(a, b, 10)), 0.4, w)), CREAM, al)
    return img
def d_kings_road():        # Shadow Seeker: -2 terrain cost, avoid -> roadside milestone with a carved crown, road curving away (olive)
    img = base('ucls_ペペ')
    c = bez((44, 44), (26, 30), (40, 18), (25, 6), n=60)
    road = tline(c, 20, 2.5)
    img = paint(img, down(road), CREAM, 0.7)
    dk = dark(img, 0.6)
    dash = np.zeros(GX.shape, bool)
    for i in range(0, 50, 9): dash |= tline(c[i:i + 5], 1.6, 0.8)
    img = paint(img, down(dash & road), dk, 0.6)
    st = rect(4, 19, 21, 36) | ellipse(12.5, 19.5, 8.5, 7)
    base_ = poly([(1, 40), (3, 35), (22, 35), (24, 40)])
    img = paint(img, down(dil(st | base_, 0.9)), dk, 0.6)
    img = paint(img, down(st | base_), CREAM)
    img = paint(img, down(rect(17.5, 16, 21, 35) & st), dk, 0.22)
    crown = poly([(7, 29), (6.5, 19.5), (10, 23.5), (12.5, 17), (15, 23.5), (18.5, 19.5), (18, 29)]) | rect(7, 30, 18, 32)
    img = paint(img, down(crown | line([(4, 35.2), (21, 35.2)], 1.0)), dk, 0.9)
    img = paint(img, down(circle(12.5, 26, 1.2)), CREAM)
    img = paint(img, down(star4(31, 4.5, 4, 0.22) | star4(6, 6, 3.5, 0.25)), CREAM)
    return img
def d_unstoppable():       # Great Knight: sure hit, no crits taken -> charging ram's head with curled horns (red, horizontal)
    img = base('ucls_ライサンダー')
    R = lambda p: rot(p, 20, 20, -15)
    head = poly(R(np.concatenate([[(12, 11)], bez((12, 11), (22, 8), (30, 12), (37, 19)), bez((37, 19), (38.5, 22), (37, 25), (33, 25)),
                                  bez((33, 25), (28, 25), (25, 28), (21, 33)), bez((21, 33), (17, 34), (13, 30), (11, 24))])))
    th = np.radians(np.linspace(-100, -100 - 330, 80)); r = np.linspace(8.5, 3.2, 80)
    horn = tline(R(np.stack([15 + r * np.cos(th), 18 + r * np.sin(th)], 1)), 5.2, 2.6)
    sp = streak((0, 7), (13, 8), 2.4) | streak((0, 33), (13, 31), 2.4) | streak((0, 20), (8, 20), 2.0)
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
def d_profit_margin():     # Trickster: Lck+2 per kill, halves foe's Hit -> bulging coin purse tied with a cord, coins spilling (dark teal)
    img = base('ucls_アンナ')
    bag = poly(np.concatenate([bez((16, 12), (6, 17), (3, 30), (9, 35)), bez((9, 35), (14, 38.5), (24, 38.5), (29, 35)), bez((29, 35), (34, 30), (31, 17), (23, 12))]))
    top = poly(np.concatenate([bez((16.5, 12), (12, 7), (11, 3), (14, 2.5)), [(17, 5), (19.5, 1.5), (22, 5), (25, 2.5)], bez((25, 2.5), (28, 3), (27, 8), (22.5, 12))]))
    coins = ellipse(31, 35.5, 5.2, 2.6, -10) | ellipse(35, 29.5, 3.6, 3.8) | ellipse(26, 38.5, 4.6, 2.2, 5)
    img = paint(img, down(bag | top | coins), CREAM)
    dk = dark(img, 0.6)
    cord = line([(14.5, 12), (24.5, 12)], 2.0)
    folds = line(bez((17, 14), (13, 22), (12, 32)), 0.9) | line(bez((22, 14), (25, 22), (25, 31)), 0.9) | line(bez((15, 6), (16.5, 9), (17, 11)), 0.8) | line(bez((23.5, 6), (22.5, 9), (22, 11)), 0.8)
    rims = (ellipse(31, 35.5, 5.2, 2.6, -10) & ~ellipse(31, 35.3, 4.0, 1.6, -10)) | (ellipse(35, 29.5, 3.6, 3.8) & ~ellipse(35, 29.5, 2.4, 2.6)) | line([(22, 36.4), (30, 37.0)], 0.0)
    img = paint(img, down(folds & bag), dk, 0.8); img = paint(img, down(dil(coins, 0.8) & bag & ~coins), dk, 0.9)
    img = paint(img, down(rims), dk, 0.75); img = paint(img, down(cord), dk, 0.95)
    img = paint(img, down(tline([(24, 12), (29, 15), (30.5, 20)], 2.0, 1.4) | circle(30.6, 21, 1.5)), CREAM)
    img = paint(img, down(star4(9, 9, 6, 0.18) | star4(36, 21, 3.0, 0.25)), CREAM)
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
    img = paint(img, down(streak((0, 17), (8, 17), 2.2) | streak((0, 24), (7, 24), 2.0)), CREAM, 0.85)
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
def d_iron_litany():       # Iron Litany: Str+2, Mag+2 per kill -> stone wayside cross bound with iron bands, softly glowing (dark teal)
    img = base('鉄経')
    X = rect(16.5, 2, 23.5, 34) | rect(6, 10, 34, 17)
    st = poly([(10, 39.5), (12, 33.5), (28, 33.5), (30, 39.5)])
    G = down(X | st)
    img = paint(img, glow(G, 2.6) * 1.2, CREAM, 0.35)
    img = paint(img, G, CREAM)
    dk = dark(img, 0.6)
    bands = rect(16.5, 24.5, 23.5, 27.5) | rect(10.5, 10, 13.5, 17) | rect(26.5, 10, 29.5, 17)
    inner = rect(16.5, 25.6, 23.5, 26.4) | rect(11.6, 10, 12.4, 17) | rect(27.6, 10, 28.4, 17)
    img = paint(img, down(bands), dk, 0.9); img = paint(img, down(inner), CREAM, 0.5)
    chips = line([(6, 13), (8, 14)], 0.8) | line([(21.5, 31), (23.5, 30)], 0.8) | line([(12, 36.5), (28, 36.5)], 0.9) | line([(18, 5), (19.5, 7)], 0.8)
    img = paint(img, down(chips), dk, 0.6)
    img = paint(img, down((rect(21.5, 2, 23.5, 34) | rect(6, 15, 34, 17)) & X), dk, 0.18)
    img = paint(img, down(star4(20, 13.5, 3.2, 0.3)), dk, 0.55)
    return img
def d_huntress_tally():    # Bow Adept: strikes first, Dex+2 per kill -> leather quiver full of arrows, tally notches cut in its strap (blue)
    img = base('ucls_チェイエン')
    R = lambda p: rot(p, 18, 22, -20)
    tube = poly(R(np.concatenate([[(11, 14), (25, 14)], bez((25, 14), (25.5, 30), (24, 38), (18, 39.5)), bez((18, 39.5), (12, 38), (10.5, 30), (11, 14))])))
    dk = dark(img, 0.6)
    sc = R(bez((25, 16), (40, 18), (38, 34), (24.5, 34), n=60))
    strap = tline(sc, 3.6, 3.6)
    img = paint(img, down(dil(strap, 0.9)), dk, 0.6); img = paint(img, down(strap), CREAM)
    notch = np.zeros(GX.shape, bool)
    for k in (14, 20, 26, 32, 38):
        p = sc[k]; d = sc[k + 1] - sc[k - 1]; n = np.array([-d[1], d[0]]) / np.hypot(*d) * 1.5; notch |= line([p - n, p + n], 0.9)
    img = paint(img, down(notch & strap), dk, 0.95)
    arrows = np.zeros(GX.shape, bool); fl = []
    for x, h in ((13.5, 4), (18, 0.5), (22.5, 3)):
        arrows |= line(R([(x, 14), (x, h + 6)]), 1.8)
        f = poly(R([(x, h), (x - 2.6, h + 3), (x - 2.6, h + 8), (x, h + 6), (x + 2.6, h + 8), (x + 2.6, h + 3)])); arrows |= f; fl.append(f)
    img = paint(img, down(arrows), CREAM)
    img = paint(img, down(line(R([(13.5, 3), (13.5, 11)]), 0.7) | line(R([(18, -0.5), (18, 7.5)]), 0.7) | line(R([(22.5, 2), (22.5, 10)]), 0.7)), dk, 0.8)
    img = paint(img, down(dil(tube, 0.9) & ~tube), dk, 0.8)
    img = paint(img, down(tube), CREAM)
    img = paint(img, down(line(R([(11, 17.5), (25, 17.5)]), 1.1) | line(R([(11.3, 33), (24.7, 33)]), 1.1) | line(R([(14, 20.5), (14, 30.5)]), 0.8) | line(R([(22, 20.5), (22, 30.5)]), 0.8)), dk, 0.85)
    img = paint(img, down(star4(7, 31, 4.5, 0.2)), CREAM)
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
def d_solomons_key():      # Solomon's Key: acts again after healing -> glowing talisman disc on a chain, engraved with a seal (green)
    img = base('王鍵')
    ch = np.zeros(GX.shape, bool)
    for a, b in (((4, -1), (18, 10.5)), ((36, -1), (22, 10.5))):
        for t in np.linspace(0, 1, 6)[:-1]:
            p = np.array(a) + (np.array(b) - a) * (t + 0.1); ch |= ring(*p, 1.4, 1.1)
    G = down(circle(20, 25, 12.5))
    img = paint(img, glow(G, 2.4) * 1.5, CREAM, 0.55)
    img = paint(img, down(ch | ring(20, 11.5, 2.0, 1.4)), CREAM)
    img = paint(img, G, CREAM)
    dk = dark(img, 0.6)
    seal = ring(20, 25, 10.4, 1.0) | ring(20, 25, 3.2, 0.9) | (star4(20, 25, 9, 0.2) & ~circle(20, 25, 3.7)) | (poly(rot(np.array([(20, 19), (21, 24), (20, 31), (19, 24)]), 20, 25, 45)) & ~circle(20, 25, 3.7))
    dots = np.zeros(GX.shape, bool)
    for i in range(4): a = np.radians(45 + 90 * i); dots |= circle(20 + 7.4 * np.cos(a), 25 + 7.4 * np.sin(a), 0.9)
    img = paint(img, down(seal | dots), dk, 0.9)
    img = paint(img, down(star4(32, 9, 4, 0.22) | star4(7, 33, 3, 0.25)), CREAM)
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
DESIGNS = [('狩猟の歌', zoom(d_hunting_chant, 1.06, 20, 22)), ('cls_ホーリーランサー', zoom(d_sacred_vigil, 1.1, 20, 20)), ('cls_踊り子', zoom(d_encore_step, 1.06, 20, 22)),
           ('cls_ジ・アプサラス', zoom(d_celestial_rhythm, 1.15, 20, 20)), ('cls_セーレ', zoom(d_blessed_flight, 1.15, 20, 20)), ('cls_ザ・ブレイド', zoom(d_blade_gods_edge, 1.06, 20, 20)),
           ('ucls_ベルトラン', d_headsmans_finish), ('ucls_ハルヴィン', d_tumblers_exit), ('ucls_ダイトウ', d_immovable_blade),
           ('ucls_コウカ', zoom(d_crimson_requiem, 1.15, 19, 21)), ('ucls_リリアン', d_unseen_arrow), ('ucls_ペペ', d_kings_road),
           ('ucls_ライサンダー', d_unstoppable), ('ucls_キリーク', zoom(d_sure_footed_steed, 1.1, 20, 20)), ('ucls_アンナ', d_profit_margin),
           ('ucls_ヨーカイ', zoom(d_drunken_fist, 1.08, 20, 21)), ('ucls_クレール', zoom(d_forge_hammer, 1.06, 20, 20)), ('ucls_セテス', zoom(d_bishops_blessing, 1.12, 20, 19)),
           ('ucls_ベンディッツ', d_rolling_fortress), ('ucls_イシエト', zoom(d_unending_vigil, 1.08, 20, 19)), ('王命', d_kings_order),
           ('鉄経', d_iron_litany), ('ucls_チェイエン', d_huntress_tally), ('奇手', d_cheap_shot), ('王鍵', d_solomons_key),
           ('神力の覚醒_習得', d_divine_awakening)]
