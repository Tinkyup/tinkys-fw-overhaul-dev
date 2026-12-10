"""Owner 2026-12-10: "can you polish up all the icons you designed? some still look uncanny and convoluted".
Batch 1 of the polish pass: the ability icons that read worst on the full sheets (rd/cur_*.png, decoded from the shipped
Icon_System.arc) are redrawn as one clear, bold subject in vstyle.py's look (lit cream, second tone, faint echo, soft streaks),
on the background the icon already had (the borrowed vanilla icon's background, cleaned the same way its design did).
Designs go into vdesigns.REDRAW (restyle_install.py draws REDRAW keys instead of shading the old picture).
Batch 2: 7 bond / personal icons (PERS), on their named backgrounds.
Backgrounds of the abilities are cleaned out of the pre-polish shipped texture (p1rec/bak_polish/Icon_System.arc.zst, copied on first use).
python3 polish.py <sheet.png> [p]: before (shipped) / after rows for DESIGNS (or PERS with p)."""
import sys, re, glob, json; sys.path[:0] = ['/home/claude/iconjob', '/home/claude/iconjob/rd']
from vstyle import *
import redesign as RR
def blade(*a, **kw): import vdesigns; return vdesigns.blade(*a, **kw)   # lazy: vdesigns imports this module
INV = {f['key']: f for f in json.load(open('/home/claude/iconjob/rd/inventory.json'))}
_TXT = ''.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob('/home/claude/iconjob/rd/b?.py')) + ['/home/claude/iconjob/rd/pilot.py'])
def _struct(k):
    m = re.search(r"clean_bg\(S\('%s'\), CREAM, '(\w+)'(?:, thr=(\d+))?(?:, grow=(\d+))?" % re.escape(k), _TXT)
    if not m: m = re.search(r"'%s': \('(\w+)', dict\(thr=(\d+)(?:, grow=(\d+))?" % re.escape(k), _TXT)
    if not m: return 'radial', 90, 3
    return m.group(1), int(m.group(2) or 70), int(m.group(3) or 2)
_abg = {}; _T = {}
def shipped(k):   # the icon as shipped before this pass: pre-polish copy of Icon_System.arc (p1rec/bak_polish), else the current one
    if not _T:
        import os, bc7view
        from bntxmerge import unsarc, textures
        import shutil; f = '/home/claude/p1rec/bak_polish/Icon_System.arc.zst'   # copied once, before the first install
        if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); shutil.copy('/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Textures/Icon_System.arc.zst', f)
        d, o, s_, e = unsarc(f); _T.update({t.name.decode(): t for t in textures(bytes(d[o + s_:o + e]))}); _T['_dec'] = bc7view.decode_any
    from install import tex_name
    return np.array(_T['_dec'](_T[tex_name(k) + '^q']), float)
def abg(k):
    """the icon's own shipped background: the cream symbol (and its cream streaks) cleaned out of the shipped texture"""
    if k not in _abg: _abg[k] = RR.clean_bg(shipped(k), CREAM, 'radial', 95, 3)
    return _abg[k].copy()
def aicon(k, main, shade=None, ghost=None, streaks=None, bloom=.45, deep=None, light=(-1, -1)):
    """vstyle.vicon on the ability's own background"""
    im = abg(k); al = im[..., 3] > 200; base = im[..., :3][al].mean(0); cream = np.array(CREAM, float); lit = cream * .9 + 255 * .1
    if streaks is not None: s = down(streaks); im = paint(im, blur(s, .6) * .55 + s * .35, lit)
    if ghost is not None: g = down(ghost); im = paint(im, blur(g, .6), cream, .17)
    m = down(main); im = paint(im, np.clip(blur(m, 2.2) * 1.2, 0, 1), lit, bloom * .3)
    yy, xx = np.mgrid[0:N, 0:N] + .5; Lv = np.array(light, float); Lv /= np.hypot(*Lv)
    tone = np.clip(.97 + .05 * ((xx - 20) * Lv[0] + (yy - 20) * Lv[1]) / 28, .9, 1.02)
    col = np.clip(cream[None, None] * tone[..., None] + base[None, None] * (1 - tone[..., None]), 0, 255)
    c = np.clip(m, 0, 1)[..., None]; im[..., :3] = im[..., :3] * (1 - c) + col * c
    if shade is not None: im = paint(im, down(shade & main), cream * .74 + base * .26)
    if deep is not None: im = paint(im, down(deep & main), cream * .45 + base * .55)
    return im
def A(pts): return P(np.concatenate([np.atleast_2d(np.asarray(p, float)) for p in pts]))
def snowflake(cx, cy, r, w=1.6):
    m = np.zeros(GX.shape, bool)
    for a in range(0, 360, 60):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); tip = (cx + r * c, cy + r * s); mid = (cx + r * .55 * c, cy + r * .55 * s)
        m |= L([(cx, cy), tip], w)
        for sgn in (-1, 1):
            b = np.radians(a + 40 * sgn); m |= L([mid, (mid[0] + r * .32 * np.cos(b), mid[1] + r * .32 * np.sin(b))], w * .8)
    return m
# ------------------------------------------------------------------------------------------------ designs
def frozen_mirror():   # Frozen Mirror (crit damage cut, Ddg): a hand mirror tilted, frost crystal in its glass, a glint
    k = '氷鏡の加護'; R_ = lambda p: rot(p, 20, 20, -28)
    frame = ellipse(19, 15, 12.5, 13.5, -28) ; glass = ellipse(19, 15, 9.6, 10.6, -28)
    handle = P(R_([(17.8, 27), (22.2, 27), (23, 41), (17, 41)])) | ellipse(*R_([(20, 27.5)])[0], 3.2, 2, -28)
    main = (frame & ~glass) | handle | (snowflake(19, 15, 6.6, 1.5) & glass)
    shade = half(frame & ~glass, (6, 2), (32, 28), 1) | half(handle, *R_([(20, 26), (20, 42)]), 1)
    return aicon(k, main, shade=shade, ghost=glass & ~grow_m(main, .9), streaks=star4(32, 6, 4.4, .25) | star4(7, 31, 3, .25))
def undying_might():   # Undying Might (The Eternal, HP/Str): a heart of flame rising from an open, upturned hand
    k = 'cls_ジ・エターナル'
    hand = A([bez((4, 32), (10, 27), (16, 30), (20, 31)), bez((20, 31), (26, 30), (31, 27), (36, 30)), [(38, 34)], bez((38, 34), (30, 38), (22, 41), (12, 41)), [(3, 37)]])
    fingers = np.any([L([(26 + 3.4 * i, 30.5 - .6 * i), (29 + 3.4 * i, 27 - .8 * i)], 2.6) for i in range(3)], 0)
    fl = flame(20, 15, 1.35)
    core = heart(20, 17, 5.2)
    main = cut(fl & ~core, hand | fingers, 1) | core & ~grow_m(fl & ~core, 0)
    main = (fl & ~core) | hand | fingers | heart(20, 17.6, 3.6)
    return aicon(k, main, shade=half(hand | fingers, (4, 36), (38, 30), 1) | (fl & (GX > 21) & ~heart(20, 17.6, 3.6)), ghost=ellipse(20, 15, 14, 15) & ~grow_m(main, 1.2),
                 streaks=rays(20, 14, 13, 19, (-150, -120, -60, -30), 1.6) & ~grow_m(main, 1))
def deadeye():   # Deadeye (Bow Adept, Dex/Hit/Crit): an arrow driven into the centre of a target, fletching quivering
    k = 'cls_マスターアーチ'
    tg = ring(15, 25, 12, 3) | ring(15, 25, 6, 2.6) | circle(15, 25, 2)
    shaft = L([(15, 25), (33, 7)], 2); head = P(rot([(15, 25), (13, 20), (17, 20)], 15, 25, -135)) if False else False
    fl = P([(29, 11), (33, 4), (35, 6.5), (33.5, 9.6)]) | P([(29, 11), (36, 7), (34, 11.2), (31.4, 12.6)])
    main = cut(shaft | fl, tg, 1.2)
    return aicon(k, main, shade=half(tg, (3, 13), (27, 37), 1), ghost=circle(15, 25, 16) & ~grow_m(main, 1.2), streaks=np.any([tline([(38 - 2 * i, -1 + 4 * i), (30 - 2 * i, 7 + 4 * i)], .3, 1.6) for i in range(3)], 0) & ~grow_m(main, 1))
def gauntlet_flame():   # Wrathful Visage (Gauntlets: swaps Str/Mag, follow-up): one armoured fist thrust up, wreathed in flame
    k = '忿怒相'
    fist = rrect(20, 18, 16, 13, 3.6) | ellipse(12.5, 21, 3.6, 4.6)
    knuck = np.any([L([(14 + 4 * i, 12), (14 + 4 * i, 18)], .8) for i in range(1, 4)], 0) | L(bez((12, 21), (17, 23), (23, 21.5)), .9)
    cuff = P([(12.5, 24.5), (27.5, 24.5), (29, 31), (11, 31)]); arm = P([(13, 30.5), (27, 30.5), (28.5, 42), (11.5, 42)])
    fl = flame(9, 12, .95) | flame(31, 11, 1.05) | flame(20, 4, .8)
    main = (fist & ~knuck) | cuff | (arm & ~grow_m(cuff, .7)) | (fl & ~grow_m(fist | cuff, 1))
    return aicon(k, main, shade=half(fist | cuff | arm, (20, 8), (22, 42), 1), deep=cuff & (GY > 28), ghost=ellipse(20, 17, 17, 16) & ~grow_m(main, 1.2))
def prestige_flow():   # Prestige Flow (Avo+40, Atk after a dodge): three ribbons of wind sweeping past, a blade gleaming in their wake
    k = '流気功'
    rib = tline(bez((2, 30), (12, 18), (24, 34), (39, 14)), 1.2, 4.6) | tline(bez((2, 20), (12, 9), (22, 22), (36, 5)), 1, 3.6) | tline(bez((6, 38), (16, 29), (26, 40), (39, 28)), 1, 3)
    sw, sws = blade(19, 30, 34, 12, 3, guard=True)
    main = cut(sw, rib, 1.2)
    return aicon(k, main, shade=sws | (rib & (GY > 28)), ghost=ellipse(20, 22, 18, 15) & ~grow_m(main, 1.2), streaks=star4(33, 8, 4, .25) & ~grow_m(main, .6))
def dragons_descent():   # Dragon's Descent (Bau Lord, Str/Def): a ribbed dragon wing folded for a dive, a lance plunging below it
    k = 'cls_ドラゴンマスター'
    wing = A([[(9, 4)], bez((9, 4), (20, 3), (32, 8), (38, 18)), bez((38, 18), (34, 17), (32, 19), (30, 22)), bez((30, 22), (27, 20), (24, 21), (22, 24)), bez((22, 24), (19, 21), (16, 21), (14, 23)), bez((14, 23), (12, 16), (10, 10), (9, 4))])
    ribs = L(bez((9, 4), (18, 10), (30, 21)), 1) | L(bez((9, 4), (15, 12), (22, 23)), 1) | L(bez((9, 4), (11, 13), (14, 22)), 1)
    lance = L([(20, 22), (13, 38)], 2.6) | P(rot([(16, 39), (13.4, 30), (18.6, 30)], 16, 34, 22)) if False else L([(24, 18), (15, 34)], 2.4) | P([(12.2, 41), (12.6, 32.6), (18.2, 35.2)])
    main = cut(lance, wing & ~ribs, 1.2)
    return aicon(k, main, shade=(wing & ~ribs & (GY > 15)), ghost=ellipse(22, 16, 18, 14) & ~grow_m(main, 1.2),
                 streaks=np.any([tline([(27 + 4 * i, 26), (21 + 4 * i, 40)], .4, 2) for i in range(3)], 0) & ~grow_m(main, 1))
def curse_weaver():   # Curse Weaver (Ovate, Mag/Hit): a needle drawing a glowing thread into a three-looped knot
    k = 'cls_ウァテス'
    knot = np.any([ring(20 + 6 * np.cos(np.radians(a)), 22 + 6 * np.sin(np.radians(a)), 6.4, 2.2) & ~circle(20, 22, 2.4) for a in (-90, 30, 150)], 0)
    needle = P([(31, 4), (33.4, 5.6), (24, 17), (23, 16.6)]) & ~ellipse(31.6, 5.6, .7, 1.4, 40)
    thread = tline(bez((23.6, 16.8), (22, 15), (24, 13), (26, 16)), 1.2, 1.2)
    main = cut(needle, knot, 1.1) | thread & ~grow_m(knot, 1)
    return aicon(k, main, shade=knot & (GY > 25), ghost=circle(20, 22, 15) & ~grow_m(main, 1.2), streaks=star4(8, 8, 3.6, .25) | star4(34, 30, 3, .25))
def arcane_saddle():   # Arcane Saddle (High Savant, Mag/Dex): a saddle seen from the side, stirrup hanging, a star rising above
    k = 'cls_ハイエピタフ'
    seat = A([[(4, 22)], bez((4, 22), (8, 16), (12, 23), (20, 23)), bez((20, 23), (28, 23), (31, 15), (35, 14)), [(36.5, 17)], bez((36.5, 17), (34, 21), (32, 27), (27, 29)), [(10, 29)], bez((10, 29), (6, 28), (4, 26), (4, 22))])
    flap = P([(14, 27), (24, 27), (23, 35), (15, 35)])
    strap = L([(19, 29), (19, 34)], 1.4); stir = ring(19, 37, 3, 1.6) & (GY > 35) | L([(16.2, 37), (21.8, 37)], 1.6)
    main = seat | flap | strap | stir
    return aicon(k, main, shade=flap | (seat & (GY > 25)), ghost=ellipse(20, 24, 17, 12) & ~grow_m(main, 1.2), streaks=star5(20, 9, 5.4, .45) & ~grow_m(main, .6) | star4(33, 6, 2.6, .25))
def beast_tamer():   # Beast Tamer's Grit (Mu: effective vs beasts, counters at any range): a paw print inside a coiled whip
    k = 'ucls_ムウ'
    paw = ellipse(20, 26, 6.6, 5.6) | ellipse(12.4, 18.4, 2.6, 3.2, -20) | ellipse(17.4, 14.6, 2.6, 3.2, -6) | ellipse(23, 14.6, 2.6, 3.2, 6) | ellipse(28, 18.4, 2.6, 3.2, 20)
    whip = tline(arcpts(20, 21, 16, 140, 470, 80), 2.6, .8) | L([(8, 31), (3, 38)], 3)
    main = cut(paw, whip, 1.1)
    return aicon(k, main, shade=half(paw, (10, 12), (30, 32), 1), ghost=circle(20, 21, 12) & ~grow_m(main, 1.2))
def tumblers_exit():   # Tumbler's Exit (Halvin: moves after combat, Crit after a kill): a hatchet with a leaping arc arrow sweeping over it
    k = 'ucls_ハルヴィン'
    ax = handaxe(14, 27, 1.15, -20); axm = ax[0] | ax[1]
    arc = arcarrow(22, 30, 15, 200, 340, 2.8, 5.6)
    main = cut(arc, axm, 1.1)
    return aicon(k, main, shade=ax[2] | half(ax[1], (8, 38), (20, 20), 1), ghost=circle(22, 28, 16) & ~grow_m(main, 1.2),
                 streaks=np.any([tline([(36 + i, 22 + 4 * i), (40 + i, 30 + 4 * i)], .4, 1.6) for i in range(2)], 0))
def legion_shield():   # Legion Shield (Castle Knight: magic damage x0.7): a tall shield, spell sparks breaking off its face
    k = 'ucls_セントリオン'
    sh = A([[(9, 5), (31, 5)], bez((31, 5), (32, 24), (28, 34), (20, 40)), bez((20, 40), (12, 34), (8, 24), (9, 5))])
    rim = sh & ~grow_m(A([[(12.5, 8.5), (27.5, 8.5)], bez((27.5, 8.5), (28.4, 23), (25, 31.6), (20, 36)), bez((20, 36), (15, 31.6), (11.6, 23), (12.5, 8.5))]), 0)
    boss = circle(20, 19, 3.6)
    main = rim | boss | (sh & ~grow_m(sh & ~rim, 0) & False)
    main = sh & ~(grow_m(boss, 1.2) & ~boss) & ~L([(20, 9), (20, 14)], 1.2) & ~L([(20, 24), (20, 35)], 1.2)
    return aicon(k, main, shade=half(sh, (20, 3), (20, 42), 1), ghost=circle(20, 20, 18) & ~grow_m(main, 1.2),
                 streaks=(star4(35, 9, 4, .25) | star4(5, 30, 3.4, .25) | rays(20, 19, 15, 21, (-30, 200, 230, 330), 1.6)) & ~grow_m(main, 1))
def field_tactician():   # Field Tactician (Druid: Res-4 on nearby foes, gambit uses): an eight-pointed compass rose
    k = 'ucls_ティアラ'
    big = np.any([P(rot([(20, 2), (23, 20), (20, 22), (17, 20)], 20, 20, a)) for a in (0, 90, 180, 270)], 0)
    small = np.any([P(rot([(20, 8), (21.8, 19), (20, 20.5), (18.2, 19)], 20, 20, a)) for a in (45, 135, 225, 315)], 0)
    main = big | small & ~grow_m(big, .8) | ring(20, 20, 8.6, 1.6) & ~grow_m(big, .8)
    shade = np.any([P(rot([(20, 2), (23, 20), (20, 20)], 20, 20, a)) for a in (0, 90, 180, 270)], 0)
    return aicon(k, main & ~circle(20, 20, 1.4), shade=shade, ghost=circle(20, 20, 16) & ~grow_m(main, 1.2))
def spirit_breath():   # Spirit Breath (Sentinel: effective vs undead, +10 HP on heals): a spirit flame curling up out of a swirl of breath
    k = 'ucls_ニネ'
    fl = flame(21, 15, 1.25); core = ellipse(21, 19, 2.6, 4)
    swirl = tline(bez((4, 36), (12, 30), (24, 40), (32, 32)), 1, 3.4) | tline(bez((32, 32), (38, 27), (30, 22), (27, 28)), 2.4, 1)
    main = (fl & ~core) | swirl & ~grow_m(fl, 1)
    return aicon(k, main, shade=fl & (GX > 22) & ~core, ghost=ellipse(21, 18, 13, 15) & ~grow_m(main, 1.2), streaks=star4(8, 12, 3.4, .25) | star4(35, 10, 2.8, .25))
def sister_ward():   # Elder Sister's Ward (free heals, no follow-ups taken): a dome of light arching over a small heart
    k = 'ucls_サラン'
    dome = ring(20, 30, 15, 3) & (GY < 30) | L([(3, 30), (37, 30)], 2.4)
    hrt = heart(20, 25, 6.4)
    main = dome | hrt
    return aicon(k, main, shade=half(dome, (20, 10), (20, 32), 1) | hrt & (GX > 20), ghost=circle(20, 28, 12) & (GY < 30) & ~grow_m(main, 1),
                 streaks=rays(20, 30, 18, 23, (-150, -120, -90, -60, -30), 1.8) & ~grow_m(main, 1))
def kings_road():   # King's Road (terrain cost -2, dodges): a road running to the horizon, a crown rising at its end
    k = 'ucls_ペペ'
    road = P([(14, 41), (26, 41), (21.4, 22), (18.6, 22)]); dash = np.any([L([(20, 26 + 5 * i), (20, 28.4 + 5 * i)], .6 + .3 * i) for i in range(3)], 0)
    hills = A([[(-1, 24)], bez((-1, 24), (8, 18), (14, 22), (18.6, 22)), [(21.4, 22)], bez((21.4, 22), (27, 20), (34, 17), (41, 22)), [(41, 25), (-1, 25)]])
    cr = crown(20, 12, .75)
    main = road & ~dash | cr | (hills & ~grow_m(road, .8))
    return aicon(k, main, shade=hills & ~grow_m(road, .8) | half(road, (20, 22), (20, 42), 1) & ~dash, ghost=circle(20, 12, 10) & ~grow_m(main, 1.2),
                 streaks=rays(20, 12, 9, 14, (-160, -120, -60, -20), 1.6) & ~grow_m(main, 1))
def desert_ghost():   # Desert Ghost (Silence on hit, terrain cost -2): a crescent moon over rolling dunes, a veil of sand blowing off the crest
    k = 'ucls_ヌッツォ'
    moon = circle(26, 12, 8) & ~circle(30, 9.4, 7)
    dunes = A([[(-1, 30)], bez((-1, 30), (10, 22), (18, 24), (26, 31)), bez((26, 31), (30, 27), (35, 26), (41, 28)), [(41, 41), (-1, 41)]])
    back = A([[(-1, 33)], bez((-1, 33), (6, 30), (8, 31), (12, 34)), [(12, 41), (-1, 41)]])
    veil = np.any([tline(bez((18, 24.5 - 3 * i), (24, 21 - 3 * i), (30, 23 - 3 * i), (38, 18 - 3 * i)), 1.8, .3) for i in range(2)], 0)
    main = moon | dunes
    return aicon(k, main, shade=dunes & (GY > 32), ghost=circle(26, 12, 12) & ~grow_m(main, 1.2), streaks=veil & ~grow_m(main, .8))
def unstoppable():   # Unstoppable (sure hit, no crits taken): a lance driving through a wall, bricks flying apart
    k = 'ucls_ライサンダー'
    lance = P([(3, 38), (28, 13), (30, 15), (5, 40)]) | P([(26, 11), (39, 2), (32, 17)]) | P([(10, 25), (14, 21), (20, 27), (16, 31)])
    wall = np.any([rrect(30 + 6 * (i % 2), 26 + 6 * (i // 2), 5, 4.6, .6, 15 * (i - 2)) for i in range(5)], 0)
    bits = rrect(35, 9, 3.6, 3, .4, 30) | rrect(26, 5, 3, 2.6, .4, -20) | rrect(37, 19, 2.6, 2.4, .4, 10)
    main = cut(lance, wall | bits, 1.2)
    return aicon(k, main, shade=P([(3, 38), (28, 13), (30, 15), (5, 40)]) & (GY > 26) | wall, ghost=ellipse(22, 20, 17, 17) & ~grow_m(main, 1.2),
                 streaks=np.any([tline([(6 + 3 * i, 30 - 3 * i), (-2 + 3 * i, 38 - 3 * i)], .4, 1.6) for i in range(2)], 0) & ~grow_m(main, 1))
def diva():   # Diva (+2 arts, dodges): a big five-pointed star, a trail of sparkles sweeping after it
    k = 'ucls_マーナ'
    st = star5(23, 18, 13, .45, 8)
    trail = tline(bez((15, 27), (9, 33), (5, 30), (2, 37)), 3, .4)
    main = st
    return aicon(k, main, shade=half(st, (23, 4), (23, 32), 1), ghost=star5(23, 18, 17, .45, 8) & ~grow_m(main, 1),
                 streaks=(trail | star4(8, 24, 3, .25) | star4(5, 40, 2.4, .25) | star4(34, 36, 3.4, .25)) & ~grow_m(main, .8))
def on_a_roll():   # On a Roll (crit +15 dmg, Atk after a kill): a sword ringed by a spinning arrow, a die tumbling in its wake
    k = 'ucls_グザラン'
    sw, sws = blade(12, 34, 30, 8, 3.4)
    spin = arcarrow(20, 21, 15, 120, 400, 2.4, 5)
    die = rrect(32, 33, 9, 9, 1.8, 20) & ~circle(30.4, 31.4, 1.1) & ~circle(33.6, 34.6, 1.1)
    main = cut(sw, spin, 1.1) | die & ~grow_m(sw | spin, 1)
    return aicon(k, main, shade=sws | die & (GX > 32), ghost=circle(20, 21, 12) & ~grow_m(main, 1.2))
def trick_sleeve():   # Trick up the Sleeve (Silence on hit, no durability cost): a playing card tilted, a dagger slipping out behind it
    k = 'ucls_タリムーン'
    card = rrect(17, 22, 17, 24, 2, -12)
    pip = P(rot([(17, 15.5), (21.6, 22), (17, 28.5), (12.4, 22)], 17, 22, -12))
    dg = P(rot([(30, 3), (32.4, 8), (32.4, 23), (27.6, 23), (27.6, 8)], 30, 20, 18)) | L(rot([(25, 23.6), (35, 23.6)], 30, 20, 18), 2) | L(rot([(30, 24), (30, 31)], 30, 20, 18), 2.4)
    main = cut(card & ~pip, dg, 1.2) | (pip & card)
    main = cut(card & ~(grow_m(pip, .9) & ~pip), dg, 1.2)
    return aicon(k, main, shade=half(dg, (30, 2), (30, 34), 1) | (card & (GY > 30)), ghost=rrect(21, 20, 17, 24, 2, 8) & ~grow_m(main, 1.2), streaks=star4(7, 7, 3.4, .25))
def stern_lecture():   # Stern Lecture (Silence on magic hit, no crits taken): an open book, a pointer rapping down on it
    k = 'ucls_クレオブロス'
    book = A([[(3, 26)], bez((3, 26), (10, 23), (16, 24), (20, 27)), bez((20, 27), (24, 24), (30, 23), (37, 26)), [(37, 38)], bez((37, 38), (30, 35.4), (24, 36), (20, 39)), bez((20, 39), (16, 36), (10, 35.4), (3, 38))])
    lines = np.any([L(bez((6, 29 + 3 * i), (11, 27 + 3 * i), (17, 29.6 + 3 * i)), .7) | L(bez((23, 29.6 + 3 * i), (29, 27 + 3 * i), (34, 29 + 3 * i)), .7) for i in range(2)], 0)
    rod = L([(10, 3), (24, 23)], 2.4) | circle(9.6, 2.6, 1.8)
    main = cut(rod, book & ~lines & ~L([(20, 27), (20, 39)], .9), 1.2)
    return aicon(k, main, shade=book & (GX > 20), ghost=ellipse(20, 30, 18, 10) & ~grow_m(main, 1.2), streaks=rays(25, 24, 3, 9, (-70, -40, -10), 1.4) & ~grow_m(main, 1))
def sages_riddle():   # Sage's Riddle (halves foe Hit, Res to allies): a large question mark, a sparkle where its dot should be
    k = 'ucls_ミュソン'
    q = tline(np.concatenate([arcpts(20, 13, 8, 190, 400, 40), bez((27.5, 16), (24, 19), (20, 21), (20, 27))]), 4.4, 4)
    main = q | star4(20, 34, 5, .3)
    return aicon(k, main, shade=half(q, (12, 3), (28, 27), 1), ghost=circle(20, 18, 15) & ~grow_m(main, 1.2), streaks=star4(33, 30, 2.6, .25) | star4(7, 27, 2.2, .25))
def prayer_chant():   # Prayer Chant (Res to all allies): a beamed pair of notes under a halo, light falling from it
    k = '祈りの歌'
    halo = ring(20, 7, 8.4, 2.2) & ~ellipse(20, 7, 5.6, 1.2) if False else (ellipse(20, 7, 10, 3.4) & ~ellipse(20, 7, 7.4, 1.6))
    heads = ellipse(12.6, 33, 4.4, 3.4, -22) | ellipse(28, 30, 4.4, 3.4, -22)
    stems = L([(16.4, 32), (16.4, 15)], 2.2) | L([(31.8, 29), (31.8, 12)], 2.2)
    beam = P([(15.3, 14), (32.9, 11), (32.9, 15.6), (15.3, 18.6)])
    main = heads | stems | beam | halo
    return aicon(k, main, shade=half(heads | stems | beam, (14, 10), (30, 38), 1), ghost=circle(22, 22, 15) & ~grow_m(main, 1.2),
                 streaks=rays(20, 7, 6, 12, (150, 120, 60, 30), 1.4) & ~grow_m(main, 1))
def unbroken_core():   # Unbroken Core (survive a lethal hit at 1 HP): a cut gem with a crack through it that still holds together
    k = '不壊の核'
    gem = P([(10, 13), (16, 7), (24, 7), (30, 13), (20, 35)])
    facets = L([(10, 13), (30, 13)], .9) | L([(16, 7), (14.4, 13), (20, 35)], .7) | L([(24, 7), (25.6, 13), (20, 35)], .7)
    crack = L([(19, 7), (21.4, 14), (18.6, 20), (21.2, 27), (20, 33)], 1.1)
    main = gem & ~facets & ~crack
    return aicon(k, main, shade=P([(20, 13), (30, 13), (20, 35)]) | P([(24, 7), (30, 13), (25.6, 13)]), ghost=circle(20, 19, 15) & ~grow_m(main, 1.2),
                 streaks=rays(20, 19, 15, 20, (-150, -110, -70, -30, 200, 340), 1.6) & ~grow_m(main, 1))
def flawless_plan():   # Flawless Plan (attacking first: Hit/Crit): a bold check mark sweeping up out of a ring, a sparkle at its tip
    k = '万全'
    chk = tline([(7, 21), (16, 31), (35, 6)], 5.4, 3.6)
    rg = ring(20, 22, 14, 2) & ~grow_m(chk, 1.2)
    main = chk | rg
    return aicon(k, main, shade=half(chk, (7, 21), (35, 6), 1) | rg & (GY > 26), ghost=circle(20, 22, 16) & ~grow_m(main, 1.2), streaks=star4(35, 5, 4.6, .25) & ~grow_m(chk, .4))
def kings_retinue():   # King's Retinue (Crit near allies, Dex): a crown with two daggers crossed beneath it like an escort
    k = 'ucls_ダヤン'
    cr = crown(20, 13, 1.05)
    d1 = P(rot([(20, 13), (22, 18), (22, 34), (18, 34), (18, 18)], 20, 28, 35)) | L(rot([(15, 34.6), (25, 34.6)], 20, 28, 35), 2) | L(rot([(20, 35), (20, 41)], 20, 28, 35), 2.4)
    d2 = P(rot([(20, 13), (22, 18), (22, 34), (18, 34), (18, 18)], 20, 28, -35)) | L(rot([(15, 34.6), (25, 34.6)], 20, 28, -35), 2) | L(rot([(20, 35), (20, 41)], 20, 28, -35), 2.4)
    main = cut(cr, cut(d1, d2, 1.1), 1.2)
    return aicon(k, main, shade=d2 & ~grow_m(cr, 1.2) | half(cr, (20, 2), (20, 22), 1), ghost=circle(20, 14, 12) & ~grow_m(main, 1.2))
def augury():   # Augury (halves foe Hit): a crystal ball on a claw stand, a star glinting inside
    k = '預兆'
    ball = circle(20, 17, 12); inner = circle(20, 17, 10)
    stand = P([(11, 29), (29, 29), (32, 36), (8, 36)]) | rrect(20, 38, 26, 4, 1.2)
    main = (ball & ~inner) | stand | (star4(20, 17, 6.4, .25) & inner) | (ellipse(15, 12, 2.6, 1.6, -40) & inner)
    return aicon(k, main, shade=half(ball & ~inner, (8, 5), (32, 29), 1) | stand & (GX > 20), ghost=inner & ~grow_m(main, .9),
                 streaks=rays(20, 17, 14, 19, (-150, -110, -70, -30), 1.6) & ~grow_m(main, 1))
def puppet_strings():   # Puppet Strings (Confusion on magic hit): a puppeteer's cross bar, its strings dropping into a spiral of confusion
    k = '傀儡糸'
    bar = L([(7, 9), (33, 9)], 3) | L([(20, 3), (20, 16)], 3) | circle(20, 3.4, 2)
    strings = L([(8, 10), (11, 26)], .7) | L([(32, 10), (29, 26)], .7) | L([(20, 16), (20, 26)], .7)
    spiral = tline(np.array([(20 + (1.5 + .62 * t) * np.cos(t), 31 + (1.5 + .62 * t) * np.sin(t)) for t in np.linspace(0, 4 * np.pi, 120)]), 1.4, 2.6)
    main = bar | strings | spiral
    return aicon(k, main, shade=half(bar, (20, 0), (20, 20), 1) | spiral & (GX > 22), ghost=circle(20, 30, 12) & ~grow_m(main, 1.2))
def beckoners_embrace():   # Beckoner's Embrace (full heal on a kill, Shift on magic hit): two arms curving round a heart, drawing it in
    k = 'ucls_ライラー'
    al = tline(bez((3, 40), (2, 26), (8, 14), (18, 11)), 6, 3); ar = tline(bez((37, 40), (38, 26), (32, 14), (22, 11)), 6, 3)
    hrt = heart(20, 25, 8)
    main = al | ar | hrt & ~grow_m(al | ar, 1)
    return aicon(k, main, shade=ar | hrt & (GX > 20), ghost=circle(20, 24, 13) & ~grow_m(main, 1.2), streaks=star4(20, 4, 3.4, .25))
DESIGNS = [('氷鏡の加護', frozen_mirror), ('cls_ジ・エターナル', undying_might), ('cls_マスターアーチ', deadeye), ('忿怒相', gauntlet_flame),
           ('流気功', prestige_flow), ('cls_ウァテス', curse_weaver), ('cls_ハイエピタフ', arcane_saddle),
           ('ucls_ムウ', beast_tamer), ('ucls_ハルヴィン', tumblers_exit), ('ucls_セントリオン', legion_shield), ('ucls_ティアラ', field_tactician),
           ('ucls_ニネ', spirit_breath), ('ucls_サラン', sister_ward), ('ucls_ペペ', kings_road), ('ucls_ヌッツォ', desert_ghost),
           ('ucls_ライサンダー', unstoppable), ('ucls_マーナ', diva), ('ucls_グザラン', on_a_roll), ('ucls_タリムーン', trick_sleeve),
           ('ucls_クレオブロス', stern_lecture), ('ucls_ミュソン', sages_riddle), ('祈りの歌', prayer_chant), ('不壊の核', unbroken_core),
           ('万全', flawless_plan), ('ucls_ダヤン', kings_retinue), ('預兆', augury), ('傀儡糸', puppet_strings), ('ucls_ライラー', beckoners_embrace)]
# ---- bonds / personals (named backgrounds, as their designs had)
def giants3():   # Giant Hunters: a giant's horned helm looming over two spears crossed and thrust up at it
    helm = A([[(8, 18)], bez((8, 18), (8, 6), (32, 6), (32, 18)), [(32, 22), (8, 22)]])
    horns = tline(bez((9, 13), (3, 10), (2, 4), (4, 0)), 3.6, 1) | tline(bez((31, 13), (37, 10), (38, 4), (36, 0)), 3.6, 1)
    eyes = P([(12, 15), (18, 15), (17.4, 17.6), (12.6, 17.6)]) | P([(22, 15), (28, 15), (27.4, 17.6), (22.6, 17.6)])
    s1, s1s = blade(6, 42, 30, 20, 2.6, False); s2, s2s = blade(34, 42, 10, 20, 2.6, False)
    sp = cut(s1, s2, 1)
    main = cut(sp, (helm | horns) & ~eyes, 1.2)
    return vicon('amber', main, shade=s1s | s2s | helm & (GX > 20), ghost=ellipse(20, 14, 18, 12) & ~grow_m(main, 1.2), streaks=rays(20, 26, 4, 8, (60, 120), 1.4) & ~grow_m(main, 1))
def counter3():   # Counterplot: a sword with a curved arrow looping round its point and turning back on the foe
    sw, sws = blade(8, 36, 30, 8, 3.4)
    arc = arcarrow(22, 18, 14, -20, 250, 2.6, 5.6)
    main = cut(sw, arc, 1.2)
    return vicon('brown', main, shade=sws | arc & (GY > 20), ghost=circle(22, 18, 10) & ~grow_m(main, 1.2), streaks=star4(30, 8, 4, .25) & ~grow_m(sw, .5))
def muse3():   # Capricious Muse: a pinwheel on a stick, spinning, wind curling past it
    blades = np.any([P(rot([(20, 16), (20, 1), (32, 6)], 20, 16, a)) for a in (0, 90, 180, 270)], 0)
    stick = L([(20, 30), (20, 42)], 2.4); pin = circle(20, 16, 1.8)
    main = blades & ~grow_m(pin, .6) | pin | stick & ~grow_m(blades, .8)
    shade = np.any([P(rot([(20, 16), (25, 4), (32, 6)], 20, 16, a)) for a in (0, 90, 180, 270)], 0)
    wind = tline(bez((2, 30), (8, 24), (14, 34), (19, 28)), .4, 1.8) | tline(bez((24, 34), (30, 28), (34, 38), (40, 30)), 1.8, .4) | tline(arcpts(20, 15, 15, 200, 250), .4, 1.6) | tline(arcpts(20, 15, 15, 20, 70), .4, 1.6)
    return vicon('aqua', main, shade=shade, ghost=circle(20, 15, 15) & ~grow_m(main, 1.2), streaks=wind & ~grow_m(main, 1))
def tumble3():   # Acrobat's Tumble: a figure tucked into a somersault, a looping arrow carrying it round
    head = circle(12, 25, 3.8)
    body = tline(bez((14.5, 21), (17, 15), (21, 13), (24, 13)), 4.6, 3.6)
    legs = tline(bez((24, 13), (30, 12), (32, 17), (30, 22)), 3.4, 2.6) | tline(bez((30, 22), (28.5, 24.5), (26, 25)), 2.6, 2.2)
    arm = tline(bez((17, 17), (22, 20), (24, 24)), 2.2, 1.6)
    fig = head | body | legs | arm
    loop = arcarrow(21, 21, 17, 40, 300, 2.4, 5.4) & ~grow_m(fig, 1.2)
    main = fig | loop
    return vicon('streak', main, shade=half(fig, (20, 6), (22, 30), 1) | loop & (GY > 30), ghost=circle(21, 21, 12) & ~grow_m(main, 1.2))
def encore5():   # Improvised Encore: a curved dancer's blade sweeping up, a ribbon streaming from its hilt in a loop
    sab = A([[(9, 33), (12, 36)], bez((12, 36), (22, 30), (30, 20), (34, 4)), bez((34, 4), (24, 16), (17, 25), (9, 33))])
    hilt = L([(10, 35), (5, 40)], 2.6) | L([(7, 30), (14, 37)], 2.2)
    rib = tline(bez((6, 39), (2, 30), (12, 22), (8, 14)), 2, .5) | tline(bez((6, 39), (14, 42), (22, 40), (28, 36)), 1.8, .4)
    main = sab | hilt | rib & ~grow_m(sab | hilt, 1)
    return vicon('magenta', main, shade=A([[(12, 36)], bez((12, 36), (22, 30), (30, 20), (34, 4)), bez((34, 4), (26, 18), (19, 28), (11, 34.6))]) | rib & (GX > 10),
                 ghost=ellipse(20, 22, 16, 16) & ~grow_m(main, 1.2), streaks=(star4(30, 26, 3.6, .25) | star4(18, 9, 2.8, .25)) & ~grow_m(main, .6))
def retreat3():   # Raider's Retreat: a horseshoe, a bold arrow swinging back past it, dust kicked up behind
    shoe = ring(24, 20, 10, 4.2) & ~P([(16, 28), (32, 28), (32, 42), (16, 42)]) & ~P([(19, 32), (29, 32), (24, 18)]) if False else (ring(24, 20, 10, 4.2) & (GY < 25)) | P([(14, 20), (18.2, 20), (17.4, 31), (13.6, 31)]) | P([(29.8, 20), (34, 20), (34.4, 31), (30.6, 31)])
    nails = np.any([circle(24 + 10 * np.cos(np.radians(a)), 20 + 10 * np.sin(np.radians(a)), .8) for a in (-160, -120, -60, -20)], 0)
    ar = tline(bez((38, 38), (28, 40), (14, 40), (8, 35)), 2.6, 2.6) | P([(2, 33), (11, 30), (9, 39)])
    main = shoe & ~nails | ar & ~grow_m(shoe, 1)
    return vicon('streak', main, shade=half(shoe, (14, 10), (34, 30), 1), ghost=circle(24, 20, 14) & ~grow_m(main, 1.2),
                 streaks=np.any([tline([(30 + 3 * i, 32 - 2 * i), (38 + 3 * i, 30 - 2 * i)], .3, 1.6) for i in range(3)], 0) & ~grow_m(main, 1))
def warfan3():   # Grand Fan Discipline: an iron war fan fully open, ribs gathering into a handle, its edge honed
    fan = P(np.concatenate([[(20, 34)], arcpts(20, 34, 30, 200, 340, 60)]))
    hollow = circle(20, 34, 9)
    ribs = np.any([L([(20 + 9 * np.cos(np.radians(a)), 34 + 9 * np.sin(np.radians(a))), (20 + 28 * np.cos(np.radians(a)), 34 + 28 * np.sin(np.radians(a)))], .8) for a in range(218, 340, 18)], 0)
    edge = ring(20, 34, 26.5, 1.2) & fan
    handle = P([(17, 33), (23, 33), (21.6, 42), (18.4, 42)]) | circle(20, 34, 3)
    main = (fan & ~hollow & ~ribs & ~edge) | handle
    return vicon('red', main, shade=fan & (GX > 20) & ~hollow, ghost=circle(20, 30, 16) & ~grow_m(main, 1.2), streaks=star4(35, 7, 3.6, .25) | star4(4, 9, 2.8, .25))
PERS = [('Giant Hunters', giants3), ('Counterplot', counter3), ('Capricious Muse', muse3), ("Acrobat's Tumble", tumble3), ('Improvised Encore', encore5),
        ("Raider's Retreat", retreat3), ('Grand Fan Discipline', warfan3)]
if __name__ == '__main__':
    import bc7view
    from bntxmerge import unsarc, textures
    from install import tex_name
    import vdesigns, personals, bonds
    OLD = dict(personals.DESIGNS); OLD.update(dict(bonds.DESIGNS))
    def before(kk):   # shipped look: the REDRAW design if it has one, else the restyled old design
        if kk in INV: return shipped(kk)
        shipped('氷鏡の加護')
        for pre, D in (('B', bonds.DESIGNS), ('P', personals.DESIGNS)):
            for i, (n, f) in enumerate(D):
                if n == kk: return np.array(_T['_dec'](_T['IconRD_%s%02d^q' % (pre, i)]), float)
    ALL = (PERS if 'p' in sys.argv[2:] else DESIGNS)
    per = len(ALL); C = [[(40, 40, 48, 255)] * (44 * per) for _ in range(88)]
    for c, (kk, f) in enumerate(ALL):
        for r, im in enumerate((np.clip(np.round(np.asarray(before(kk), float)), 0, 255), np.clip(np.round(np.asarray(f(), float)), 0, 255))):
            for y in range(40):
                for x in range(40): al = im[y, x, 3] / 255; C[r * 44 + y][c * 44 + x] = tuple(int(im[y, x, j] * al + 40 * (1 - al)) for j in range(3)) + (255,)
    bc7view.png(sys.argv[1], C, 3); print(per)

