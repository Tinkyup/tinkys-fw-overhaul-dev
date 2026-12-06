"""Batch b5 of the borrowed-icon redesign (same method and toolkit as redesign.py's pilot)."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *

# ---------------- small helpers (supersampled masks)
def dil(m, px):   # grow a mask by px pixels (octagonal)
    n = int(round(px * SS)); m = m.copy()
    for i in range(n):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        if i % 2:
            g[1:, 1:] |= m[:-1, :-1]; g[:-1, :-1] |= m[1:, 1:]; g[1:, :-1] |= m[:-1, 1:]; g[:-1, 1:] |= m[1:, :-1]
        m = g
    return m
def ell(cx, cy, rx, ry, deg=0):
    a = np.radians(deg); X = GX - cx; Y = GY - cy; u = X * np.cos(a) + Y * np.sin(a); v = -X * np.sin(a) + Y * np.cos(a)
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1
def rrect(x0, y0, x1, y1, r):
    dx = np.maximum(np.maximum(x0 + r - GX, GX - (x1 - r)), 0); dy = np.maximum(np.maximum(y0 + r - GY, GY - (y1 - r)), 0)
    return (np.hypot(dx, dy) <= r) & (GX >= x0) & (GX <= x1) & (GY >= y0) & (GY <= y1)
def heart_pts(cx, cy, s, deg=0, n=100):
    t = np.linspace(0, 2 * np.pi, n)
    p = np.stack([cx + s * np.sin(t) ** 3, cy - s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1)
    return rot(p, cx, cy, deg)
def arc(cx, cy, r, a0, a1, n=60):   # degrees, screen coords (y down)
    t = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)
def head(tip, back, w):   # triangular arrowhead: tip point, a point behind it on the shaft, half-width
    tip = np.array(tip, float); back = np.array(back, float); d = tip - back; d /= np.hypot(*d); nrm = np.array([-d[1], d[0]])
    b = tip - d * w * 1.8; return poly([tip, b + nrm * w, b - nrm * w])
def gap(front, back, w=1.0): return back & ~dil(front, w)
def bg_dark(img):   # a dark tone of the cleaned background, for cut-in details
    a = img[..., 3] > 200; l = img[..., :3].mean(-1); return np.median(img[..., :3][a & (l < np.percentile(l[a], 30))], 0)
def streak(x0, y0, x1, y1, w):   # long tapered motion stroke, thick at (x0, y0)
    return tline(np.linspace((x0, y0), (x1, y1), 14), w, 0.3)
def S(key): return src(INV_SRC[key])
import json
INV_SRC = {f['key']: f['src'] for f in json.load(open('/home/claude/iconjob/rd/inventory.json'))}

# ---------------- designs
def d_crackshot():         # Crackshot: Long Rng, no follow-up -> arrow striking the centre of a far bullseye (round red art)
    img = clean_bg(S('神射'), CREAM, 'radial', thr=70)
    cx, cy = 25, 15
    tgt = ring(cx, cy, 8.6, 2.4) | ring(cx, cy, 4.3, 2.2) | circle(cx, cy, 1.6)
    shaft = line([(7.5, 32.5), (cx - 1, cy + 1)], 2.4)
    fl = poly([(7.5, 32.5), (4.5, 31), (6, 29), (10.5, 28.5)]) | poly([(7.5, 32.5), (9, 35.5), (11, 34), (11.5, 29.5)])
    trail = streak(9, 19.5, 1, 27.5, 2.2) | streak(18, 32, 11, 39, 2.2)
    A = (tgt & ~dil(shaft, 1.0)) | shaft | fl | trail
    return paint(img, down(A), CREAM)

def d_dark_insight():      # Druid: Mag+3, Hit+10 -> open eye whose pupil is a dark crescent moon (teal radial)
    img = clean_bg(S('cls_ドルイド'), CREAM, 'radial', thr=70); dk = bg_dark(img)
    up = bez((4, 21), (12, 9), (28, 9), (36, 21)); lo = bez((36, 21), (28, 33), (12, 33), (4, 21))
    outline = line(np.concatenate([up, lo]), 2.6)
    iris = circle(20, 21, 7.4)
    moon = circle(20, 21, 4.6) & ~circle(22.4, 19.2, 3.9)
    lash = line([(20, 9.5), (20, 5)], 2.2) | line([(12, 11.5), (9.5, 7.5)], 2.2) | line([(28, 11.5), (30.5, 7.5)], 2.2)
    sp = star4(33, 33, 4.5, 0.2) | star4(7, 33, 3, 0.25)
    img = paint(img, down((outline | iris | lash | sp)), CREAM); img = paint(img, down(moon), dk)
    return img

def d_iron_charge():       # Great Knight: Str+2, Def+3 -> heavy lance couched behind a kite shield, charging (olive)
    img = clean_bg(S('cls_グレートナイト'), CREAM, 'diag', thr=170, grow=2); dk = bg_dark(img)
    R = lambda p: rot(p, 17, 22, 45)
    lance = poly(R([(17, -2), (22.5, 24), (11.5, 24)])) | poly(R([(9, 24), (25, 24), (23, 28), (11, 28)])) | line(R([(17, 28), (17, 36)]), 3.2)
    sh = poly(np.concatenate([[(22, 21)], bez((22, 21), (29, 19), (36, 21)), bez((36, 21), (37, 31), (29, 38)), bez((29, 38), (21, 31), (22, 21))]))
    emb = line([(29, 23.5), (29, 34.5)], 1.6) | line([(25, 27), (33, 27)], 1.6)
    sl = streak(11, 13, 1, 23, 2.4) | streak(16, 6, 6, 16, 2.0) | streak(24, 3, 18, 9, 1.8)
    A = gap(sh, lance | sl, 1.3) | sh
    img = paint(img, down(A), CREAM); img = paint(img, down(emb & sh), dk, 0.9)
    return img

def d_iron_body():         # War Monk: Str+2, Res+2, Avo+10 -> monk's iron ringed staff (khakkhara) with a holy sparkle (teal radial)
    img = clean_bg(S('cls_バトルモンク'), CREAM, 'radial', thr=70); dk = bg_dark(img)
    R = lambda p: rot(p, 20, 20, 30)
    staff = line(R([(20, 18), (20, 38)]), 3.4) | poly(R([(15.5, 17.2), (24.5, 17.2), (23, 20.4), (17, 20.4)])) | circle(*R([(20, 38)])[0], 2.2)
    loop = R(np.concatenate([bez((20, 18), (11, 14), (13, 5)), bez((13, 5), (15, 0.5), (20, -0.5)), bez((20, -0.5), (25, 0.5), (27, 5)), bez((27, 5), (29, 14), (20, 18))]))
    L = line(loop, 3.2) | poly(R([(20, -4), (22.2, 0.5), (17.8, 0.5)])) | line(R([(20, 5), (20, 17)]), 2.4)
    rings = np.zeros(GX.shape, bool)
    for (x, y) in ((10.8, 9.5), (29.2, 9.5), (10.6, 15.8), (29.4, 15.8)):
        (px, py), = R([(x, y)]); rings |= ring(px, py, 2.6, 1.9)
    A = staff | L | rings
    img = paint(img, down(A), CREAM)
    img = paint(img, down(star4(8.5, 29, 7, 0.2) | star4(33, 33, 4, 0.22)), CREAM)
    return img

def d_forge_hardened():    # Blacksmith: Str+2, Def+3 -> hammer striking an anvil with sparks (teal radial)
    img = clean_bg(S('cls_鍛冶師'), CREAM, 'radial', thr=70)
    anv = poly(np.concatenate([[(4.5, 21)], [(34, 21), (34, 26), (27, 26)], bez((27, 26), (24, 27), (24, 30)), [(29, 33), (29, 36), (11, 36), (11, 33), (16, 30)],
                               bez((16, 30), (16, 27), (13, 26)), bez((13, 26), (8, 25.5), (4.5, 21))]))
    R = lambda p: rot(p, 26, 12, 30)
    ham = poly(R([(20.5, 9), (31.5, 9), (31.5, 15.5), (20.5, 15.5)])) | line(R([(26, 9), (26, -3)]), 2.8)
    sp = star4(13, 13, 6.5, 0.2) | star4(6, 7, 3, 0.25) | line([(18, 17), (16, 15)], 1.4)
    return paint(img, down(anv | ham | sp), CREAM)

def d_enlightened_flow():  # Awakened: Mag+2, Spd+2, Res+2 -> lotus with a shining orb above (blue)
    img = clean_bg(S('cls_覚者'), CREAM, 'adiag', thr=200, grow=3)
    def petal(b, t, w):
        b = np.array(b, float); t = np.array(t, float); d = t - b; n = np.array([-d[1], d[0]]) / np.hypot(*d)
        m = (b + t) / 2
        return poly(np.concatenate([bez(b, m + n * w, t), bez(t, m - n * w, b)]))
    c = petal((20, 33), (20, 12), 7.5)
    l1 = petal((19, 33), (8, 17), 6); r1 = petal((21, 33), (32, 17), 6)
    l2 = petal((18, 33.5), (3, 27), 4.5); r2 = petal((22, 33.5), (37, 27), 4.5)
    A = gap(l1 | r1, gap(c, l2 | r2, 1.0), 1.0) | gap(c, l1 | r1, 1.0) | c
    orb = circle(20, 6.5, 2.6) | star4(20, 6.5, 6, 0.2)
    return paint(img, down(A | orb), CREAM)

def d_yin_yang():          # Yin-Yang Reversal: swaps Str and Mag -> large engraved yin-yang turning in two swirling streaks (round red art)
    img = clean_bg(S('陰陽転'), CREAM, 'radial', thr=80); dk = bg_dark(img)
    cx, cy, r = 20, 20, 12
    disk = circle(cx, cy, r)
    wht = (disk & (GX < cx) & ~circle(cx, cy + r / 2, r / 2)) | circle(cx, cy - r / 2, r / 2)
    wht = (wht & ~circle(cx, cy - r / 2, 2.0)) | circle(cx, cy + r / 2, 2.0)
    A = wht | ring(cx, cy, r, 2.0)
    sw = tline(arc(cx, cy, 16, 200, 300), 0.4, 3.4) | tline(arc(cx, cy, 16, 20, 120), 0.4, 3.4)
    img = paint(img, glow(down(A), 1.6) * 0.6, (255, 200, 170), 0.6)
    img = paint(img, down(A | sw), CREAM); img = paint(img, down(ring(cx, cy, r - 2.2, 0.8) & wht), dk, 0.5)
    return img

def d_blazing_pursuit():   # Naja: ignores terrain, -2 move cost -> fireball comet with a long flame tail (navy / maroon)
    img = clean_bg(S('ucls_ナジャ'), CREAM, 'adiag', thr=70); dk = bg_dark(img)
    hx, hy, r = 26.5, 13.5, 6.5
    tail = poly(np.concatenate([[(hx - r * 0.72, hy - r * 0.7)], bez((hx - r * 0.72, hy - r * 0.7), (14, 18), (3, 37)), bez((3, 37), (18, 26), (hx + r * 0.7, hy + r * 0.72))]))
    tongues = tline(bez((hx - 5.5, hy - 3.5), (13, 9), (5, 17)), 3.6, 0.8) | tline(bez((hx + 3.5, hy + 5.5), (22, 25), (16, 37)), 3.6, 0.8)
    fb = circle(hx, hy, r)
    core = line(bez((hx - 2, hy + 2), (14, 24), (8, 32)), 1.2)
    sp = star4(34.5, 31, 4, 0.22) | star4(8, 7, 3.2, 0.25)
    img = paint(img, down(fb | tail | tongues | sp), CREAM); img = paint(img, down(core & ~dil(fb, 0)), dk, 0.5)
    return img

def d_shield_captain():    # Bacchanir: Shld+5 after combat, Ddg+15 to allies -> big shield with a captain's chevron, ally shields behind (blue)
    img = clean_bg(S('ucls_バッカニア'), CREAM, 'radial', thr=90)
    def shield(cx, top, w, h):
        return poly(np.concatenate([[(cx - w / 2, top)], bez((cx - w / 2, top), (cx, top - h * 0.12), (cx + w / 2, top)),
                                    bez((cx + w / 2, top), (cx + w / 2, top + h * 0.7), (cx, top + h)), bez((cx, top + h), (cx - w / 2, top + h * 0.7), (cx - w / 2, top))]))
    big = shield(20, 7, 21, 29); sl = shield(7.5, 13, 12, 17); sr = shield(32.5, 13, 12, 17)
    chev = line([(13, 17), (20, 22), (27, 17)], 2.6) | line([(13, 23.5), (20, 28.5), (27, 23.5)], 2.6)
    A = gap(big, sl | sr, 1.3) | (big & ~chev)
    return paint(img, down(A), CREAM)

def d_anatomists_cut():    # Fabio: at least 8 damage, crits +10 -> scalpel with a critical gleam (olive)
    img = clean_bg(S('ucls_ファビオ'), CREAM, 'diag', thr=150, grow=3); dk = bg_dark(img)
    R = lambda p: rot(p, 20, 20, 45)
    hp = R([(17.4, 21), (22.6, 21), (22.6, 39), (17.4, 39)])
    blade = R(np.concatenate([[(17.4, 21), (17.4, 9)], bez((17.4, 9), (18, 2), (22.5, -1)), bez((22.5, -1), (24.5, 9), (22.6, 15)), [(22.6, 21)]]))
    A = poly(hp) | poly(blade)
    cutl = poly(R([(16, 20.4), (24, 20.4), (24, 22), (16, 22)]))
    grip = line(R([(20, 26), (20, 35)]), 1.0)
    sp = star4(9.5, 10, 7.5, 0.17) | star4(31, 31, 4, 0.22)
    img = paint(img, down(A & ~cutl), CREAM); img = paint(img, down(grip & A), dk, 0.7); img = paint(img, down(sp), CREAM)
    return img

def d_piercing_shot():     # Pieter: effective vs. armored -> arrow driven through a knight's helm (olive radial)
    img = clean_bg(S('ucls_ピーテル'), CREAM, 'radial', thr=130, grow=3); dk = bg_dark(img)
    helm = poly(np.concatenate([bez((10, 34), (9.5, 24), (10, 16)), bez((10, 16), (10.5, 4), (20, 4)), bez((20, 4), (29.5, 4), (30, 16)), bez((30, 16), (30.5, 24), (30, 34)), bez((30, 34), (20, 31.5), (10, 34))]))
    slit = rrect(11.5, 15, 28.5, 18.4, 1.5)
    ridge = line([(20, 19.5), (20, 31)], 1.2) | line([(20, 4.5), (20, 13.5)], 1.0)
    shaft = line([(4, 32), (33, 9)], 2.4); hd = head((36.5, 6), (33, 9), 3.2)
    fl = poly([(4, 32), (1.5, 28.5), (4.5, 27.5), (8, 29)]) | poly([(4, 32), (7.5, 34.5), (8.8, 31.5), (7.2, 28.6)])
    H = helm & ~slit
    A = gap(shaft | hd, H, 1.1) | shaft | hd | fl
    img = paint(img, down(A), CREAM); img = paint(img, down(ridge & H & ~dil(shaft, 1.1)), dk, 0.75)
    return img

def d_shadow_feint():      # Diego: Confusion, follow-up before counter -> sword thrust straight through a decoy silhouette dissolving into smoke (maroon radial)
    img = clean_bg(S('ucls_ディエゴ'), CREAM, 'radial', thr=130, grow=3); dk = bg_dark(img)
    dec = circle(17, 11, 5.2) | poly(np.concatenate([[(2, 41)], bez((2, 41), (3, 22), (11, 19)), [(23, 19)], bez((23, 19), (31, 22), (32, 41))]))
    holes = np.zeros(GX.shape, bool)
    for (x, y, r) in ((27, 22, 2.6), (30, 28, 3.0), (25, 31, 2.0), (31, 35, 2.4), (21, 9, 1.6), (22.5, 14, 1.8), (28, 39, 2.2)): holes |= circle(x, y, r)
    smoke = circle(33.5, 17, 2.2) | circle(36, 12.5, 1.6) | circle(35, 25, 1.8) | circle(38, 21, 1.2) | circle(25, 4.5, 1.6) | circle(28, 2, 1.0)
    R = lambda p: rot(p, 22, 24, 62) * [-1, 1] + [40, 0]
    sw = poly(R([(20, -9), (23.2, -4.5), (23, 26), (17, 26)])) | poly(R([(13, 26), (27, 26), (27, 28.8), (13, 28.8)])) | line(R([(20, 28.8), (20, 35)]), 3.0) | circle(*R([(20, 36.6)])[0], 2.2)
    fuller = line(R([(20, 0), (20, 23)]), 0.9)
    D = dec & ~holes & ~dil(sw, 1.2)
    img = paint(img, down(D), CREAM, 0.6); img = paint(img, down(smoke), CREAM, 0.4)
    img = paint(img, down(sw), CREAM); img = paint(img, down(fuller & sw), dk, 0.6)
    return img

def d_arts_master():       # Tobias: +2 combat arts, durability 0 -> open technique scroll with arts sparkles (maroon)
    img = clean_bg(S('ucls_トビヤス'), CREAM, 'radial', thr=90); dk = bg_dark(img)
    sheet_ = rrect(8, 15, 32, 33, 0.5)
    rl = rrect(3, 12.5, 9.5, 35.5, 3.2); rr = rrect(30.5, 12.5, 37, 35.5, 3.2)
    A = gap(rl | rr, sheet_, 1.0) | rl | rr
    mark = poly([(20 + (6.8 if i % 2 == 0 else 2.8) * np.cos(np.radians(-90 + 36 * i)), 24.4 + (6.8 if i % 2 == 0 else 2.8) * np.sin(np.radians(-90 + 36 * i))) for i in range(10)])
    sp = star4(13, 6.5, 4.2, 0.22) | star4(27, 6.5, 4.2, 0.22)
    img = paint(img, down(A & ~mark), CREAM); img = paint(img, down(mark), dk, 0.0); img = paint(img, down(sp), CREAM)
    img = paint(img, down(line([(6.2, 15), (6.2, 33)], 1.0) | line([(33.8, 15), (33.8, 33)], 1.0)), dk, 0.5)
    return img

def d_fools_luck():        # Io: avoids / hits by Lck -> four-leaf clover (teal radial)
    img = clean_bg(S('ucls_イオ'), CREAM, 'radial', thr=70)
    cx, cy = 19, 18; L = np.zeros(GX.shape, bool)
    for ang in (45, 135, 225, 315):
        a = np.radians(ang - 90); hx, hy = cx + 7.6 * np.cos(a), cy + 7.6 * np.sin(a)
        L |= poly(heart_pts(hx, hy, 7.6, ang))
    cuts = line([(cx - 14, cy), (cx + 14, cy)], 1.3) | line([(cx, cy - 14), (cx, cy + 14)], 1.3)
    L = (L & ~cuts) | circle(cx, cy, 2.0)
    stem = tline(bez((cx, cy), (24, 29), (31, 36.5)), 3.2, 2.2)
    sp = star4(34, 6.5, 4.5, 0.2)
    return paint(img, down(L | stem | sp), CREAM)

def d_trick_sleeve():      # Talimoon: Silence on hit, durability 0 -> hidden blade springing from a leather wrist bracer, with a glint (brown radial)
    img = clean_bg(S('ucls_タリムーン'), CREAM, 'radial', thr=90); dk = bg_dark(img)
    arm = tline([(-3, 43), (17, 23)], 9.5, 10.5)
    fist = ell(20.5, 18.5, 7.0, 6.0, -45)
    br = poly([(0.5, 31), (10.5, 21), (19, 29.5), (9, 39.5)])
    lace = line([(4.5, 31.5), (12.5, 29.5)], 1.0) | line([(6.5, 27.5), (8.5, 35.5)], 1.0) | line([(8.5, 27.5), (16.5, 25.5)], 1.0) | line([(10.5, 23.5), (12.5, 31.5)], 1.0)
    edges = line([(0.5, 31), (9, 39.5)], 1.1) | line([(10.5, 21), (19, 29.5)], 1.1)
    knuck = line([(17, 13.5), (25.5, 22)], 1.0) | line([(14.6, 17.4), (19.6, 12.4)], 0.9) | line([(17.6, 20.4), (22.6, 15.4)], 0.9)
    blade = poly([(20.2, 25.6), (23.8, 29.2), (36.5, 13), (39.5, 6.5), (33, 9.5)])
    A = (arm | fist | br) & ~dil(blade, 1.0)
    img = paint(img, down(A), CREAM); img = paint(img, down((edges | lace | knuck) & A), dk, 0.8)
    img = paint(img, down(blade), CREAM); img = paint(img, down(line([(22.4, 27.0), (36, 11)], 0.8)), dk, 0.5)
    img = paint(img, down(star4(31, 6, 6, 0.15) | streak(29, 33, 36, 26, 1.8)), CREAM)
    return img

def d_forest_hermit():     # Troia: terrain cost -2, heals +8 -> pine tree with healing sparkles (olive radial)
    img = clean_bg(S('ucls_トロイア'), CREAM, 'radial', thr=110)
    T = poly([(20, 3), (27.5, 13), (12.5, 13)]) | poly([(20, 8), (30.5, 21), (9.5, 21)]) | poly([(20, 14), (33.5, 30), (6.5, 30)]) | rrect(17.6, 29, 22.4, 36.5, 0.6)
    tiers = line([(13.5, 13.5), (26.5, 13.5)], 1.0) | line([(10.5, 21.5), (29.5, 21.5)], 1.0)
    sp = star4(7, 8, 5, 0.2) | star4(33, 7, 3.2, 0.25) | star4(32.5, 34.5, 3.2, 0.25)
    img = paint(img, down(T & ~tiers), CREAM); img = paint(img, down(sp), CREAM)
    return img

def d_archmage():          # Smirnos: attacks first, magic follow-up -> gnarled staff topped by a blazing crystal, arcane sparks and rays (navy)
    img = clean_bg(S('ucls_スミルノス'), CREAM, 'vert', thr=170, grow=3); dk = bg_dark(img)
    c = bez((4, 41), (12, 30), (14, 27), (22, 16), n=30); c = c + np.stack([0.9 * np.sin(np.linspace(0, 9, 30)), 0.9 * np.cos(np.linspace(0, 7, 30))], 1)
    staff = tline(c, 5.0, 3.6) | circle(9.5, 33, 2.4) | circle(16.5, 24, 2.2)
    claws = tline(bez((21, 17), (19, 11), (23, 6)), 2.6, 1.2) | tline(bez((22, 16), (29, 16), (33, 12)), 2.6, 1.2)
    cr = poly(rot([(27, 1.5), (31, 10), (27, 18), (23, 10)], 27, 10, 45))
    facet = line(rot([(27, 1.5), (27, 18)], 27, 10, 45), 0.9) | line(rot([(23, 10), (31, 10)], 27, 10, 45), 0.9)
    rays = np.zeros(GX.shape, bool)
    for a in (-170, -135, -95, -10, 30, 70):
        t = np.radians(a); rays |= streak(27 + 8 * np.cos(t), 10 + 8 * np.sin(t), 27 + 17 * np.cos(t), 10 + 17 * np.sin(t), 2.0)
    sp = star4(10, 12, 4.5, 0.2) | star4(35, 26, 3.5, 0.22) | star4(28, 30, 2.4, 0.25)
    img = paint(img, glow(down(cr | rays), 2.0) * 0.9, (150, 190, 255), 0.7)
    img = paint(img, down(staff | claws | rays | sp), CREAM); img = paint(img, down(cr), CREAM)
    img = paint(img, down(line(c[3:26], 0.8) & staff), dk, 0.45); img = paint(img, down(facet & cr), (150, 180, 230), 0.8)
    return img

def d_sages_riddle():      # Myson: halves foe's Hit, Res+3 to allies -> sphinx head in profile with a striped headdress, a sparkle for the riddle (maroon radial)
    img = clean_bg(S('ucls_ミュソン'), CREAM, 'radial', thr=130, grow=2); dk = bg_dark(img)
    hood = poly(np.concatenate([[(22, 7.5)], bez((22, 7.5), (19, 2), (11, 3)), bez((11, 3), (4, 5), (4, 15)), bez((4, 15), (3, 28), (0, 41)), [(15, 41), (16, 22)]]))
    face = poly(np.concatenate([[(15.5, 7.5), (22, 7.5)], bez((22, 7.5), (23.5, 12), (28, 18)), [(29, 20), (25.8, 21), (26.8, 23), (25.2, 24.2), (26.2, 26.2)],
                                bez((26.2, 26.2), (25, 30), (20.5, 30)), [(16.5, 29), (15.5, 14)]]))
    beard = poly([(20.5, 29.5), (24.5, 29.5), (24, 38.5), (21, 38.5)])
    lap = poly([(13, 18), (17.5, 22), (19, 41), (12, 41)])
    F = face | beard; L = lap
    H = hood & ~dil(F | L, 1.1)
    L2 = L & ~dil(F, 1.1)
    stripes = np.zeros(GX.shape, bool)
    for k in range(5): stripes |= line([(1, 12 + k * 6), (16, 10.5 + k * 6)], 1.6)
    lstr = line([(12.5, 27), (18.5, 27.5)], 1.4) | line([(12.2, 33), (18.8, 33.5)], 1.4)
    band = line(bez((15.5, 7.2), (19, 6.6), (22.2, 7.5)), 1.4)
    eye = ell(20.8, 13.2, 2.0, 0.9); brow = line([(18.5, 11), (22.8, 11.3)], 1.0)
    img = paint(img, down(H | L2 | F), CREAM)
    img = paint(img, down((stripes & H) | (lstr & L2) | ((eye | brow | band) & F)), dk, 0.8)
    img = paint(img, down(star4(32, 8, 6.5, 0.17) | star4(34, 31, 3.2, 0.25)), CREAM)
    return img

def d_war_gods_tempo():    # Mars: counters at any range, phys damage 80% -> round buckler and a sword swung up into an impact burst (blue ring)
    img = clean_bg(S('ucls_マーズ'), CREAM, 'ring', thr=80); dk = bg_dark(img)
    R = lambda p: rot(p, 24, 16, 45)
    sw = poly(R([(24, -6), (26.8, -2), (26.6, 20), (21.4, 20)])) | poly(R([(16, 20), (32, 20), (32, 23), (16, 23)])) | line(R([(24, 23), (24, 29)]), 3.0) | circle(*R([(24, 30.6)])[0], 2.2)
    fuller = line(R([(24, -1), (24, 17)]), 1.0)
    sh = circle(12, 28.5, 10.5)
    shd = ring(12, 28.5, 7.8, 1.0) | circle(12, 28.5, 2.6)
    burst = poly([(33 + (8.5 if i % 2 == 0 else 2.6) * np.cos(np.radians(22.5 * i)), 7 + (8.5 if i % 2 == 0 else 2.6) * np.sin(np.radians(22.5 * i))) for i in range(16)])
    A = gap(sw, sh, 1.2) | sw
    img = paint(img, down(burst), CREAM, 0.75); img = paint(img, down(A), CREAM)
    img = paint(img, down((shd & sh & ~dil(sw, 1.2)) | (fuller & sw)), dk, 0.75)
    return img

def d_undertow():          # Undertow: Slow on hit -> heavy whirlpool, a tapered current dragging inward (dark teal)
    img = clean_bg(S('引潮'), CREAM, 'ring', thr=230, grow=3); dk = bg_dark(img)
    t = np.linspace(0.8, 4.2 * np.pi, 300); r = 0.8 + 1.15 * t
    sp = np.stack([20 + r * np.cos(t), 21 + r * np.sin(t) * 0.92], 1)
    A = tline(sp, 1.2, 6.0)
    eng = line(sp[150:], 0.8)
    drops = circle(33, 3, 1.4) | circle(37.5, 4, 1.0)
    img = paint(img, down(A | drops), CREAM); img = paint(img, down(eng & A), dk, 0.55)
    return img

def d_royal_guard():       # Royal Guard: unit and allies take half damage -> crown over crossed spears (blue ring)
    img = clean_bg(S('近衛'), CREAM, 'ring', thr=80)
    def spear(sg):
        X = lambda p: [(20 + sg * (x - 20), y) for x, y in p]
        (ex, ey), = X([(31.8, 8.2)])
        sh = line(X([(5, 37), (28.5, 13.5)]), 2.4)
        tip = ell(ex, ey, 5.2, 2.2, -45 * sg)
        guard = line(X([(25.6, 13.4), (28.6, 16.4)]), 2.2)
        return sh | tip
    hl = spear(1); hr = spear(-1)
    crown = poly([(11, 33), (10, 23.5), (15.5, 27.5), (20, 20.5), (24.5, 27.5), (30, 23.5), (29, 33)]) | circle(10, 22.3, 1.7) | circle(20, 19.3, 1.8) | circle(30, 22.3, 1.7)
    crown |= rrect(11, 33.6, 29, 36.4, 0.6)
    A = gap(crown, hl | hr, 1.3) | crown
    return paint(img, down(A), CREAM)

def d_mad_dogs_run():      # Lechner: passes foes, acts again after a kill -> snarling dog head in side view, speed lines (cyan)
    img = clean_bg(S('ucls_レヒネル'), CREAM, 'vert', thr=200, grow=3); dk = bg_dark(img)
    skull = ell(17.5, 17.5, 9, 7.5, -10)
    ear = poly([(11, 13), (6.5, 4), (18, 9.5)])
    snout = poly(np.concatenate([[(20, 10.5)], bez((20, 10.5), (28, 12), (34, 15)), bez((34, 15), (37, 17.5), (34, 20)), [(22, 21)]]))
    jaw = poly([(21, 24), (32, 24.2), (29.5, 27.5), (20, 29.5)])
    neck = poly([(11, 21), (21.5, 24), (22, 30), (19, 37.5), (12, 37.5), (13, 33), (9, 32), (11, 28), (7.5, 26.5)])
    head_ = skull | ear | snout | neck
    mouth = poly([(23, 21), (35, 20), (32, 24.2), (21, 24)])
    teeth = poly([(26, 20.4), (28, 20.3), (27, 23)]) | poly([(30.5, 20.1), (32.4, 20), (31.4, 22.6)]) | poly([(27.5, 24.3), (29.5, 24.3), (28.5, 21.8)])
    D = (head_ & ~mouth) | jaw | teeth
    eye = ell(23, 14.5, 1.6, 1.1, 15); brow = line([(20, 12.4), (25.8, 13.8)], 1.1); nose = circle(35, 16.8, 1.3)
    wr = line([(28.5, 13.5), (30.5, 15.5)], 0.9)
    sl = streak(8, 13, 0, 13, 2.2) | streak(8, 19, 0, 19, 2.2) | streak(9, 25, 2, 25, 2.0)
    img = paint(img, down(D | sl), CREAM); img = paint(img, down((eye | brow | nose | wr) & D), dk, 0.9)
    return img

def d_hares_leap():        # Hare's Leap: moves 2 after combat -> leaping hare with a jump arc (olive)
    img = clean_bg(S('兎跳'), CREAM, 'diag', thr=120, grow=2)
    body = ell(19, 20, 9.5, 5.6, -18) | ell(13, 22.5, 5.2, 5.0)
    hd = ell(29.5, 13.5, 4.6, 3.8, -20)
    ears = tline([(28, 11), (21, 3)], 3.4, 1.8) | tline([(30, 10), (26, 2)], 3.2, 1.6)
    hind = tline([(11, 25), (6, 29), (1.5, 30)], 4.0, 2.0)
    fore = tline([(25, 19), (31, 22), (35, 22)], 2.6, 1.8)
    tail = circle(8.3, 17.8, 2.2)
    H = body | hd | ears | hind | fore | tail
    eye = circle(30.8, 12.8, 0.8)
    trail = line(bez((4, 37), (17, 31), (31, 37)), 1.8) & ~dil(H, 1.0)
    img = paint(img, down((H & ~eye) | trail), CREAM)
    return img

def d_glib_tongue():       # Glib Tongue: foe cannot follow up -> serpent rearing with a forked tongue (maroon radial)
    img = clean_bg(S('巧舌'), CREAM, 'radial', thr=110); dk = bg_dark(img)
    body = tline(bez((19, 15), (6, 20), (8, 31), (22, 29)), 7.0, 5.6) | tline(bez((22, 29), (34, 27), (34, 37), (20, 40)), 5.6, 3.5)
    headm = ell(25, 12, 7.4, 5.0, 12)
    jaw = poly([(28, 13), (33.5, 14.5), (31.5, 17.5), (24, 16.5)])
    H = body | headm
    eye = ell(26.5, 9.8, 1.4, 0.9, 12); mouth = line([(27.5, 14.4), (32.2, 15.4)], 0.9)
    tongue = line([(32, 15.2), (35.5, 16.4)], 1.2) | line([(35.5, 16.4), (38, 14.6)], 1.1) | line([(35.5, 16.4), (38, 18.6)], 1.1)
    scales = np.zeros(GX.shape, bool)
    for t in np.linspace(0.15, 0.9, 6):
        p = bez((19, 15), (6, 20), (8, 31), (22, 29))[int(t * 39)]; scales |= line([(p[0] - 1.6, p[1] - 0.8), (p[0] + 1.6, p[1] + 0.8)], 0.8)
    img = paint(img, down(H | tongue), CREAM); img = paint(img, down(((eye | mouth) & H) | (scales & body)), dk, 0.8)
    img = paint(img, down(star4(8, 7, 4, 0.22)), CREAM)
    return img

def d_long_vigil():        # Long Vigil: Def/Res x1.5 within 5 spaces -> watchtower under a crescent moon (maroon ring)
    img = clean_bg(S('久候'), CREAM, 'ring', thr=80)
    body = poly([(13.5, 16), (24.5, 16), (27, 37), (11, 37)])
    top = poly([(10, 10), (13, 10), (13, 7), (16.5, 7), (16.5, 10), (21.5, 10), (21.5, 7), (25, 7), (25, 10), (28, 10), (28, 15), (10, 15)])
    win = rrect(17, 19.5, 21, 26, 1.8); door = rrect(16.5, 30.5, 21.5, 38, 2.4)
    ledge = line([(12.2, 15.5), (25.8, 15.5)], 0.9)
    moon = circle(32, 9, 5.2) & ~circle(34.6, 7.0, 4.4)
    T = (body | top) & ~win & ~door & ~ledge
    T = np.roll(T, -2 * SS, axis=1)
    sp = star4(34, 22, 3.2, 0.25) | star4(5, 24, 2.6, 0.25)
    return paint(img, down(T | moon | sp), CREAM)

def d_herald():            # Herald of the Games: Hit/Avo+10 to allies -> arena gate arch, portcullis half raised, two pennants on top (orange)
    img = clean_bg(S('Solel_herald'), CREAM, 'diag', thr=90); dk = bg_dark(img)
    wall = rrect(3, 14, 37, 42, 0.5) | poly([(3, 14), (3, 10.5), (7.5, 10.5), (7.5, 14)]) | poly([(32.5, 14), (32.5, 10.5), (37, 10.5), (37, 14)]) | poly([(17.5, 14), (17.5, 10.5), (22.5, 10.5), (22.5, 14)])
    opening = circle(20, 26, 9.5) | rrect(10.5, 26, 29.5, 43, 0)
    grille = np.zeros(GX.shape, bool)
    for x in (13, 17.5, 22.5, 27): grille |= line([(x, 15), (x, 29)], 1.6) | poly([(x - 1.4, 29), (x + 1.4, 29), (x, 32)])
    grille |= line([(10, 21), (30, 21)], 1.4) | line([(10, 26.5), (30, 26.5)], 1.4)
    grille &= opening
    blocks = line([(3, 19), (10, 19)], 0.9) | line([(30, 19), (37, 19)], 0.9) | line([(3, 25), (10.5, 25)], 0.9) | line([(29.5, 25), (37, 25)], 0.9) | line([(3, 31), (10.5, 31)], 0.9) | line([(29.5, 31), (37, 31)], 0.9) \
        | line([(6.5, 19), (6.5, 25)], 0.9) | line([(33.5, 25), (33.5, 31)], 0.9) | line([(6.5, 31), (6.5, 37)], 0.9) | line([(33.5, 19), (33.5, 14)], 0.9)
    key = poly([(18, 15.6), (22, 15.6), (21.2, 17.8), (18.8, 17.8)])
    poles = line([(5.2, 11), (5.2, 0)], 1.6) | line([(34.8, 11), (34.8, 0)], 1.6)
    pen = poly(np.concatenate([[(6, 0.5)], bez((6, 0.5), (11, 1), (16, 3)), bez((16, 3), (11, 5), (6, 6.5))])) | poly(np.concatenate([[(34, 0.5)], bez((34, 0.5), (29, 1), (24, 3)), bez((24, 3), (29, 5), (34, 6.5))]))
    W = wall & ~opening
    img = paint(img, down(W | poles | pen), CREAM); img = paint(img, down(grille), CREAM, 0.9)
    img = paint(img, down((blocks | key | ring(20, 26, 9.5 + 1.4, 1.0)) & W), dk, 0.75)
    return img

DESIGNS = [('神射', d_crackshot), ('cls_ドルイド', d_dark_insight), ('cls_グレートナイト', d_iron_charge), ('cls_バトルモンク', d_iron_body),
           ('cls_鍛冶師', d_forge_hardened), ('cls_覚者', d_enlightened_flow), ('陰陽転', d_yin_yang), ('ucls_ナジャ', d_blazing_pursuit),
           ('ucls_バッカニア', d_shield_captain), ('ucls_ファビオ', d_anatomists_cut), ('ucls_ピーテル', d_piercing_shot), ('ucls_ディエゴ', d_shadow_feint),
           ('ucls_トビヤス', d_arts_master), ('ucls_イオ', d_fools_luck), ('ucls_タリムーン', d_trick_sleeve), ('ucls_トロイア', d_forest_hermit),
           ('ucls_スミルノス', d_archmage), ('ucls_ミュソン', d_sages_riddle), ('ucls_マーズ', d_war_gods_tempo), ('引潮', d_undertow),
           ('近衛', d_royal_guard), ('ucls_レヒネル', d_mad_dogs_run), ('兎跳', d_hares_leap), ('巧舌', d_glib_tongue), ('久候', d_long_vigil),
           ('Solel_herald', d_herald)]
