"""Owner 2026-12-09: "all icons you designed are a bit too cartoonish, can you redesign them to fit the existing icons' theme" + a custom
icon for Halvin's Juggler. Style layer on top of the existing toolkit (same backgrounds, frames and vector drawer), taken from the
vanilla skill icons (rd/vansheet.py sheets):
- subject large, often cut off by the frame, drawn as a figure / object at an angle rather than a centred flat pictogram;
- the cream is shaded: lit from the top left, darker toward the bottom right and at the edges, plus explicit shadow parts in a
  cream mixed with the background colour (the vanilla hands, arms and beasts have this second tone);
- a faded echo of the subject (or a related shape) behind it, 20-30 % cream (vanilla: the ghost heart / beast behind the head);
- tapered motion streaks and bursts with a soft light bloom behind the subject; no outlines.
vicon(bg, main, shade=None, ghost=None, streaks=None, cut=None): masks in the supersampled space of redesign.py."""
import sys; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
from personals import *
import numpy as np
def blur(c, r): return glow(c, r) if r > 0 else c
def bgcol(name):
    b = bg(name); m = b[..., 3] > 200; return b[..., :3][m].mean(0)
def vicon(b, main, shade=None, ghost=None, streaks=None, light=(-1, -1), bloom=.45, deep=None):
    im = bg(b); base = bgcol(b); cream = np.array(CREAM, float)
    lit = np.array(cream) * .9 + 255 * .1
    if streaks is not None:   # streaks fade toward their thin end already (tline); add a soft blur so they read as light
        s = down(streaks); im = paint(im, blur(s, .6) * .55 + s * .35, lit)
    if ghost is not None:
        g = down(ghost); im = paint(im, blur(g, .6), cream, .17)
    m = down(main)
    im = paint(im, np.clip(blur(m, 2.2) * 1.2, 0, 1), lit, bloom * .3)       # light bloom behind the subject
    yy, xx = np.mgrid[0:N, 0:N] + .5; L = np.array(light, float); L /= np.hypot(*L)
    grad = ((xx - 20) * L[0] + (yy - 20) * L[1]) / 28                         # +1 toward the light
    edge = np.clip(blur(m, 1.1), 0, 1)                                        # inner edge darkening
    tone = np.clip(.97 + .05 * grad, .9, 1.02)
    col = cream[None, None, :] * tone[..., None] + base[None, None, :] * (1 - tone[..., None])
    col = np.clip(col, 0, 255)
    c = np.clip(m, 0, 1)[..., None]; im[..., :3] = im[..., :3] * (1 - c) + col * c
    if shade is not None:   # second tone: cream mixed with the background colour
        sh = down(shade & main); im = paint(im, sh, cream * .74 + base * .26)
    if deep is not None:    # third tone for the darkest folds
        dp = down(deep & main); im = paint(im, dp, cream * .45 + base * .55)
    return im
def half(m, a, b, side=1):   # part of mask m on one side of the line a-b (side=1: right of the direction a->b)
    (x0, y0), (x1, y1) = a, b; return m & (((GX - x0) * (y1 - y0) - (GY - y0) * (x1 - x0)) * side > 0)
def handaxe(cx, cy, s, deg):   # throwing hatchet: short haft, broad bearded head
    R = lambda p: rot([(cx + x * s, cy + y * s) for x, y in p], cx, cy, deg)
    head = P(R(np.concatenate([[(-1.6, -10), (2, -10.6)], bez((2, -10.6), (6, -11.5), (9, -15)), bez((9, -15), (12.5, -8), (9.5, -.5)), bez((9.5, -.5), (6.5, -3.5), (2, -4.4)), [(-1.6, -4.2)]])))
    haft = L(R([(0, -12.5), (0, 7)]), 2.2 * s) | circle(*R([(0, 7.2)])[0], 1.4 * s)
    return head, haft, P(R([(2, -10.6), (9, -15), (11, -10), (2, -7.6)]))
def juggler():   # Halvin: a raised hand tossing two hatchets that wheel overhead, a curved motion trail between them
    hand = tline(bez((3, 42), (5, 35), (8.5, 31)), 8, 6) | ellipse(10.5, 28, 4.6, 3.6, -35) | tline(bez((8, 25.5), (7.3, 22), (8.5, 19.5)), 2.6, 1.8) | tline(bez((11, 25), (11.5, 21.5), (13.5, 19.6)), 2.6, 1.8)
    a1 = handaxe(18, 24, 1.1, -10); a2 = handaxe(31, 14, .9, 100)
    A1, A2 = a1[0] | a1[1], a2[0] | a2[1]
    main = cut(A1, hand, 1) | A2 & ~grow_m(A1, 1)
    shade = a1[2] | a2[2] | half(hand, (2, 42), (14, 22), -1)
    trail = tline(arcpts(23, 21, 15, 190, 320), .4, 2.4)
    return vicon('streak', main, shade=shade & main, ghost=handaxe(30, 33, 1.3, 200)[0] & ~grow_m(main, 1.2), streaks=trail & ~grow_m(main, 1))
def tumble2():   # Halvin's Acrobat's Tumble: a figure in a handspring over a foe's blade, a faded afterimage behind
    body = circle(26, 28.5, 3.8) | tline(bez((25, 24), (23, 18), (20, 14)), 6.4, 5) | tline(bez((20, 14), (25, 10), (31, 7)), 3.8, 2.8) | tline(bez((21, 15), (15, 9), (16, 2)), 3.8, 2.8)          | tline(bez((24, 25), (30, 26), (33, 33)), 3.4, 2.6) | tline(bez((27, 24), (32, 20), (37, 23)), 3.2, 2.4)
    shade = half(body, (36, 4), (14, 32), 1)
    after = (circle(13, 30, 3.6) | tline(bez((13, 26), (12, 19), (11, 13)), 5.6, 4.4) | tline(bez((11, 14), (7, 8), (4, 4)), 3.4, 2.4)) & ~grow_m(body, 1.2)
    blade = P([(-1, 37), (26, 34), (27.5, 35.6), (0, 41)])
    arc = tline(arcpts(21, 21, 16.5, 150, 300), .4, 2.4)
    return vicon('streak', body | blade & ~grow_m(body, 1), shade=shade | half(blade, (-1, 39), (28, 35), 1), ghost=after, streaks=arc & ~grow_m(body | after, 1))
def shelter():   # Sisterly Shelter: a tall figure sweeping her cloak over a smaller one
    big = circle(25, 8.5, 4) | P(np.concatenate([[(21, 13), (29, 13)], bez((29, 13), (35, 22), (38, 41)), [(13, 41)], bez((13, 41), (14, 28), (21, 13))]))
    cloak = P(np.concatenate([[(23, 13)], bez((23, 13), (12, 12), (2, 20), (-1, 33)), bez((-1, 33), (6, 29), (11, 30)), bez((11, 30), (15, 26), (21, 22))]))
    small = circle(10.5, 31, 3.1) | ellipse(10.5, 40, 5.2, 6)
    main = cut(small, big | cloak, 1.3)
    shade = half(big, (24, 4), (30, 41), 1) | (cloak & (GY > 22) & (GX < 14)) | half(small, (10, 27), (12, 41), 1)
    return vicon('blue', main & ~L(bez((22, 16), (12, 17), (4, 26)), .8) & ~L(bez((24, 17), (16, 22), (12, 27)), .7), shade=shade,
                 ghost=ellipse(10.5, 33, 9.5, 9) & ~grow_m(main, 1.2), streaks=rays(10.5, 33, 11, 19, (200, 235, 270, 305), 1.6) & ~grow_m(main, 1))
def timeweave():  # Time Weave: a large tilted hourglass, its falling sand drawn out into a single thread
    R = lambda p: rot(p, 19, 19, 18)
    up = P(R(np.concatenate([[(7, 7), (31, 7)], bez((31, 7), (31, 15), (21, 17), (20.5, 19.5)), [(17.5, 19.5)], bez((17.5, 19.5), (17, 17), (7, 15), (7, 7))])))
    lo = P(R(np.concatenate([[(17.5, 19.5), (20.5, 19.5)], bez((20.5, 19.5), (21, 22), (31, 24), (31, 32)), [(7, 32)], bez((7, 32), (7, 24), (17, 22), (17.5, 19.5))])))
    caps = P(R([(3, 3), (35, 3), (35, 7.2), (3, 7.2)])) | P(R([(3, 31.8), (35, 31.8), (35, 36), (3, 36)])) | L(R([(5, 7), (5, 32)]), 1.6) | L(R([(33, 7), (33, 32)]), 1.6)
    sand_u = up & (GY > 11); sand_l = P(R(np.concatenate([[(8.5, 31), (29.5, 31)], bez((29.5, 31), (26, 27), (19, 26), (19, 23)), bez((19, 23), (19, 26), (12, 27), (8.5, 31))])))
    glassline = (grow_m(up | lo, .9) & ~(up | lo))
    main = caps | glassline | sand_u | sand_l | L(R([(19, 19), (19, 26)]), .9)
    thread = tline(bez((21, 26), (30, 30), (34, 38), (41, 37)), 1.6, .5)
    return vicon('indigo', main | thread & ~grow_m(main, .6), shade=half(caps | glassline, (19, 0), (19, 40), 1) | sand_l, ghost=ring(19, 19, 17.5, 2.6) & ~grow_m(main, 1.2),
                 streaks=np.any([tline(arcpts(19, 19, 15.5, a, a + 60), .3, 1.8) for a in (200, 330)], 0) & ~grow_m(main, 1.2))
def lastword():   # Last Word: a candle burnt low, its flame flaring up one last time
    candle = rrect(17, 31, 9, 15, 1) | ellipse(17, 23.5, 4.5, 1.6) | P([(9, 37), (27, 37), (29, 41), (7, 41)]) | ellipse(12.5, 27, 1.7, 3) | ellipse(21.8, 25.5, 1.3, 2.5)
    fl = P(np.concatenate([bez((17, 23), (10, 20), (12, 12), (16, 9)), bez((16, 9), (16, 13), (18, 13), (19, 10)), bez((19, 10), (20, 6), (18, 3), (21, -1)), bez((21, -1), (28, 8), (25, 19), (17, 23))]))
    core = P(np.concatenate([bez((17, 22), (14, 19), (15, 15), (17.5, 13)), bez((17.5, 13), (21, 16), (20.5, 20), (17, 22))]))
    smoke = tline(bez((24, 4), (31, 2), (30, 10), (37, 8)), .4, 2) | tline(bez((26, 14), (33, 12), (32, 20), (39, 19)), .4, 1.6)
    return vicon('indigo', candle | fl & ~core, shade=half(candle, (17, 20), (17, 41), 1) | (fl & ~grow_m(core, 1.6) & (GX > 19)), deep=ellipse(17, 23.5, 3.2, 1), ghost=ellipse(18, 14, 12, 13) & ~grow_m(fl | candle, 1.2), streaks=smoke)
def adoptive():   # Adoptive Father: a broad hand resting on a child's shoulder, the man's profile above
    man = circle(28, 9, 6.2) | P(np.concatenate([[(21, 14), (36, 14)], bez((36, 14), (41, 18), (42, 41)), [(16, 41)], bez((16, 41), (17, 24), (21, 14))])) | P([(22, 8), (21, 11), (23, 12)])
    child = circle(12, 21, 4.6) | P(np.concatenate([[(6, 26.5), (18, 26.5)], bez((18, 26.5), (22, 31), (22, 41)), [(2, 41)], bez((2, 41), (2, 31), (6, 26.5))]))
    arm = tline(bez((24, 20), (22, 26), (19, 27)), 4.6, 3.6) | ellipse(17, 27.5, 4, 2.6, -10) | np.any([tline([(14 + 1.6 * i, 27.5), (13 + 1.6 * i, 31.5)], 1.5, 1.1) for i in range(4)], 0)
    main = cut(arm, cut(child, man, 1.2), 1.1)
    return vicon('amber', main & ~L(bez((23, 22), (20, 30), (20, 41)), .8), shade=half(man, (30, 3), (30, 41), 1) | half(child, (12, 16), (12, 41), 1) | half(arm, (25, 19), (14, 31), 1),
                 ghost=circle(12, 21, 10) & ~grow_m(main, 1.2), streaks=rays(12, 21, 9, 15, (150, 180, 210, 240), 1.4) & ~grow_m(main, 1))
def bear2():   # Leda's Guardian Bear: a bear's head roaring, jaws open, its shoulder and raised paw below
    head = P(np.concatenate([[(9, 41)], bez((9, 41), (5, 30), (8, 18), (14, 12)), bez((14, 12), (13, 6), (17, 3), (20, 7)), bez((20, 7), (25, 5), (31, 7), (34, 11)),
                             bez((34, 11), (38, 12), (41, 14), (40, 18)), [(30, 20), (39, 24)], bez((39, 24), (37, 29), (31, 31), (27, 28)), bez((27, 28), (28, 34), (31, 38), (34, 41))]))
    maw = P([(29, 19.6), (40.5, 18), (39.5, 23.6)])
    teeth = P([(32, 19.4), (33, 21.6), (34, 19.2)]) | P([(35.5, 18.8), (36.4, 20.8), (37.2, 18.6)]) | P([(33, 22.6), (34, 20.8), (35, 22.9)])
    eye = ellipse(26, 12.5, 1.5, 1, -10); ear = ellipse(17.3, 7.4, 1.5, 2, -20)
    main = head & ~maw | teeth
    return vicon('brown', main & ~eye & ~L(bez((22, 16), (24, 21), (22, 27)), .8) & ~L(bez((12, 22), (16, 28), (17, 36)), .8),
                 shade=half(head, (8, 8), (36, 41), 1), deep=ear | ellipse(39.4, 14.4, 1.6, 1.4) | (grow_m(maw, .6) & head & ~maw),
                 ghost=ellipse(22, 22, 17, 17) & ~grow_m(main, 1.2), streaks=rays(36, 21, 6, 13, (-30, 0, 30, 60), 1.6) & ~grow_m(main, 1))
def lantern():   # Found at Last: a lantern held up in the dark, its light spilling outward
    arm = tline(bez((2, 41), (5, 33), (11, 28)), 6.5, 4.6) | ellipse(13, 26.5, 3.6, 3, -40)
    lamp = P([(16, 14), (28, 14), (30, 30), (14, 30)]) | P([(15, 13.5), (29, 13.5), (26, 9), (18, 9)]) | ring(22, 6.2, 3, 1.4) | rrect(22, 31.5, 18, 3, 1)
    panes = P([(17.6, 16), (21, 16), (21, 28), (16.6, 28)]) | P([(23, 16), (26.4, 16), (27.4, 28), (23, 28)])
    fl = P(np.concatenate([bez((22, 27), (18.5, 25), (20, 21), (22, 18)), bez((22, 18), (24, 21), (25.5, 25), (22, 27))]))
    main = cut(arm, lamp, 1) & ~panes | fl | L([(13.5, 25), (17, 15)], 1.6)
    return vicon('amber', main, shade=half(lamp, (22, 6), (22, 34), 1) & ~panes | half(arm, (1, 38), (14, 25), -1), ghost=circle(22, 22, 15) & ~grow_m(main, 1.4),
                 streaks=rays(22, 22, 15, 21, (-60, -25, 10, 45, 200, 235, 270), 1.8) & ~grow_m(main, 1))
PILOT = [('Juggler', juggler), ("Acrobat's Tumble", tumble2), ('Sisterly Shelter', shelter), ('Time Weave', timeweave), ('Last Word', lastword),
         ('Adoptive Father', adoptive), ("Leda's Guardian Bear", bear2), ('Found at Last', lantern)]
OLD = {"Acrobat's Tumble": ('streak', tumble), 'Sisterly Shelter': ('blue', umbrella), 'Time Weave': ('indigo', clock), 'Last Word': ('indigo', speech)}
if __name__ == '__main__':
    import bc7view, bonds, redesign as RR
    oldf = dict(DESIGNS); oldf.update(dict(bonds.DESIGNS)); oldf['Juggler'] = lambda: RR.src('IconSkill_Axe^q')
    van = ['IconSkill_SID_' + n for n in ('剛腕', '連撃', '待ち伏せ', '金剛の一撃', '鬼神の一撃', '明鏡の一撃', '獅子奮迅', '踏み込み')]
    van = [n for n in van if n in RR.SK][:8] or sorted(n for n in RR.SK if n.startswith('IconSkill_SID_'))[200:208]
    rows = [[oldf[n] for n, _ in PILOT], [f for _, f in PILOT], [(lambda n: lambda: RR.src(n))(n) for n in van]]
    per = 8; S = 4; C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(44 * len(rows))]
    for r, row in enumerate(rows):
        for c, f in enumerate(row):
            im = np.clip(np.round(np.asarray(f(), float)), 0, 255); assert im.shape == (40, 40, 4)
            for y in range(40):
                for x in range(40): al = im[y, x, 3] / 255; C[r * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
    bc7view.png(sys.argv[1], C, S); print(van)
