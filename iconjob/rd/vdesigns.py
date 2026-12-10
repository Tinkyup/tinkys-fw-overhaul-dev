"""Owner 2026-12-09 restyle: the bond / personal icons whose subject was a flat UI-style pictogram, redrawn as figures and objects in
vstyle.py's look (the 8 pilot designs live in vstyle.py). Same background each design had before."""
import sys; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
from vstyle import *
def figure(cx, cy, s=1.0):   # standing figure, head centre (cx, cy): head, neck, shoulders and torso widening to the bottom edge
    return circle(cx, cy, 4.4 * s) | P(np.concatenate([[(cx - 3 * s, cy + 5 * s), (cx + 3 * s, cy + 5 * s)], bez((cx + 3 * s, cy + 5 * s), (cx + 9 * s, cy + 6 * s), (cx + 10 * s, cy + 14 * s)),
                                                    [(cx + 11 * s, 42), (cx - 11 * s, 42)], bez((cx - 10 * s, cy + 14 * s), (cx - 9 * s, cy + 6 * s), (cx - 3 * s, cy + 5 * s))]))
def hood(cx, cy, s=1.0):   # hooded head and cloak, face cut out on the left
    h = P(np.concatenate([bez((cx - 7 * s, cy + 6 * s), (cx - 8 * s, cy - 6 * s), (cx + 1 * s, cy - 10 * s), (cx + 6 * s, cy - 4 * s)), bez((cx + 6 * s, cy - 4 * s), (cx + 9 * s, cy + 2 * s), (cx + 9 * s, cy + 6 * s), (cx + 12 * s, 42)), [(cx - 12 * s, 42)]]))
    return h, ellipse(cx - 2 * s, cy, 3.4 * s, 4.4 * s, 10)
def blade(x0, y0, x1, y1, w=3.2, guard=True):   # straight sword from hilt end (x0, y0) to point (x1, y1)
    d = np.array([x1 - x0, y1 - y0], float); Lh = np.hypot(*d); u = d / Lh; n = np.array([-u[1], u[0]])
    p = lambda t, o=0: tuple(np.array([x0, y0]) + u * t + n * o)
    b = P([p(7, w / 2), p(Lh - 3.4, w / 2), p(Lh), p(Lh - 3.4, -w / 2), p(7, -w / 2)]) | L([p(0), p(7)], w * .7) | circle(*p(-.6), w * .5)
    return b | (L([p(6.6, w * 1.6), p(6.6, -w * 1.6)], 2) if guard else False), P([p(7, 0), p(Lh - 3.4, 0), p(Lh), p(Lh - 3.4, -w / 2), p(7, -w / 2)])
# ---- bonds (amber)
def family2():   # Ribeira Family: three figures shoulder to shoulder, the middle one taller, a warm light behind
    c, l, r = figure(20, 13, 1.05), figure(8, 19, .85), figure(32, 19, .85)
    main = cut(c, l | r, 1.2)
    return vicon('amber', main, shade=half(c, (20, 8), (20, 42), 1) | half(l, (8, 14), (8, 42), 1) | half(r, (32, 14), (32, 42), 1), ghost=circle(20, 14, 13) & ~grow_m(main, 1.2), streaks=rays(20, 14, 9, 16, (-150, -120, -60, -30), 1.6) & ~grow_m(main, 1))
def brothers2():   # Brothers of Ribeira: two young men side by side, the elder's arm round the younger's shoulders
    a, b = figure(13, 14, 1.0), figure(28, 16, .95)
    arm = tline(bez((18, 22), (24, 19), (32, 21)), 3.6, 3) | ellipse(33, 21.5, 2.4, 1.8)
    main = cut(arm, cut(a, b, 1.2), 1)
    return vicon('amber', main, shade=half(a, (13, 9), (13, 42), 1) | half(b, (28, 11), (28, 42), 1), ghost=ellipse(20, 16, 18, 13) & ~grow_m(main, 1.2), streaks=rays(20, 15, 12, 19, (-150, -110, -70, -30), 1.6) & ~grow_m(main, 1))
def lesson2():   # Father's Lesson: a tall figure behind a child, guiding the child's sword arm upward
    big = figure(25, 8, 1.1); kid = figure(13, 22, .7)
    sw, sws = blade(15, 30, 28, 9, 2.6)
    arm = tline(bez((22, 18), (19, 24), (16, 28)), 3.6, 2.8)
    main = cut(sw, cut(arm, cut(kid, big, 1.2), 1), 1)
    return vicon('amber', main, shade=half(big, (25, 3), (25, 42), 1) | half(kid, (13, 18), (13, 42), 1) | sws, ghost=circle(27, 11, 12) & ~grow_m(main, 1.2), streaks=rays(28, 9, 5, 12, (-80, -50, -20), 1.6) & ~grow_m(main, 1))
def attendant2():   # Aurora's Attendant: a kneeling figure with bowed head before a rising dawn light
    k = circle(14, 17, 4.2) | P(np.concatenate([[(10, 21), (17, 20)], bez((17, 20), (24, 23), (27, 31)), [(29, 36), (31, 42), (4, 42)], bez((4, 42), (5, 33), (7, 25)), [(10, 21)]])) | tline(bez((18, 23), (24, 25), (27, 22)), 3, 2.4)
    sun = circle(31, 15, 6.5)
    main = cut(k, sun, 1.6)
    return vicon('amber', main, shade=half(k, (12, 14), (24, 42), 1), ghost=circle(31, 15, 12) & ~grow_m(main, 1.2), streaks=rays(31, 15, 8.5, 18, (-160, -130, -100, -70, -40, -10, 20), 1.8) & ~grow_m(main, 1))
def watch2():   # Mother's Watch: a great watchful eye above, a small figure standing safe beneath its gaze
    e = P(np.concatenate([bez((2, 14), (12, 3), (28, 3), (38, 14)), bez((38, 14), (28, 25), (12, 25), (2, 14))]))
    iris = circle(20, 14, 6.4); pupil = ellipse(20, 14, 1.8, 4.6)
    kid = figure(20, 33, .55)
    main = (e & ~(grow_m(iris, .8) & ~iris)) & ~pupil | kid
    return vicon('amber', main, shade=half(e, (20, 0), (20, 30), 1) & ~iris | half(kid, (20, 30), (20, 42), 1), ghost=circle(20, 30, 10) & ~grow_m(main, 1.2), streaks=rays(20, 14, 13, 19, (-160, -125, -90, -55, -20), 1.6) & ~grow_m(main, 1))
def devotee2():   # Orchel's Devotee: a knight kneeling on one knee, hand on his heart, his sword planted before him
    k = circle(24, 10, 4.2) | P(np.concatenate([[(20, 15), (28, 15)], bez((28, 15), (32, 20), (31, 28)), [(36, 34), (36, 40), (27, 40)], bez((27, 40), (25, 34), (22, 33)), [(18, 40), (12, 40), (16, 30)], bez((16, 30), (16, 22), (20, 15))]))
    arm = tline(bez((22, 18), (26, 22), (25, 25)), 3, 2.4)
    sw, sws = blade(9, 13, 9, 41, 3)
    main = cut(sw, k, 1.2) | arm & ~grow_m(sw, .8)
    return vicon('amber', main, shade=half(k, (24, 5), (28, 40), 1) | sws, ghost=circle(14, 18, 13) & ~grow_m(main, 1.2), streaks=rays(9, 10, 4, 10, (-150, -120, -60, -30), 1.6) & ~grow_m(main, 1))
def ledger2():   # Right Hand's Ledger: an open ledger seen at an angle, a quill laid across it
    R = lambda p: rot(p, 20, 24, -12)
    book = P(R(np.concatenate([[(3, 22)], bez((3, 22), (10, 18), (16, 19), (20, 22)), bez((20, 22), (24, 19), (30, 18), (37, 22)), [(37, 35)], bez((37, 35), (30, 31), (24, 32), (20, 35)), bez((20, 35), (16, 32), (10, 31), (3, 35))])))
    lines = np.any([L(R([(6, 25 + 3 * i), (17, 25 + 3 * i)]), .7) | L(R([(23, 25 + 3 * i), (34, 25 + 3 * i)]), .7) for i in range(3)], 0)
    quill = P(np.concatenate([bez((10, 26), (18, 14), (28, 6), (37, 2)), bez((37, 2), (33, 9), (26, 16), (12, 27))])) | L([(12, 27), (8, 32)], 1.2)
    main = cut(quill, book & ~lines, 1.1)
    return vicon('amber', main, shade=half(book, *R([(20, 18), (20, 36)]), 1) | half(quill, (10, 28), (37, 2), 1), ghost=ellipse(20, 28, 18, 10) & ~grow_m(main, 1.2), streaks=rays(36, 4, 3, 9, (100, 140, 180), 1.4) & ~grow_m(main, 1))
def circle2():   # Leda's Circle: three swords crossed through one point, a ring of light round them
    sw = [blade(20 - 18 * np.cos(np.radians(a)), 21 - 18 * np.sin(np.radians(a)), 20 + 18 * np.cos(np.radians(a)), 21 + 18 * np.sin(np.radians(a)), 3) for a in (-90, 30, 150)]
    main = sw[0][0] | sw[1][0] & ~grow_m(sw[0][0], .8) | sw[2][0] & ~grow_m(sw[0][0] | sw[1][0], .8)
    return vicon('amber', main, shade=np.any([s[1] for s in sw], 0), ghost=ring(20, 21, 14, 3) & ~grow_m(main, 1.2))
def encore3():   # Rival's Encore: two rapiers crossed high, a sweep of light where they meet
    a, as_ = blade(6, 38, 31, 5, 2.6); b, bs = blade(34, 38, 9, 5, 2.6)
    main = a | b & ~grow_m(a, .8)
    return vicon('amber', main, shade=as_ | bs, ghost=circle(20, 15, 9) & ~grow_m(main, 1.2), streaks=rays(20, 16, 5, 13, (-160, -120, -60, -20), 1.8) & ~grow_m(main, 1))
def protector2():   # Self-Proclaimed Protector: a broad warrior planting a great shield, chest out
    w = figure(27, 9, 1.2); sh = shield(14, 26, 1.0)
    main = cut(sh, w, 1.3)
    return vicon('amber', main & ~L([(14, 15), (14, 38)], 1) & ~L([(5, 23), (23, 23)], 1), shade=half(w, (27, 3), (27, 42), 1) | half(sh, (14, 10), (14, 42), 1), ghost=ellipse(18, 22, 17, 17) & ~grow_m(main, 1.2), streaks=rays(14, 26, 15, 21, (150, 190, 230), 1.6) & ~grow_m(main, 1))
def mistress2():   # Mistress and Devotee: a long-stemmed rose crossed over a slender dagger
    rose = circle(25, 12, 6.4) & ~L(bez((21, 10), (25, 15), (29, 10)), .9) & ~L(bez((22, 13.5), (25, 8), (28.5, 13)), .8)
    stem = L(bez((23, 18), (19, 25), (14, 33), (8, 40)), 1.6) | ellipse(15.5, 26, 3.6, 1.6, -40) | ellipse(21, 25, 3.2, 1.4, 30)
    dg, dgs = blade(31, 39, 8, 6, 2.8)
    main = cut(rose | stem, dg, 1.1)
    return vicon('amber', main, shade=dgs | half(rose, (25, 5), (25, 19), 1), ghost=circle(24, 13, 11) & ~grow_m(main, 1.2), streaks=rays(25, 12, 8, 14, (-150, -100, -50, 0), 1.5) & ~grow_m(main, 1))
def giants2():   # Giant Hunters: a giant's fist coming down from above, two spears thrust up to meet it
    fist = ellipse(26, 2, 15, 10) | np.any([ellipse(14 + 6.4 * i, 10.5, 3.4, 3.8) for i in range(4)], 0)
    s1, s1s = blade(3, 41, 18, 15, 2.4, False); s2, s2s = blade(17, 41, 27, 16, 2.4, False)
    main = s1 | s2 & ~grow_m(s1, .8)
    f = fist & ~grow_m(main, 1)
    return vicon('amber', main | f, shade=s1s | s2s | f & (GY < 7), ghost=ellipse(26, 4, 19, 14) & ~grow_m(main | f, 1.2), streaks=rays(22, 15, 3, 9, (60, 100, 140), 1.6) & ~grow_m(main | f, 1))
def withdraw2():   # Strategic Withdrawal: a figure running out of frame, glancing back, streaks trailing
    f = circle(23, 9, 4.2) | tline(bez((22, 14), (24, 20), (26, 26)), 5.6, 4.6) | tline(bez((26, 26), (32, 31), (37, 40)), 3.6, 2.8) | tline(bez((25, 27), (20, 33), (14, 33)), 3.4, 2.6) \
        | tline(bez((23, 16), (30, 18), (35, 14)), 3, 2.3) | tline(bez((23, 17), (17, 21), (13, 26)), 3, 2.3)
    return vicon('blue', f, shade=half(f, (21, 4), (32, 42), 1), ghost=(circle(14, 11, 3.8) | tline(bez((13, 15), (14, 21), (16, 26)), 4.6, 3.6)) & ~grow_m(f, 1.2),
                 streaks=np.any([tline([(2, y), (15, y - 2)], .4, 2) for y in (16, 23, 30)], 0) & ~grow_m(f, 1))
def review2():   # Scathing Review: a quill driven like a dagger through a curling scroll
    sc = P(np.concatenate([[(4, 14)], bez((4, 14), (14, 11), (22, 13), (30, 11)), [(34, 30)], bez((34, 30), (26, 32), (18, 30), (8, 33))])) | ellipse(6, 23.5, 3, 10.5, -10) | ellipse(32, 20.5, 3, 10, -12)
    lines = np.any([L([(10, 18 + 4 * i), (27, 16 + 4 * i)], .8) for i in range(3)], 0)
    q = P(np.concatenate([bez((36, 1), (28, 4), (22, 12), (18, 22)), bez((18, 22), (24, 14), (31, 8), (36, 1))])) | tline([(18, 22), (13, 33)], 1.8, .4)
    main = cut(q, sc & ~lines, 1.1)
    return vicon('red', main & ~L([(17, 22), (19, 29)], 1.2), shade=half(sc, (20, 8), (20, 36), 1) | half(q, (36, 1), (18, 22), 1), ghost=ellipse(20, 22, 18, 14) & ~grow_m(main, 1.2), streaks=rays(16, 27, 5, 11, (110, 150, 190, 70), 1.4) & ~grow_m(main, 1))
def maiden2():   # Maiden of Divinium: a winged helm seen from the front, a radiant gem set in its brow
    dome = P(np.concatenate([[(9, 30)], bez((9, 30), (7, 12), (15, 6), (20, 6)), bez((20, 6), (25, 6), (33, 12), (31, 30)), [(26, 38), (23, 30), (17, 30), (14, 38)]]))
    visor = P([(13, 20), (27, 20), (25, 24), (21, 24), (21, 32), (19, 32), (19, 24), (15, 24)])
    wings = np.any([tline(bez((8 if d < 0 else 32, 18), (20 + d * 15, 14), (20 + d * 19, 4)), 4, 1) | tline(bez((8 if d < 0 else 32, 22), (20 + d * 17, 19), (20 + d * 20, 11)), 3, .8) for d in (-1, 1)], 0)
    gem = P([(20, 9), (23, 13), (20, 17), (17, 13)])
    main = dome & ~visor & ~grow_m(gem, .8) | gem | wings & ~grow_m(dome, .8)
    return vicon('green', main, shade=half(main, (20, 0), (20, 42), 1) & ~gem, ghost=circle(20, 13, 13) & ~grow_m(main, 1.2), streaks=rays(20, 13, 5, 10, (-120, -90, -60), 1.4) & ~grow_m(main, .8))
def worry2():   # Worrier's Instinct: a figure crouched behind a raised shield, peering over its rim
    head = circle(24, 15, 4.4); sh = shield(18, 27, .95)
    body = P(np.concatenate([[(20, 20), (28, 20)], bez((28, 20), (34, 24), (35, 42)), [(16, 42)]]))
    main = cut(sh, head | body, 1.2)
    return vicon('brown', main & ~L([(18, 16), (18, 38)], 1) & ~ellipse(25.5, 14.6, 1.2, .8), shade=half(sh, (18, 12), (18, 42), 1) | half(body | head, (25, 10), (28, 42), 1), ghost=ellipse(20, 26, 16, 14) & ~grow_m(main, 1.2),
                 streaks=(L([(5, 9), (8, 12), (5, 15)], 1.2) | L([(33, 7), (36, 10), (33, 13)], 1.2) | L([(9, 3), (12, 6), (9, 9)], 1)) & ~grow_m(main, 1))
def counter2():   # Counterplot: a gauntleted fist closed round a foe's blade, stopping it dead
    sw, sws = blade(35, 2, 6, 38, 3.4)
    fist = ellipse(18, 21, 8, 6.4, -40) | tline(bez((24, 26), (32, 32), (41, 36)), 7, 6)
    knuck = np.any([L([(12 + 2.6 * i, 14 + 2.4 * i), (16 + 2.6 * i, 18 + 2.4 * i)], .9) for i in range(3)], 0)
    main = cut(fist, sw, 1.2)
    return vicon('brown', main & ~knuck, shade=half(fist, (12, 13), (41, 38), 1) | sws, ghost=circle(19, 21, 13) & ~grow_m(main, 1.2), streaks=rays(19, 21, 11, 17, (-170, -140, 30, 60), 1.5) & ~grow_m(main, 1))
def folk2():   # Folk Hero: a sword raised high inside a laurel wreath
    sw, sws = blade(20, 41, 20, 3, 3.4)
    lau = np.any([ellipse(20 + d * 11 * np.cos(t), 24 + 11 * np.sin(t), 1.6, 3, np.degrees(t) * d) for d in (-1, 1) for t in np.radians(np.arange(-60, 100, 22))], 0)
    main = cut(sw, lau, 1.1)
    return vicon('olive', main, shade=sws | (lau & (GX > 20)), ghost=circle(20, 10, 9) & ~grow_m(main, 1.2), streaks=rays(20, 8, 4, 10, (-150, -120, -60, -30), 1.6) & ~grow_m(main, 1))
def muse2():   # Capricious Muse: a woman's profile, her hair streaming out into swirling wind
    face = P(np.concatenate([bez((24, 6), (16, 5), (13, 12), (14, 17)), [(11, 21), (14, 22), (13, 25)], bez((13, 25), (15, 28), (18, 29), (18, 33)), [(30, 42), (36, 42)], bez((36, 42), (32, 30), (30, 18), (24, 6))]))
    hair = tline(bez((24, 7), (32, 4), (37, 12), (31, 16)), 4, 1) | tline(bez((28, 12), (36, 14), (38, 24), (32, 26)), 3.4, .8) | tline(bez((29, 18), (35, 24), (34, 33), (29, 33)), 3, .7)
    main = face | hair
    return vicon('aqua', main & ~ellipse(17.5, 13.5, 1.5, .9), shade=half(face, (18, 3), (24, 42), 1) | hair, ghost=np.any([tline(arcpts(12, 18, r, 120, 300), .5, 2.2) for r in (9, 14)], 0) & ~grow_m(main, 1.2),
                 streaks=np.any([tline(bez((3, y), (8, y - 3), (12, y)), .4, 1.6) for y in (30, 36)], 0))
def toxic2():   # Toxicology: a serpent rearing, fangs bared, venom dripping
    body = tline(bez((6, 41), (4, 30), (18, 30), (16, 21)), 6, 4.4) | tline(bez((16, 22), (13, 13), (22, 8), (28, 12)), 4.6, 3.8)
    head = P(np.concatenate([[(24, 8)], bez((24, 8), (31, 6), (37, 9), (38, 13)), [(31, 14), (37, 17)], bez((37, 17), (31, 20), (26, 17), (24, 14))]))
    fang = P([(32, 14), (33.2, 18.4), (34, 14)]); drops = drop(33.5, 25, .45) | drop(30, 32, .35)
    main = body | head | fang | drops
    return vicon('green', main & ~circle(30, 10, .9) & ~P([(31, 14), (38.5, 13.2), (37, 17)]), shade=half(body, (4, 41), (28, 10), 1), deep=drops, ghost=ellipse(18, 24, 15, 15) & ~grow_m(main, 1.2), streaks=rays(36, 15, 5, 11, (-40, 0, 40), 1.4) & ~grow_m(main, 1))
def surge2():   # Meridian Surge: an open palm thrust forward, qi streaming up the arm in bright lines
    arm = tline(bez((2, 41), (10, 34), (17, 27)), 8, 6.4)
    palm = P(np.concatenate([[(15, 30)], bez((15, 30), (14, 22), (19, 17), (25, 18)), [(31, 10), (33, 11.5), (28, 19), (35, 14), (37, 16), (30, 22), (36, 20), (37.5, 22.5), (30, 26), (34, 27), (33, 29.5), (25, 31)], bez((25, 31), (21, 34), (17, 33), (15, 30))]))
    qi = np.any([tline(bez((x, 41), (x + 4, 34), (x + 10, 30)), .4, 1.6) for x in (8, 13)], 0)
    main = arm | palm
    return vicon('azure', main, shade=half(main, (2, 41), (36, 13), 1), ghost=circle(28, 20, 13) & ~grow_m(main, 1.2), streaks=(qi | rays(28, 20, 12, 18, (-100, -60, -20, 20), 1.8)) & ~grow_m(main, .8))
def hearts3():   # Two Hearts: two hearts, one whole and one ablaze, overlapping, drops of life falling
    h1 = heart(15, 18, 10); h2 = heart(26, 23, 10); f = flame(26, 9.5, .5)
    main = cut(h2 | f, h1, 1.3)
    return vicon('magenta', main, shade=half(h1, (15, 6), (15, 32), 1) | half(h2, (26, 11), (26, 37), 1), deep=drop(10, 35, .35) | drop(34, 38, .3) if False else None,
                 ghost=circle(21, 20, 15) & ~grow_m(main, 1.2), streaks=rays(21, 20, 13, 19, (-150, -120, -60, 200), 1.6) & ~grow_m(main, 1))
def encore4():   # Improvised Encore: a dancer mid-spin, her blade sweeping out of the turn
    d = circle(19, 8, 3.8) | tline(bez((19, 12), (20, 19), (18, 25)), 5, 4) | P(np.concatenate([[(15, 23), (22, 23)], bez((22, 23), (30, 28), (34, 33)), bez((34, 33), (24, 32), (14, 34), (6, 33)), bez((6, 33), (10, 28), (15, 23))])) \
        | tline(bez((18, 14), (12, 12), (7, 7)), 2.6, 2) | tline(bez((21, 14), (26, 16), (29, 14)), 2.6, 2) | tline([(17, 33), (16, 41)], 2.6, 2.2)
    sw, sws = blade(29, 14, 39, 0, 2.2, False)
    main = d | sw
    return vicon('magenta', main, shade=half(d, (19, 4), (20, 41), 1) | sws, ghost=ellipse(20, 31, 17, 6) & ~grow_m(main, 1.2), streaks=(tline(arcpts(20, 24, 16, 200, 330), .4, 2.2) | tline(arcpts(20, 26, 12, 20, 150), .4, 1.8)) & ~grow_m(main, 1))
def mars2():   # Bringer of War: a crested war helm from the front, flames licking up from the crest
    helm = P(np.concatenate([[(9, 38)], bez((9, 38), (6, 18), (12, 10), (20, 10)), bez((20, 10), (28, 10), (34, 18), (31, 38)), [(24, 38), (22, 28), (18, 28), (16, 38)]]))
    eyes = P([(11, 20), (19, 22), (19, 25), (11, 24)]) | P([(29, 20), (21, 22), (21, 25), (29, 24)])
    crest = P(np.concatenate([[(17, 11)], bez((17, 11), (15, 4), (18, 1), (20, 0)), bez((20, 0), (22, 1), (25, 4), (23, 11))]))
    fl = flame(11, 6, .38) | flame(29, 6, .38)
    main = helm & ~eyes | crest | fl & ~grow_m(helm | crest, .8)
    return vicon('red', main, shade=half(helm, (20, 8), (20, 42), 1) & ~eyes, deep=crest & (GX > 20), ghost=circle(20, 22, 16) & ~grow_m(main, 1.2), streaks=rays(20, 22, 15, 20, (-20, 20, 160, 200), 1.6) & ~grow_m(main, 1))
def crowd2():   # Crowd-Pleaser: a performer with both arms flung up to the cheers, petals falling round her
    f = figure(20, 16, .95) | tline(bez((15, 23), (9, 15), (6, 5)), 3, 2.2) | tline(bez((25, 23), (31, 15), (34, 5)), 3, 2.2)
    pet = np.any([ellipse(x, y, 1.6, 1, a) for x, y, a in ((10, 26, 30), (31, 27, -20), (6, 36, 60), (35, 36, 10), (14, 3, -30), (26, 4, 40))], 0)
    main = f | pet & ~grow_m(f, .8)
    return vicon('olive', main, shade=half(f, (20, 10), (20, 42), 1), ghost=circle(20, 15, 14) & ~grow_m(main, 1.2), streaks=rays(20, 15, 10, 17, (-140, -110, -70, -40), 1.6) & ~grow_m(main, 1))
def helping2():   # Second Helping: a roast haunch on the bone and a tankard, steam rising
    meat = ellipse(17, 25, 11, 8, -30) | L([(25, 18), (33, 9)], 3) | circle(34.5, 7.5, 2.4) | circle(32, 6, 2)
    mug = rrect(31, 30, 9, 12, 1.4) | ring(36.5, 30, 3.2, 1.6)
    steam = np.any([tline(bez((x, 15), (x - 3, 10), (x + 2, 7), (x - 1, 2)), .5, 2) for x in (12, 18)], 0)
    main = cut(mug, meat, 1.1)
    return vicon('green', main & ~L(bez((10, 26), (16, 22), (22, 23)), .9), shade=half(meat, (6, 18), (28, 32), 1) | half(mug, (31, 22), (31, 38), 1), ghost=ellipse(20, 26, 18, 13) & ~grow_m(main, 1.2), streaks=steam)
def name2():   # Name for Herself: her own banner planted on a rise, cloth snapping in the wind
    pole = L([(11, 3), (11, 41)], 2.4) | circle(11, 2.6, 1.8)
    cloth = P(np.concatenate([[(12, 5)], bez((12, 5), (20, 3), (28, 8), (37, 5)), [(32, 13), (37, 21)], bez((37, 21), (28, 24), (20, 19), (12, 22))]))
    hill = ellipse(20, 46, 26, 9)
    main = pole | cloth | hill
    return vicon('dteal', main & ~star4(23, 13, 4, .3), shade=half(cloth, (12, 13), (37, 13), 1) | half(hill, (20, 36), (20, 46), 1), ghost=ellipse(24, 14, 16, 12) & ~grow_m(main, 1.2), streaks=np.any([tline([(x, y), (x + 10, y - 1)], .4, 1.6) for x, y in ((1, 28), (16, 31), (24, 27))], 0) & ~grow_m(main, 1))
def rivalh2():   # Rival Hunter: a bow drawn to the full, the arrow aimed at a crown above
    bow = tline(bez((5, 6), (24, 8), (34, 26), (31, 40)), 1.8, 3) | L([(5, 6), (31, 40)], .8)
    arrow = L([(10, 30), (31, 7)], 1.6) | P([(34, 4), (27.8, 6.8), (31.6, 10.6)]) | P([(10, 30), (7, 30), (6, 35), (10, 34)])
    cr = crown(33, 7, .45)
    main = bow | arrow
    return vicon('blue', main, shade=bow, ghost=crown(30, 9, .9) & ~grow_m(main, 1.2), streaks=rays(33, 6, 4, 9, (100, 140, 180), 1.4) & ~grow_m(main, 1))
def retreat2():   # Raider's Retreat: a galloping horse and rider heading off, dust streaks behind
    horse = P(np.concatenate([[(10, 24)], bez((10, 24), (16, 20), (26, 20), (31, 17)), [(34, 9), (38, 10), (39, 14), (35, 15), (33, 22)], bez((33, 22), (32, 28), (27, 30), (22, 30)), [(10, 30)]])) \
        | tline(bez((26, 29), (30, 34), (35, 33)), 2.4, 1.8) | tline(bez((14, 29), (10, 35), (5, 34)), 2.4, 1.8) | tline(bez((13, 28), (16, 35), (19, 39)), 2.2, 1.8) | tline(bez((24, 29), (24, 35), (28, 39)), 2.2, 1.8) | tline(bez((10, 25), (5, 25), (2, 30)), 2.4, 1)
    rider = circle(22, 9, 3) | tline(bez((22, 12), (22, 16), (21, 21)), 4.4, 3.6) | tline(bez((22, 14), (16, 13), (11, 10)), 2.2, 1.6)
    main = cut(rider, horse, 1)
    return vicon('streak', main & ~circle(36, 11.5, .7), shade=half(horse, (6, 22), (38, 26), 1), ghost=ellipse(18, 26, 16, 11) & ~grow_m(main, 1.2), streaks=np.any([tline([(0, y), (9, y + 1)], .4, 2) for y in (17, 24, 31, 37)], 0) & ~grow_m(main, 1))
def sell2():   # Hard Sell: a hand thrusting forward a fat coin purse, a coin flashing
    hand = tline(bez((2, 41), (8, 34), (14, 30)), 7.4, 6) | ellipse(16, 28, 5, 4, -30)
    purse = P(np.concatenate([[(17, 18)], bez((17, 18), (8, 22), (13, 36), (24, 36)), bez((24, 36), (36, 36), (36, 22), (27, 18))])) | P([(17, 18), (27, 18), (30, 11), (25, 14), (22, 10), (19, 14), (14, 11)])
    coin = ellipse(33, 7, 3.4, 4, 20)
    main = cut(hand, purse, 1.1) | coin
    return vicon('teal', main & ~L([(17, 19), (27, 19)], 1), shade=half(purse, (22, 10), (24, 38), 1) | half(hand, (2, 41), (18, 25), -1), ghost=ellipse(24, 26, 14, 13) & ~grow_m(main, 1.2), streaks=rays(33, 7, 5, 10, (60, 100, 140, 180, 20), 1.4) & ~grow_m(main, 1))
def first2():   # First Blood: a blade's point with a single drop of blood falling from it
    sw, sws = blade(-2, 4, 26, 26, 4.2, False)
    d = drop(28, 34, .7)
    main = sw | d
    return vicon('red', main, shade=sws, deep=d, ghost=drop(28, 30, 1.6) & ~grow_m(main, 1.2), streaks=rays(26, 26, 4, 10, (-40, -10, 20, 200, 230), 1.4) & ~grow_m(main, 1))
def scent2():   # Blood Scent: a wolf's head in profile, muzzle lowered to a trail of blood drops
    head = P(np.concatenate([[(2, 40)], bez((2, 40), (2, 26), (8, 16), (14, 12)), [(14, 2), (20, 9), (24, 3), (26, 12)], bez((26, 12), (31, 15), (34, 21), (38, 25)), bez((38, 25), (39, 28), (36, 30), (33, 29)), bez((33, 29), (28, 28), (24, 30), (22, 34)), [(20, 41)]]))
    drops = drop(34, 35, .38) | drop(27, 38, .32)
    main = head | drops & ~grow_m(head, .8)
    return vicon('magenta', main & ~ellipse(22, 17, 1.8, 1, 30) & ~L(bez((26, 27), (30, 26), (34, 28)), .8), shade=half(head, (8, 12), (36, 30), 1), deep=drops | ellipse(37.2, 25.8, 1.6, 1.4) | P([(15, 5), (17.4, 9.4), (15, 11)]),
                 ghost=ellipse(18, 22, 17, 15) & ~grow_m(main, 1.2), streaks=rays(36, 27, 4, 9, (-60, -30, 0), 1.2) & ~grow_m(main, 1))
NEW = {'Ribeira Family': family2, 'Brothers of Ribeira': brothers2, "Father's Lesson": lesson2, "Aurora's Attendant": attendant2, "Mother's Watch": watch2, "Orchel's Devotee": devotee2,
       "Right Hand's Ledger": ledger2, "Leda's Circle": circle2, "Rival's Encore": encore3, 'Self-Proclaimed Protector': protector2, 'Mistress and Devotee': mistress2, 'Giant Hunters': giants2,
       'Strategic Withdrawal': withdraw2, 'Scathing Review': review2, 'Maiden of Divinium': maiden2, "Worrier's Instinct": worry2, 'Counterplot': counter2, 'Folk Hero': folk2,
       'Capricious Muse': muse2, 'Toxicology': toxic2, 'Meridian Surge': surge2, 'Two Hearts': hearts3, 'Improvised Encore': encore4, 'Bringer of War': mars2, 'Crowd-Pleaser': crowd2,
       'Second Helping': helping2, 'Name for Herself': name2, 'Rival Hunter': rivalh2, "Raider's Retreat": retreat2, 'Hard Sell': sell2, 'First Blood': first2, 'Blood Scent': scent2}
REDRAW = dict(NEW); REDRAW.update({k: f for k, f in PILOT if k != 'Juggler'})
if __name__ == '__main__':
    import bc7view, bonds
    old = dict(DESIGNS); old.update(dict(bonds.DESIGNS)); ks = list(NEW)
    per = 8; rows = (len(ks) + per - 1) // per; C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(88 * rows)]
    for i, k in enumerate(ks):
        r, c = divmod(i, per)
        for t, im in enumerate((old[k](), NEW[k]())):
            im = np.clip(np.round(np.asarray(im, float)), 0, 255)
            for y in range(40):
                for x in range(40): al = im[y, x, 3] / 255; C[r * 88 + t * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
    bc7view.png(sys.argv[1], C, 3)
# owner 2026-12-09 "middle row - the human and the bear look off": both redrawn
def bear3():   # Leda's Guardian Bear: a bear's head in profile, snarling, ear back, the heavy neck cut by the frame
    head = P(np.concatenate([[(2, 42)], bez((2, 42), (2, 28), (6, 18), (12, 13)), bez((12, 13), (17, 8), (24, 8), (28, 12)), bez((28, 12), (31, 14), (35, 15), (38, 16)),
                             bez((38, 16), (41, 17), (41, 21), (38, 22)), [(29, 23), (26, 25), (36, 26)], bez((36, 26), (36, 29), (31, 30), (26, 30)), bez((26, 30), (25, 35), (26, 39), (27, 42))]))
    ear = circle(13.5, 10.5, 4.6) & ~circle(14, 11, 2)
    nose = ellipse(39.3, 18.4, 2, 1.7)
    teeth = P([(31, 22.4), (32, 24.6), (33, 22.2)]) | P([(35, 22), (35.8, 24), (36.6, 21.8)])
    fur = np.any([L(bez((x, y), (x - 2, y + 4), (x - 1, y + 8)), .8) for x, y in ((12, 26), (17, 31), (8, 33))], 0)
    mouth = P([(27, 22.6), (39.6, 21.4), (37.6, 28.2), (24.6, 26)])
    main = (head | ear) & ~ellipse(26, 15.4, 1.6, 1.1, -15) & ~fur & ~mouth & ~(grow_m(nose, .7) & ~nose) | teeth
    return vicon('brown', main, shade=half(head, (6, 10), (34, 40), 1), deep=nose | (circle(14, 11, 2) & ear),
                 ghost=ellipse(22, 24, 18, 17) & ~grow_m(main, 1.2), streaks=rays(38, 24, 5, 12, (-30, 0, 30, 60), 1.6) & ~grow_m(main, 1))
def protector3():   # Self-Proclaimed Protector: a helmed warrior, chest out, a round shield braced across his body
    helm = P(np.concatenate([[(20, 15)], bez((20, 15), (19, 5), (25, 2), (28, 2)), bez((28, 2), (32, 2), (37, 5), (36, 15)), [(30, 17), (26, 17)]]))
    slit = P([(22, 9), (34, 9), (34, 11), (29, 11), (29, 15), (27, 15), (27, 11), (22, 11)])
    body = P(np.concatenate([[(17, 42)], bez((17, 42), (16, 30), (18, 21), (24, 18)), [(32, 18)], bez((32, 18), (39, 21), (41, 27), (42, 42))])) | ellipse(21, 21, 6, 4, -20) | ellipse(36, 21, 6, 4, 20)
    sh = circle(14, 29, 12); rim = sh & ~circle(14, 29, 10); boss = circle(14, 29, 3)
    main = cut(sh, cut(helm & ~slit, body, 1.1), 1.3)
    return vicon('amber', main & ~(grow_m(rim, 0) & ~rim) & ~(circle(14, 29, 10) & ~circle(14, 29, 9.2)) & ~(circle(14, 29, 3.8) & ~boss),
                 shade=half(main & ~sh, (28, 0), (30, 42), 1) | half(sh, (4, 18), (24, 40), 1), ghost=ellipse(26, 18, 16, 16) & ~grow_m(main, 1.2),
                 streaks=rays(28, 10, 10, 16, (-160, -130, -50, -20), 1.6) & ~grow_m(main, 1))
REDRAW["Leda's Guardian Bear"] = bear3; REDRAW['Self-Proclaimed Protector'] = protector3; NEW['Self-Proclaimed Protector'] = protector3
# owner 2026-12-10 "polish up all the icons you designed": 28 ability + 7 bond/personal redraws (rd/polish.py)
import polish as _pol
REDRAW.update(dict(_pol.DESIGNS)); REDRAW.update(dict(_pol.PERS))
