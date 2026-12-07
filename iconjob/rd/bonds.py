"""Personal-ability display rows, part 1: the 23 bonds (owner 2026-12-07: "there are still icons that use duplicated other skills - like the
bond icons?"). Same toolkit as the approved redesign; every bond has the same amber background, each its own symbol."""
import sys; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
from b3 import *
_bg = {}
BG = {'teal': ('IconSkill_Axe^q', 'radial', 60, 2, .85), 'olive': ('IconSkill_SID_用心棒', 'radial', 90, 2, .85), 'blue': ('IconSkill_SID_臨戦態勢', 'radial', 60, 2, .95),
      'navy': ('IconSkill_SID_戦神の眼', 'ring', 130, 3, .8), 'dteal': ('IconSkill_SID_速さの呪縛', 'ring', 160, 2, 1), 'indigo': ('IconSkill_SID_業師', 'adiag', 60, 2, .95),
      'brown': ('IconSkill_SID_鎧葬流', 'vert', 60, 2, 1), 'streak': ('IconSkill_SID_影晦まし', 'horiz', 120, 3, 1), 'red': ('IconSkill_SID_大技', 'horiz', 60, 2, .85),
      'green': ('IconSkill_SID_烈日', 'ring', 150, 2, .75), 'amber': ('IconSkill_SID_助太刀', 'adiag', 90, 2, .9), 'aqua': ('IconSkill_SID_無事の祈り', 'ring', 110, 2, .85),
      'magenta': ('IconSkill_SID_暴虐の一撃', 'radial', 110, 2, .85), 'bone': ('IconSkill_SID_悪運', 'ring', 110, 3, .8), 'azure': ('IconSkill_SID_天柱', 'ring', 150, 3, .9)}
def bg(n):
    if n not in _bg: s, k, t, g, f = BG[n]; im = cb(s, k, t, g); im[..., :3] *= f; _bg[n] = im
    return _bg[n].copy()
def icon(b, m, tint=None, col=None): # cream symbol; optional tinted part
    im = paint(bg(b), down(m), CREAM); return im if tint is None else paint(im, down(tint), col)
def heart(cx, cy, s):
    t = np.linspace(0, 2 * np.pi, 100); return poly(np.stack([cx + s * np.sin(t) ** 3, cy - s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1))
def bust(cx, cy, s): # head centre at cy; shoulders below
    return circle(cx, cy, 4.2 * s) | (ellipse(cx, cy + 13 * s, 8 * s, 7.6 * s) & (GY < cy + 13 * s))
def sword(cx, cy, L, deg, w=4.0): # centred on (cx, cy), point up before rotation
    R = lambda p: rot(p, cx, cy, deg); t, b = cy - L / 2, cy + L / 2; g = b - L * .27
    return poly(R([(cx, t), (cx + w / 2, t + 3.5), (cx + w / 2, g), (cx - w / 2, g), (cx - w / 2, t + 3.5)])) | line(R([(cx - w * 1.4, g + .8), (cx + w * 1.4, g + .8)]), 2.2) | line(R([(cx, g), (cx, b - 1)]), 2.4) | circle(*R([(cx, b - 1)])[0], 1.8)
def shield(cx, cy, s):
    return poly(np.concatenate([[(cx - 11 * s, cy - 11 * s), (cx, cy - 14 * s), (cx + 11 * s, cy - 11 * s)], bez((cx + 11 * s, cy - 11 * s), (cx + 12 * s, cy + 7 * s), (cx, cy + 15 * s)), bez((cx, cy + 15 * s), (cx - 12 * s, cy + 7 * s), (cx - 11 * s, cy - 11 * s))]))
def crown(cx, cy, s):
    return poly([(cx + x * s, cy + y * s) for x, y in ((-10, 6), (-11, -5), (-5, 0), (0, -8), (5, 0), (11, -5), (10, 6))]) | circle(cx - 11 * s, cy - 6 * s, 1.7 * s) | circle(cx, cy - 9 * s, 1.9 * s) | circle(cx + 11 * s, cy - 6 * s, 1.7 * s)
def note(cx, cy, s, f=1): # eighth note, f = -1 mirrors
    return ellipse(cx, cy, 4.4 * s, 3.4 * s, -20 * f) | line([(cx + 3.6 * s * f, cy), (cx + 3.6 * s * f, cy - 18 * s)], 2.2 * s) | tline(bez((cx + 3.6 * s * f, cy - 18 * s), (cx + 9 * s * f, cy - 15 * s), (cx + 10 * s * f, cy - 9 * s)), 3.4 * s, 1.4 * s)
def gear(cx, cy, r, n=8):
    m = circle(cx, cy, r)
    for i in range(n): a = 2 * np.pi * i / n; m |= line([(cx + r * .8 * np.cos(a), cy + r * .8 * np.sin(a)), (cx + r * 1.24 * np.cos(a), cy + r * 1.24 * np.sin(a))], r * .42)
    return m
def gem(cx, cy, s):
    o = [(cx - 6 * s, cy - 7 * s), (cx + 6 * s, cy - 7 * s), (cx + 11 * s, cy - 1 * s), (cx, cy + 12 * s), (cx - 11 * s, cy - 1 * s)]
    f = line([o[4], o[2]], 1) | line([(cx - 6 * s, cy - 7 * s), (cx - 4 * s, cy - s), (cx, cy + 12 * s), (cx + 4 * s, cy - s), (cx + 6 * s, cy - 7 * s)], 1); return poly(o), f
def drop(cx, cy, s): return poly(np.concatenate([bez((cx, cy - 9 * s), (cx + 2 * s, cy - 3 * s), (cx + 6 * s, cy), (cx + 5.5 * s, cy + 4 * s)), arcpts(cx, cy + 3.5 * s, 5.5 * s, 5, 175), bez((cx - 5.5 * s, cy + 4 * s), (cx - 6 * s, cy), (cx - 2 * s, cy - 3 * s), (cx, cy - 9 * s))]))
def cut(front, back, g=1.3): return front | (back & ~grow_m(front, g))
def rays(cx, cy, r0, r1, angs, w=2): return np.any([tline(np.linspace((cx + r0 * np.cos(np.radians(a)), cy + r0 * np.sin(np.radians(a))), (cx + r1 * np.cos(np.radians(a)), cy + r1 * np.sin(np.radians(a))), 6), w, w * .5) for a in angs], 0)
A = 'amber'
def family(): return icon(A, cut(bust(20, 13, 1.15), bust(9.5, 19, .9) | bust(30.5, 19, .9)) & ~heart(20, 25, 3.6))
def brothers():
    w = np.any([line(bez((4, y), (12, y - 5), (20, y)), 2.2) | line(bez((20, y), (28, y + 5), (36, y)), 2.2) for y in (32,)], 0)
    return icon(A, cut(bust(14.5, 13, 1.1), bust(26.5, 11.5, 1.1)) & (GY < 27) | w)
def lesson():
    big = circle(14, 9, 4) | poly([(8.5, 14), (19.5, 14), (19, 35), (15, 35), (14, 26), (13, 35), (9, 35)]); small = circle(28, 19.5, 3.3) | poly([(24, 23.5), (32, 23.5), (31.5, 35), (29, 35), (28, 30), (27, 35), (24.5, 35)])
    return icon(A, big | small | line([(18, 16), (22.5, 24), (25.5, 25.5)], 2.6) | star4(29, 9, 5, .22))
def attendant():
    bell = poly(np.concatenate([[(9, 31)], bez((9, 31), (13, 27), (11, 16), (20, 15)), bez((20, 15), (29, 16), (27, 27), (31, 31))])) | line([(7, 31.5), (33, 31.5)], 2.4) | circle(20, 35, 2.2)
    return icon(A, bell & ~line(bez((15, 27), (15.5, 21), (19, 19)), 1.1) | star4(20, 7.5, 7, .25) | star4(32, 13, 3.4, .25) | star4(8, 13, 3.4, .25))
def lion():
    mane = np.any([poly(rot([(20, 3.5), (25.5, 13), (14.5, 13)], 20, 20, a)) for a in range(0, 360, 30)], 0) | circle(20, 20, 12.5); face = ellipse(20, 21, 8, 9)
    f = circle(16.6, 18.6, 1.3) | circle(23.4, 18.6, 1.3) | poly([(17.6, 22.5), (22.4, 22.5), (20, 25)]) | line([(20, 25), (20, 27)], .9) | line(bez((16.5, 27), (18.5, 29), (20, 27)), .9) | line(bez((23.5, 27), (21.5, 29), (20, 27)), .9)
    return icon(A, mane & ~(grow_m(face, 1) & ~face) & ~f)
def watch():
    e = poly(np.concatenate([bez((3, 21), (12, 8), (28, 8), (37, 21)), bez((37, 21), (28, 33), (12, 33), (3, 21))])); return icon(A, e & ~circle(20, 20.5, 8) | heart(20, 20.5, 5.8) | rays(20, 24, 17.5, 22, (-125, -90, -55), 2.2))
def devotee(): return icon(A, gear(20, 20, 13.2) & ~circle(20, 20, 9.4) | heart(20, 20, 6.4))
def ledger():
    b = rrect(18, 20, 24, 30, 2.5); c = circle(27.5, 27.5, 7.5)
    return icon(A, cut(c & ~ring(27.5, 27.5, 5.2, .9) & ~line([(27.5, 24.5), (27.5, 30.5)], 1.6), b & ~line([(10.5, 5), (10.5, 35)], 1.2) & ~line([(14, 11), (26, 11)], 1.5) & ~line([(14, 15.5), (26, 15.5)], 1.5) & ~line([(14, 20), (20, 20)], 1.5)))
def home(): return icon(A, (poly([(20, 4), (37, 19), (33.5, 22), (20, 10), (6.5, 22), (3, 19)]) | poly([(20, 12.5), (31, 22), (31, 35), (9, 35), (9, 22)])) & ~heart(20, 25.5, 5.8))
def circle_():
    m = ring(20, 20, 14.5, 1.4); d = [(20 + 14.5 * np.cos(np.radians(a)), 20 + 14.5 * np.sin(np.radians(a))) for a in range(-90, 270, 60)]
    for x, y in d: m = cut(circle(x, y, 3), m, 1)
    return icon(A, m | note(17.5, 25.5, .72))
def bear():
    h = circle(20, 21, 12) | circle(9.5, 10.5, 5) | circle(30.5, 10.5, 5); mz = ellipse(20, 25.5, 5.8, 4.6)
    f = circle(15, 18, 1.6) | circle(25, 18, 1.6) | (grow_m(mz, .8) & ~mz) | ellipse(20, 23.8, 2.2, 1.5) | line([(20, 24), (20, 27.5)], .9) | circle(9.5, 10.5, 2.2) | circle(30.5, 10.5, 2.2)
    return icon(A, h & ~f | poly([(20, 35), (12, 31.8), (12, 38.4)]) | poly([(20, 35), (28, 31.8), (28, 38.4)]))
def encore(): return icon(A, note(9.5, 31, .95) & (GX < 18.6) | note(30.5, 31, .95, -1) & (GX > 21.4) | star4(20, 9.5, 6.5, .2) | star4(20, 25, 3.2, .25))
def kunlun():
    m = poly([(3, 35), (13, 17), (17, 22), (22, 9), (37, 35)]); snow = poly([(22, 9), (18.4, 18.2), (21, 16.8), (23, 19.5), (25.3, 16.6), (27, 17.6)])
    return icon(A, m & ~(grow_m(snow, .9) & ~snow) | sword(8, 11, 17, 0, 3) | sword(33, 13, 17, 0, 3) & ~grow_m(m, 1))
def protector(): return icon(A, shield(20, 19.5, 1.15) & ~poly([(17.6, 10), (22.4, 10), (21.3, 22), (18.7, 22)]) & ~circle(20, 26.2, 2.2) | rays(20, 19, 16.5, 20, (-35, -145, 20, 160), 2))
def found(): return icon(A, ring(17, 17, 10.5, 3.2) | heart(17, 17.3, 5.6) | line([(25.5, 25.5), (33.5, 33.5)], 5))
def locket():
    return icon(A, heart(17, 23, 12.5) & ~circle(17, 21.5, 2.6) & ~poly([(17, 21), (19, 28), (15, 28)]) | (ring(17, 11, 6.5, 2.6) & (GY < 12)) | ring(32, 10, 3.4, 2) | line([(32, 13.5), (32, 28)], 2) | line([(32, 27), (35.5, 27)], 2) | line([(32, 23), (35, 23)], 2))
def quills():
    def q(f):
        X = lambda p: np.array([(20 + f * (x - 20), y) for x, y in p]); v = poly(X(np.concatenate([bez((15, 27), (17, 12), (25, 6), (34, 3)), bez((34, 3), (33, 14), (27, 23), (15, 27))]))); return v & ~line(X([(14, 28), (30, 8)]), .9) | line(X([(15.5, 26.5), (8, 36)]), 1.7)
    return icon(A, cut(q(1), q(-1), 1.1))
def jewels(col, f):
    def g():
        a, fa = gem(16 if f > 0 else 24, 22, 1.08); b, fb = gem(30 if f > 0 else 10, 12, .66); back = b & ~fb & ~grow_m(a, 1.2); rim = a & ~fa
        im = icon(A, rim | back | star4(9 if f > 0 else 31, 8, 4.5, .22)); inner = a & ~grow_m(~a, 1.5) & ~fa; return paint(im, down(inner), col, .88)
    return g
def scales():
    def pan(x): return line([(x, 11), (x - 5.5, 24)], 1.1) | line([(x, 11), (x + 5.5, 24)], 1.1) | (ellipse(x, 24, 7, 5.5) & (GY > 24))
    return icon(A, line([(20, 7), (20, 33)], 2.6) | line([(8, 11), (32, 11)], 2.4) | circle(20, 7, 2.6) | line([(12.5, 34), (27.5, 34)], 3) | pan(9.5) | pan(30.5))
def hound():
    h = poly([(9, 15), (14, 19), (20, 18), (26, 19), (31, 15), (30.5, 25), (25, 31), (22, 36.5), (18, 36.5), (15, 31), (9.5, 25)]); f = poly([(13, 23), (17.5, 25.5), (14, 26)]) | poly([(27, 23), (22.5, 25.5), (26, 26)]) | ellipse(20, 34, 2, 1.4)
    return icon(A, h & ~f | crown(20, 10, .78))
def teacher():
    b = poly(np.concatenate([bez((4, 25), (11, 22), (17, 24), (20, 27)), bez((20, 27), (23, 24), (29, 22), (36, 25)), [(36, 35)], bez((36, 35), (29, 32), (23, 34), (20, 37)), bez((20, 37), (17, 34), (11, 32), (4, 35))])) & ~line([(20, 27), (20, 37)], 1.2)
    return icon(A, cut(b, cut(sword(19, 14, 27, 35, 3.4), sword(21, 14, 27, -35, 3.4), .9), 1.2))
def giant():
    f = ellipse(19, 26, 7.2, 10, 8) | ellipse(21.5, 17, 8.6, 6.5, 10); t = circle(12.5, 8.2, 3.6) | circle(19.3, 6, 2.6) | circle(24.8, 6.6, 2.3) | circle(29.4, 8.8, 2) | circle(32.6, 12.2, 1.7)
    ar = line([(3.5, 34), (33, 25)], 2.2) | poly([(37.5, 23.5), (30.2, 21.8), (32.6, 29.2)]) | line([(3.5, 34), (3, 30)], 1.6) | line([(3.5, 34), (6.5, 37)], 1.6)
    return icon(A, cut(ar, f | t, 1.3))
DESIGNS = [('Ribeira Family', family), ('Brothers of Ribeira', brothers), ("Father's Lesson", lesson), ("Aurora's Attendant", attendant), ('White-Maned Squire', lion), ("Mother's Watch", watch), ("Orchel's Devotee", devotee),
           ("Right Hand's Ledger", ledger), ('Adoptive Father', home), ("Leda's Circle", circle_), ("Leda's Guardian Bear", bear), ("Rival's Encore", encore), ("Kunlun's Guardians", kunlun), ('Self-Proclaimed Protector', protector),
           ('Found at Last', found), ('Mistress and Devotee', locket), ('Master and Rival', quills), ('Twin Jewels: Crimson', jewels((196, 30, 48), 1)), ('Twin Jewels: Emerald', jewels((24, 138, 84), -1)), ('Fellow Mediators', scales),
           ('King and Hound', hound), ('Same Teacher', teacher), ('Giant Hunters', giant)]
def preview(D, path, per=8, scale=3):
    import bc7view
    C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(44 * ((len(D) + per - 1) // per))]
    for i, (n, f) in enumerate(D):
        im = np.clip(np.round(f()), 0, 255); r, c = divmod(i, per); assert im.shape == (40, 40, 4)
        for y in range(40):
            for x in range(40): al = im[y, x, 3] / 255; C[r * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
    bc7view.png(path, C, scale)
if __name__ == '__main__': preview(DESIGNS, sys.argv[1])
