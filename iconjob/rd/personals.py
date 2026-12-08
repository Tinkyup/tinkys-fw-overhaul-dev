"""Personal-ability display rows, part 2: the other borrowed icons (same request as bonds.py). One symbol each on a background of the set in bonds.BG."""
import sys; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
from bonds import *
L = line; P = poly
def mir(m): return m[:, ::-1]
def skull(cx, cy, s): return (ellipse(cx, cy, 9 * s, 8.4 * s) | rrect(cx, cy + 8 * s, 10 * s, 7 * s, 1.5 * s)) & ~circle(cx - 3.6 * s, cy + 1 * s, 2.4 * s) & ~circle(cx + 3.6 * s, cy + 1 * s, 2.4 * s) & ~P([(cx, cy + 3.6 * s), (cx + 1.5 * s, cy + 6.4 * s), (cx - 1.5 * s, cy + 6.4 * s)]) & ~L([(cx - 1.8 * s, cy + 8.6 * s), (cx - 1.8 * s, cy + 12 * s)], .9 * s) & ~L([(cx + 1.8 * s, cy + 8.6 * s), (cx + 1.8 * s, cy + 12 * s)], .9 * s)
def flame(cx, cy, s): return P(np.array(np.concatenate([bez((0, 10), (-9, 9), (-8, 0), (-3, -4)), bez((-3, -4), (-2.5, 0), (-1, 0), (0, -2)), bez((0, -2), (1, -6), (-1, -9), (2, -13)), bez((2, -13), (3, -7), (9, -3), (7, 4)), bez((7, 4), (6, 9), (3, 10), (0, 10))])) * s + (cx, cy))
def arcarrow(cx, cy, r, a0, a1, w=2.8, h=5): # arc with an arrow head at a1
    e = np.radians(a1); sg = 1 if a1 > a0 else -1; p = np.array([cx + r * np.cos(e), cy + r * np.sin(e)]); t = np.array([-np.sin(e), np.cos(e)]) * sg; n = np.array([np.cos(e), np.sin(e)])
    return L(arcpts(cx, cy, r, a0, a1), w) | P([p + t * h, p + n * h * .85, p - n * h * .85])
def wave(y, w=2.2): return L(bez((4, y), (12, y - 5), (20, y)), w) | L(bez((20, y), (28, y + 5), (36, y)), w)
def bolt(): return P([(23, 3), (9, 22), (18, 22), (15, 37), (31, 16), (21.5, 16), (27, 3)])
def hells_eye():
    e = P(np.concatenate([bez((3, 26), (12, 15), (28, 15), (37, 26)), bez((37, 26), (28, 37), (12, 37), (3, 26))])); return e & ~circle(20, 26, 7) | ellipse(20, 26, 1.7, 5.4) | flame(20, 8.5, .62) | flame(10, 12, .42) | flame(30, 12, .42)
def withdraw(): return P([(8, 5), (22, 10), (8, 15.5)]) | L([(8, 4), (8, 22)], 2.2) | L(np.concatenate([[(17, 21)], [(26, 21)], arcpts(26, 27.5, 6.5, -90, 90), [(12, 34)]]), 3) | P([(5, 34), (13.5, 28), (13.5, 40)]) & (GY < 39.5)
def axe():
    R = lambda p: rot(p, 18, 20, 35); bl = P(R(np.concatenate([[(18, 8), (24, 7)], bez((24, 7), (30, 5), (32, 2)), bez((32, 2), (37, 13), (32, 24)), bez((32, 24), (30, 20), (24, 18)), [(18, 17)]])))
    return cut(drop(33, 33, .6), bl | L(R([(18, 4), (18, 37)]), 3), 1.2)
def jester():
    h = P(np.concatenate([[(9, 27)], bez((9, 27), (10, 15), (5, 12), (4, 20)), bez((4, 20), (3, 5), (15, 5), (17, 14)), bez((17, 14), (18, 6), (19, 5), (20, 4)), bez((20, 4), (21, 5), (22, 6), (23, 14)), bez((23, 14), (25, 5), (37, 5), (36, 20)), bez((36, 20), (35, 12), (30, 15), (31, 27))]))
    return h & ~L([(16, 14), (17, 27)], .9) & ~L([(24, 14), (23, 27)], .9) | circle(4.5, 22, 2.5) | circle(35.5, 22, 2.5) | circle(20, 4, 2.4) | rrect(20, 31.5, 25, 5, 1.5)
def review(): return rrect(18, 20, 24, 31, 2) & ~L([(10, 10), (26, 10)], 1.4) & ~L([(10, 14), (22, 14)], 1.4) & ~L([(12, 19), (24, 31)], 3) & ~L([(24, 19), (12, 31)], 3) | star4(34.5, 8, 4, .25)
def bane():
    h = P([(20, 37), (13, 30), (10, 19), (14, 13), (26, 13), (30, 19), (27, 30)]) | tline(bez((12, 17), (4, 14), (5, 4)), 5, 1) | tline(bez((28, 17), (36, 14), (35, 4)), 5, 1)
    return cut(sword(20, 15, 28, 180, 3.2), h & ~P([(13, 20), (18, 23.5), (14, 24.5)]) & ~P([(27, 20), (22, 23.5), (26, 24.5)]), 1.1)
def scalpel():
    R = lambda p: rot(p, 20, 17, 45); s = P(R(np.concatenate([[(18, 12)], bez((18, 12), (18, 5), (20, 0), (22.5, -3)), [(22.5, 12)]]))) | P(R([(17.6, 13.4), (22.8, 13.4), (22.2, 36), (18.2, 36)]))
    c = L(bez((8, 27), (18, 37), (34, 33)), 1.6) | np.any([L([(x - 1, y - 3), (x + 1, y + 3)], 1.4) for x, y in ((13, 31), (20, 33.8), (27, 34))], 0) ; return cut(c, s, 1)
def harpoon(): return L(rot([(20, 1), (20, 40)], 20, 17, 45), 2.4) & (GY < 27) | P(rot([(20, -3), (25.5, 8), (21.6, 6.4), (18.4, 6.4), (14.5, 8)], 20, 17, 45)) | wave(30) | wave(35.5)
def core():
    h = P([(20 + 10 * np.cos(np.radians(a)), 20 + 10 * np.sin(np.radians(a))) for a in range(-90, 270, 60)]); f = np.any([L([(20, 20), (20 + 10 * np.cos(np.radians(a)), 20 + 10 * np.sin(np.radians(a)))], 1) for a in (-30, 90, 210)], 0); return h & ~f | rays(20, 20, 13, 19, range(-90, 270, 45), 2.6)
def worry(): return bust(20, 19, 1.25) & (GY < 37) | L([(8, 17), (5, 14), (8, 11), (5, 8)], 1.8) | L([(32, 17), (35, 14), (32, 11), (35, 8)], 1.8) | rays(20, 18, 9, 15, (-115, -90, -65), 2)
def church():
    w = np.any([tline(bez((11, 26 - 5 * i), (6, 24 - 6 * i), (2 + i, 14 - 4 * i)), 3.4, 1.4) for i in range(3)], 0); s = shield(20, 21, .95); return cut(s & ~L([(20, 13), (20, 30)], 2.4) & ~L([(14.5, 18.5), (25.5, 18.5)], 2.4), w | mir(w), 1)
def scythe(): return L([(12, 37), (25, 5)], 2.6) | P(np.concatenate([bez((26, 4), (14, 1), (5, 9), (3, 20)), bez((3, 20), (9, 12), (16, 10), (23.5, 11))])) | L([(15, 23), (21, 25)], 2.2) | star4(31, 27, 5, .22)
def queen():
    c = P([(11, 25), (7, 11), (13.5, 17), (15, 7), (20, 16), (25, 7), (26.5, 17), (33, 11), (29, 25)]); return c | circle(7, 9.5, 2) | circle(15, 5.5, 2) | circle(25, 5.5, 2) | circle(33, 9.5, 2) | rrect(20, 28.6, 17, 3.4, 1) | rrect(20, 34, 24, 5, 1.2)
def pawn(cx, cy, s): return circle(cx, cy - 8 * s, 4.6 * s) | L([(cx - 4.5 * s, cy - 2.6 * s), (cx + 4.5 * s, cy - 2.6 * s)], 2.2 * s) | P([(cx - 2.6 * s, cy - 2 * s), (cx + 2.6 * s, cy - 2 * s), (cx + 5.6 * s, cy + 8 * s), (cx - 5.6 * s, cy + 8 * s)]) | rrect(cx, cy + 9.8 * s, 15 * s, 4 * s, 1.2 * s)
def counterplot(): return pawn(20, 20, .85) | arcarrow(20, 20, 15.5, 140, 245, 2.6, 5) | arcarrow(20, 20, 15.5, -40, 65, 2.6, 5)
def wall():
    m = np.zeros(GX.shape, bool)
    for r, y in enumerate((9, 16.5, 24, 31.5)):
        for x in range(-6 if r % 2 else 0, 44, 12): m |= rrect(x + 4, y, 10.6, 6.1, .8)
    return cut(shield(20, 20, .82) & ~shield(20, 20, .56) | shield(20, 20, .36), m & (abs(GX - 20) < 17), 1.6)
def medal(): return P([(11, 3), (18, 3), (22, 15), (16, 17)]) | P([(29, 3), (22, 3), (18, 15), (24, 17)]) | circle(20, 25.5, 11) & ~star5(20, 25.5, 7.6, .42)
def discipline():
    sp = lambda a: L(rot([(20, 4), (20, 38)], 20, 20, a), 2) | P(rot([(20, -2), (23.6, 5.5), (20, 8), (16.4, 5.5)], 20, 20, a)); s = ellipse(20, 21, 8.5, 12); return cut(s & ~(ellipse(20, 21, 6.2, 9.6) & ~ellipse(20, 21, 5, 8.2)) & ~L([(20, 13), (20, 29)], 1.2), sp(42) | sp(-42))
def deathmatch(): return cut(skull(20, 15.5, 1.05), sword(20, 21, 40, 135, 3.2) | sword(20, 21, 40, -135, 3.2), 1.2)
def mark(): return np.any([ring(20 + 6 * np.cos(np.radians(a)), 20 + 6 * np.sin(np.radians(a)), 8.2, 2) for a in (-90, 30, 150)], 0) | circle(20, 20, 2.2) | rays(20, 20, 17, 20.5, (-30, 90, 210), 2)
def lyre():
    s = L(bez((14, 31), (3, 22), (12, 14), (7, 5)), 3.2); return s | mir(s) | L([(8.5, 10), (31.5, 10)], 2.4) | rrect(20, 32.5, 15, 5, 2) | np.any([L([(x, 10), (x, 31)], .8) for x in (13.6, 16.2, 18.7, 21.3, 23.8, 26.4)], 0)
def pinwheel(): return np.any([P(rot(np.concatenate([[(20, 20)], bez((20, 20), (10, 12), (16, 3), (24, 3)), bez((24, 3), (21, 8), (24, 14), (20, 20))]), 20, 20, a)) for a in (0, 90, 180, 270)], 0) & ~ring(20, 20, 3, 1.2)
def flask():
    f = P([(16, 5), (24, 5), (24, 15), (33, 33), (30, 36.5), (10, 36.5), (7, 33), (16, 15)]) | L([(14, 5), (26, 5)], 2.8); return f & ~(skull(20, 25, .62) | L([(17.5, 11), (22.5, 11)], 1)) | circle(30, 10, 2) | circle(33.5, 16, 1.4)
def surge(): return cut(bolt(), ring(20, 20, 14.5, 2.2), 1.6)
def windfire(): return ring(20, 23, 9.5, 3.2) | np.any([L([(20, 23), (20 + 9 * np.cos(np.radians(a)), 23 + 9 * np.sin(np.radians(a)))], 1.6) for a in range(0, 360, 60)], 0) | circle(20, 23, 2.6) | np.any([P(rot(np.concatenate([bez((15.5, 12.5), (15, 7), (19, 6), (25, 3)), bez((25, 3), (23, 7), (25, 9), (23.5, 12.3))]), 20, 23, a)) for a in (-100, -50, 0, 50, 100)], 0)
def umbrella(): return P(np.concatenate([arcpts(20, 19, 16, 180, 360), bez((36, 19), (33, 15.5), (28, 19)), bez((28, 19), (24, 15.5), (20, 19)), bez((20, 19), (16, 15.5), (12, 19)), bez((12, 19), (7, 15.5), (4, 19))])) | L([(20, 2), (20, 35)], 1.8) | bust(12, 25.5, .78) & (GY < 36) | bust(28, 27, .68) & (GY < 36)
def tumble(): return circle(20, 27.5, 3.4) | L([(20, 23), (20, 15)], 4.6) | L([(18.5, 22), (12.5, 28), (13, 35)], 2.6) | L([(21.5, 22), (27.5, 28), (27, 35)], 2.6) | L([(19.5, 15), (12, 9), (4, 11)], 3) | L([(20.5, 15), (28, 9), (36, 6)], 3) | L([(8, 36.5), (32, 36.5)], 1.6)
def sol(): return cut(L([(20, 10), (20, 39)], 2.4) | P([(20, 1), (24.4, 11), (20, 14), (15.6, 11)]), circle(20, 19, 8) | rays(20, 19, 10.5, 17.5, [a for a in range(0, 360, 30) if a not in (90, 270)], 3), 1.3)
def two_hearts(): return cut(heart(15, 17, 10), heart(26, 25, 10), 1.6)
def leaf():
    l = np.any([ellipse(20, 9, 5, 5.6), ellipse(13, 15, 5.6, 4.4, 30), ellipse(27, 15, 5.6, 4.4, -30), ellipse(11.5, 23, 6, 4.4, 20), ellipse(28.5, 23, 6, 4.4, -20), ellipse(20, 20, 6.5, 11)], 0); return l & ~L([(20, 9), (20, 31)], 1.1) & ~L([(13, 13), (20, 19)], .9) & ~L([(27, 13), (20, 19)], .9) & ~L([(12, 22), (20, 26)], .9) & ~L([(28, 22), (20, 26)], .9) | L([(20, 30), (20, 37)], 2.2)
def clock(): return ring(20, 20, 14.5, 2.8) | L([(20, 20), (20, 10.5)], 2.4) | L([(20, 20), (27, 24)], 2.4) | circle(20, 20, 2.2) | np.any([circle(20 + 10.8 * np.cos(np.radians(a)), 20 + 10.8 * np.sin(np.radians(a)), 1) for a in (0, 90, 180)], 0)
def veil():
    f = ellipse(20, 17, 9.5, 11); h = tline(bez((13, 9), (7, 8), (8, 1.5)), 4, 1); v = P(np.concatenate([[(8, 20), (32, 20)], bez((32, 20), (31, 30), (35, 37)), bez((35, 37), (20, 33), (5, 37)), bez((5, 37), (9, 30), (8, 20))]))
    return cut(v & ~L([(14, 23), (12, 35)], 1) & ~L([(20, 23), (20, 35)], 1) & ~L([(26, 23), (28, 35)], 1), f & ~P([(12.5, 14), (18, 16.5), (13.5, 17.2)]) & ~P([(27.5, 14), (22, 16.5), (26.5, 17.2)]), 1) | h | mir(h)
def encore2(): return ellipse(13, 27, 4, 3.1, -20) | ellipse(26, 25, 4, 3.1, -20) | L([(16.3, 27), (16.3, 11)], 2) | L([(29.3, 25), (29.3, 9)], 2) | P([(15.3, 10), (30.3, 7.6), (30.3, 12.4), (15.3, 14.8)]) | arcarrow(20, 20, 17, 130, 25, 2, 4.4)
def wheat(): return np.any([L(rot([(20, 37), (20, 12)], 20, 33, a), 1.6) | ellipse(*rot([(20, 5)], 20, 33, a)[0], 2, 3.6, a) | np.any([ellipse(*rot([(20 + s * 3, 10 + 5 * i)], 20, 33, a)[0], 1.7, 3.2, a + 28 * s) for i in range(3) for s in (-1, 1)], 0) for a in (-32, 0, 32)], 0) & ~L([(13, 29.5), (27, 29.5)], 1) | L([(15, 32), (25, 32)], 3)
def mars(): return ring(16, 24, 9.8, 3.6) | L([(23, 17), (32, 8)], 3.6) | P([(36, 4), (34.8, 16), (24, 5.2)]) | star4(16, 24, 5.5, .28)
def arcane():
    q = [[(20 + 14.5 * np.cos(np.radians(a + o)), 20 + 14.5 * np.sin(np.radians(a + o))) for a in range(0, 361, 90)] for o in (0, 45)]; return ring(20, 20, 16, 1.8) | L(q[0], 1.7) | L(q[1], 1.7) | star4(20, 20, 7, .25)
def forge():
    R = lambda p: rot(p, 20, 20, -40); return P(R([(10, 6), (27, 6), (31, 10), (31, 14), (10, 14)])) | L(R([(19, 13), (19, 37)]), 3.4) | rays(8, 29, 3, 8.5, (90, 150, 210, 30, -30, 270), 2)
def guiding(): return star4(20, 15, 14, .2) | P(rot([(20 + (7 if i % 2 == 0 else 2.8) * np.cos(np.pi / 4 * i + np.pi / 4), 15 + (7 if i % 2 == 0 else 2.8) * np.sin(np.pi / 4 * i + np.pi / 4)) for i in range(8)], 20, 15, 0)) | np.any([circle(x, y, r) for x, y, r in ((31, 29, 1.2), (25, 32, 1.5), (17.5, 33, 1.8), (9, 35, 2.2))], 0)
def unkillable(): return cut(sword(20, 20, 41, 215, 3), heart(20, 20, 13), 1.2)
def beads(): return np.any([circle(20 + 12 * np.cos(a), 16 + 12 * np.sin(a), 2.5) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False) + np.pi / 2], 0) | circle(20, 28.5, 3.8) | L([(20, 31), (17, 38)], 1.6) | L([(20, 31), (20, 38.5)], 1.6) | L([(20, 31), (23, 38)], 1.6) | star4(20, 15.5, 5.5, .25)
def windmill():
    b = P([(15.5, 17), (24.5, 17), (28, 37), (12, 37)]); v = np.any([P(rot([(20.8, 14), (25.2, 14), (25.2, -1), (20.8, -1)], 20, 16, a)) | L(rot([(20, 16), (20, -1)], 20, 16, a), 1.4) for a in (45, 135, 225, 315)], 0); return cut(v | circle(20, 16, 2.4), b & ~rrect(20, 34, 5, 7, 2), 1.1)
def sceptre(): return L(rot([(20, 14), (20, 38)], 20, 20, 0), 3) | L([(16, 17.5), (24, 17.5)], 2.6) | circle(20, 10, 5.2) & ~L([(15, 10), (25, 10)], 1.1) | L([(20, 2), (20, 5)], 2) | circle(20, 37, 2.4) | rays(20, 10, 9, 16, (0, 180, 35, 145, -40, -140), 2.4)
def crowd(): return cut(bust(20, 22, 1), bust(8.5, 25, .85) | bust(31.5, 25, .85)) & (GY < 36) | star5(20, 9, 7, .42) | L([(4, 18), (2.5, 9)], 2) | L([(10.5, 17), (10, 9)], 2) | L([(36, 18), (37.5, 9)], 2) | L([(29.5, 17), (30, 9)], 2)
def bowl(): return (ellipse(20, 22, 15, 13) & (GY > 22)) | L([(4, 21), (36, 21)], 2.6) | rrect(20, 35, 12, 3, 1) | np.any([L(np.concatenate([bez((x, 17), (x - 4, 13), (x, 10)), bez((x, 10), (x + 4, 7), (x, 3))]), 2) for x in (12, 20, 28)], 0)
def podium(): return rrect(20, 28, 10, 17, .6) & ~L([(20, 24), (20, 32)], 2) | rrect(9, 31, 10, 11, .6) | rrect(31, 32.5, 10, 8, .6) | star5(20, 10.5, 8, .42)
def ornius():
    b = ellipse(17, 20, 9.5, 6.5, -12) | tline(bez((23, 17), (30, 16), (27, 7)), 4, 2.6) | circle(28, 6.5, 2.9) | P([(30, 5), (36, 7.4), (30, 8.6)]) | L([(16, 25), (19, 30), (15, 36.5), (19, 36.5)], 1.9) | L([(20, 25), (25, 29), (25, 36.5), (29, 36.5)], 1.9) | tline(bez((10, 18), (6, 15), (3, 18)), 4.5, 1.4) | tline(bez((10, 21), (6, 20), (3, 23)), 4, 1.4)
    return b & ~L(bez((12, 19), (17, 24), (23, 19)), 1)
def talon(): return np.any([tline(bez((20, 13), (20 + d * 1.3, 15), (20 + d, 34 - abs(d) * .2)), 6, .8) for d in (-14, 0, 14)], 0) | L([(20, 2), (20, 13)], 6) & ~L([(16, 5.5), (24, 5.5)], 1) & ~L([(16, 9.5), (24, 9.5)], 1) | drop(12.5, 33, .4) | drop(27.5, 33, .4)
def crosshair(): return ring(20, 20, 11, 2.6) | np.any([L([(20 + 8 * np.cos(a), 20 + 8 * np.sin(a)), (20 + 17.5 * np.cos(a), 20 + 17.5 * np.sin(a))], 2.6) for a in np.arange(4) * np.pi / 2], 0) | P([(20, 14.5), (25, 21), (22, 21), (22, 25.5), (18, 25.5), (18, 21), (15, 21)])
def chariot(): return cut(ring(15, 27, 8, 2.6) | np.any([L([(15, 27), (15 + 7.5 * np.cos(a), 27 + 7.5 * np.sin(a))], 1.5) for a in np.arange(8) * np.pi / 4], 0), P(np.concatenate([[(5, 22), (5, 13)], bez((5, 13), (12, 17), (18, 16), (24, 6)), bez((24, 6), (28, 12), (26, 20), (24, 24))])), 1.1) | L([(23, 24), (37, 20)], 2.2) | L([(27, 12), (36, 8)], 1.6) | L([(28, 16), (37, 13)], 1.6)
def cursedbow():
    R = lambda p: rot(p, 20, 20, 0); return L(bez((11, 3), (33, 8), (33, 32), (11, 37)), 3.2) | L([(11, 3), (11, 37)], 1.1) | skull(19, 17, .72)
def palm():
    f = np.any([tline(bez((20, 13), (20 + dx * .5, 13 - u), (20 + dx, 13 + dy)), 4.4, 1) for dx, dy, u in ((-15, 4, 12), (15, 4, 12), (-11, 12, 3), (11, 12, 3), (-7, -9, 8), (7, -9, 8))], 0); return f | tline(bez((20, 13), (23, 23), (19, 35)), 3, 4.6) | ellipse(20, 36, 11, 2.2) | circle(17.6, 16, 1.9) | circle(22.6, 16, 1.9)
def winghoof():
    s = L(np.concatenate([[(13.5, 35)], bez((13.5, 35), (7, 12), (20, 11)), bez((20, 11), (33, 12), (26.5, 35))]), 4.4) & ~np.any([circle(x, y, .9) for x, y in ((12, 26), (12.6, 19), (28, 26), (27.4, 19), (20, 11.4))], 0); w = np.any([tline(bez((11, 16 + 3.6 * i), (5, 13 + 4 * i), (1.5 + i * 1.3, 5 + 6 * i)), 3, 1.2) for i in range(3)], 0); return cut(s, w | mir(w), 1)
def tomb(): return (P([(10, 36), (10, 17), (30, 17), (30, 36)]) | circle(20, 17, 10)) & ~L([(23, 6), (19, 14), (24, 20), (18, 27), (21, 36)], 1.6) | L([(5, 36), (35, 36)], 2.4) | rays(20, 17, 13, 18, (-150, -90, -30), 2.2)
def scarab():
    l = np.any([L([(12, 17 + 6 * i), (6, 14 + 7 * i), (4.5, 18 + 8 * i)], 1.9) for i in range(3)], 0) & (GX < 12); return ellipse(20, 24, 9, 11.5) & ~L([(20, 17), (20, 36)], 1.1) & ~L(bez((10, 18.6), (20, 14.6), (30, 18.6)), 1.2) | ellipse(20, 11, 5, 3.2) | l | mir(l) | circle(20, 4, 3)
def speech(): return (rrect(20, 16.5, 32, 22, 6) | P([(10, 25), (20, 26), (9, 36)])) & ~P([(18, 9), (22, 9), (21.2, 17.5), (18.8, 17.5)]) & ~circle(20, 21.5, 1.9)
def retreat(): return arcarrow(21, 16, 10, 80, -150, 3.2, 6) | np.any([ring(x, 33, 3.3, 2) & ~P([(x - 1.6, 33), (x + 1.6, 33), (x + 2, 38), (x - 2, 38)]) for x in (9, 20, 31)], 0)
def tag(): return P(rot([(12, 13), (20, 4), (28, 13), (28, 37), (12, 37)], 20, 20, 35)) & ~circle(*rot([(20, 11.5)], 20, 20, 35)[0], 2.2) & ~L(rot([(16.5, 20), (23.5, 20)], 20, 20, 35), 1.8) & ~L(rot([(16.5, 25), (23.5, 25)], 20, 20, 35), 1.8) & ~L(rot([(16.5, 30), (23.5, 30)], 20, 20, 35), 1.8) | L(bez(rot([(20, 11)], 20, 20, 35)[0], (33, 3), (37, 12)), 1.4)
def warfan(): return (ellipse(15, 14, 10, 11.5) | ellipse(25, 14, 10, 11.5)) & ~L([(20, 3), (20, 26)], 1.4) & ~circle(20, 14, 5.4) | circle(20, 14, 3.6) | L([(20, 23), (20, 35)], 3) | circle(20, 36, 2.2)
def coil():
    b = L([(20, 3), (20, 38)], 3); s = np.any([L(bez((10, y + 4), (19, y + 5), (30, y - 2)), 4.2) for y in (14, 22, 30)], 0) | tline(bez((10, 18), (6, 12), (15, 8.5)), 4, 4.4) | ellipse(17, 8, 4.6, 3.1, -15) | tline(bez((30, 28), (36, 30), (34, 36)), 4, 1); return cut(s, b, 1) & ~circle(17.4, 7.4, .9)
def cleaver():
    R = lambda p: rot(p, 20, 20, 50); return P(R([(13, -1), (29, -1), (29, 21), (13, 21)])) & ~circle(*R([(16.8, 3)])[0], 1.7) & ~L(R([(16, 8), (16, 21)]), .9) | L(R([(26.4, 21), (26.4, 38)]), 4.4) | drop(31, 32, .6)
def firstblood(): return drop(20, 20, 1.75) & ~(L([(17.3, 21), (20.7, 18), (20.7, 31)], 2.4) | L([(16.8, 31.2), (24.4, 31.2)], 2))
def fish(): return P(np.concatenate([bez((5, 20), (12, 9), (23, 10), (29, 19)), [(36, 11), (34.5, 20), (36, 29), (29, 21)], bez((29, 21), (23, 30), (12, 31), (5, 20))])) & ~circle(11.5, 18, 1.5) & ~L(bez((16.5, 13), (19, 20), (16.5, 27)), 1.1) | drop(10, 34, .4) | drop(22, 35, .4) | drop(16, 5, .4) | drop(28, 7, .4)
def scent(): return drop(11, 22, 1.25) | np.any([L(np.concatenate([bez((21, y), (24, y - 4), (27.5, y)), bez((27.5, y), (31, y + 4), (35, y))]), 2.3) for y in (12, 20, 28)], 0)
def twoface():
    f = P(np.concatenate([bez((7, 7), (20, 3), (33, 7)), bez((33, 7), (35, 27), (20, 37)), bez((20, 37), (5, 27), (7, 7))])); left = f & (GX < 19.4) & ~ellipse(13.4, 16, 3, 2.1, 15) & ~L(bez((12, 25), (15, 29.5), (20, 30)), 1.7); r = f & (GX > 20.6); return left | r & ~(grow_m(~f | (GX < 20.6), 1.5) == False) | ellipse(26.6, 16, 3, 2.1, -15) & r | L(bez((21.5, 27), (25, 25), (28, 29)), 1.7)
def pinpoint():   # Diego's Pinpoint Arrow (2026-12-08)
    Q = lambda p: rot(p, 20, 20, 45); a = L(Q([(20, 8), (20, 39)]), 2.4) | P(Q([(20, -4), (25.4, 8.6), (20, 6), (14.6, 8.6)])) | np.any([L(Q([(20, y), (20 + d * 4.6, y + 4.6)]), 2) for y in (31, 35.4) for d in (-1, 1)], 0)
    return cut(a, ring(20, 20, 13.5, 2.8) | ring(20, 20, 6.6, 2.4), 1.4)
DESIGNS = [(n, (lambda b, f: lambda: icon(b, f()))(b, f)) for n, b, f in [
 ("Hell's-Eye", 'navy', hells_eye), ('Strategic Withdrawal', 'blue', withdraw), ('Bloodaxe Reign', 'magenta', axe), ("Jester's Encore", 'indigo', jester), ('Scathing Review', 'red', review), ("Tyrant's Bane", 'magenta', bane), ('Vivisection', 'dteal', scalpel), ("Sea-Tyrant's Reach", 'aqua', harpoon),
 ('Maiden of Divinium', 'green', core), ("Worrier's Instinct", 'brown', worry), ('Shield of the Church', 'azure', church), ("Death's Beckoning", 'dteal', scythe), ('Unbowed Queen', 'red', queen), ('Counterplot', 'brown', counterplot), ('Unparalleled Barrier', 'navy', wall), ('Folk Hero', 'olive', medal),
 ('Senghor Discipline', 'olive', discipline), ('Fight to the Death', 'bone', deathmatch), ("Jurah's Mark", 'green', mark), ('Six-String Serenade', 'red', lyre), ('Capricious Muse', 'aqua', pinwheel), ('Toxicology', 'green', flask), ('Meridian Surge', 'azure', surge), ('Wind-Fire Wheels', 'red', windfire),
 ('Sisterly Shelter', 'blue', umbrella), ("Acrobat's Tumble", 'streak', tumble), ('Sol', 'olive', sol), ('Two Hearts', 'magenta', two_hearts), ('Sage of the Forests', 'green', leaf), ('Time Weave', 'indigo', clock), ("Raksha's Veil", 'brown', veil), ('Improvised Encore', 'magenta', encore2),
 ('Abundance', 'olive', wheat), ('Bringer of War', 'red', mars), ('Arcane Sovereignty', 'indigo', arcane), ('Divine Forge', 'teal', forge), ('Guiding Star', 'navy', guiding), ('Unkillable', 'brown', unkillable), ('Drunken Sermon', 'teal', beads), ('Tilt at Giants', 'blue', windmill),
 ("Unifier's Majesty", 'bone', sceptre), ('Crowd-Pleaser', 'olive', crowd), ('Second Helping', 'green', bowl), ('Name for Herself', 'dteal', podium), ('Ornius Companion', 'olive', ornius), ('Prey on the Weak', 'magenta', talon), ('Rival Hunter', 'blue', crosshair), ("Centurion's Chariot", 'streak', chariot),
 ("Ugo's Curse", 'teal', cursedbow), ('Palma Stand', 'teal', palm), ("Bucephalus's Bond", 'azure', winghoof), ("Apostate's Insight", 'dteal', tomb), ('Queen Regnant', 'bone', scarab), ('Last Word', 'indigo', speech), ("Raider's Retreat", 'streak', retreat), ('Hard Sell', 'teal', tag),
 ('Grand Fan Discipline', 'red', warfan), ('Python Coil', 'green', coil), ('Cull the Weak', 'brown', cleaver), ('First Blood', 'red', firstblood), ('Slippery', 'aqua', fish), ('Blood Scent', 'magenta', scent), ('Turncoat', 'bone', twoface), ('Pinpoint Arrow', 'azure', pinpoint)]]
if __name__ == '__main__': preview(DESIGNS, sys.argv[1])
