"""The 8 pilot designs (redesign.py, owner: "Pilot looks good") keyed by inventory family. Song of Passion is not in the
inventory: SID_FW_熱狂の歌（マーナ） shows vanilla's own icon for that song (IconBlazeArts_HellPoint, as SID_熱狂の歌), so it
is not a borrowed icon.
Style pass (owner 2026-12-06, "match the base game's icons"): Quartermaster's infinity sign (a modern pictogram) becomes a
feather crossing the sword (weight halved); Puppet Strings, a map-status glyph with no background, gets a skill-icon
background and a cream figure. The other five already read like base-game icons and are kept as redesign.py draws them."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *
def dil(m, px):
    m = m.copy()
    for _ in range(int(round(px * SS))):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def over(base, top, gap=1.2): return (base & ~dil(top, gap)) | top
def rrect(cx, cy, w, h, r, deg=0):
    pts = []
    for (qx, qy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for t in np.radians(np.linspace(a0, a0 + 90, 8)): pts.append((cx + qx + r * np.cos(t), cy + qy + r * np.sin(t)))
    return rot(pts, cx, cy, deg)

def d_quartermaster2():    # Ursula: durability cost 0, Wt halved -> sword crossed with a quill feather (blue)
    img = clean_bg(src('IconSkill_SID_業師'), CREAM, 'adiag')
    R = lambda p: rot(p, 20, 20, -45)
    S = poly(R([(20, 0), (23.6, 4.5), (23.4, 24), (16.6, 24), (16.4, 4.5)])) | poly(R(rrect(20, 25.6, 16, 3.2, 1.3)))
    S |= line(R([(20, 27), (20, 33)]), 3.2) | circle(*R([(20, 34.8)])[0], 2.3)
    fuller = line(R([(20, 5), (20, 22)]), 1.0)
    Fp = lambda p: rot(p, 20, 20, 45)
    feather = poly(Fp(np.concatenate([bez((20, 30), (9.5, 22), (10, 8), (21, -0.5)), bez((21, -0.5), (30, 8), (29.5, 22), (20, 30))])))
    quill = line(Fp([(20, 30), (20, 39)]), 1.8)
    barbs = line(Fp([(20, 2), (20, 30)]), 1.0)
    for y, d in ((8, 1), (13, -1), (18, 1), (23, -1)):
        barbs |= line(Fp([(20, y), (20 + 10 * d, y - 4.5)]), 1.1)
    Fm = (feather & ~barbs) | quill
    sp = star4(33, 33, 4, 0.22)
    img = paint(img, down(Fm & ~dil(S, 1.2)), CREAM)
    img = paint(img, down((S & ~fuller) | sp), CREAM)
    return img

def d_puppet_strings2():   # Lyrah: magic hits inflict Confusion -> marionette dangling from a control cross
    # background and frame: vanilla IconSkill_SID_剣術ＬＶ１ (navy), sword and level badge cleaned out; the source texture
    # (OnMap_IconBadStatus_Confusion) is a map status glyph with no background, owner: match the other icons' background.
    a = src('IconSkill_SID_剣術ＬＶ１'); a = a.copy(); a[24:39, 24:39, :3] = CREAM
    img = clean_bg(a, CREAM, 'ring', thr=90, grow=3)
    bar = line([(4, 6), (36, 6)], 4.0) | line([(20, -1), (20, 13)], 4.0) | circle(4.5, 6, 2.4) | circle(35.5, 6, 2.4)
    grain = line([(9, 6), (16, 6)], 0.9) | line([(24, 6), (31, 6)], 0.9)
    head = circle(20, 19.5, 4.4)
    torso = poly([(16, 24.5), (24, 24.5), (25, 32.5), (15, 32.5)])
    arms = line([(16, 25.5), (11, 21), (8, 14)], 2.8) | line([(24, 25.5), (29, 21), (32, 14)], 2.8)
    legs = line([(17.5, 32.5), (15.5, 37), (12, 41)], 3.0) | line([(22.5, 32.5), (25, 36.5), (27, 41)], 3.0)
    joints = circle(11, 21, 0.9) | circle(29, 21, 0.9) | circle(15.5, 37, 0.9) | circle(25, 36.5, 0.9) | line([(16, 28.5), (24, 28.5)], 1.0)
    strings = line([(5, 8), (8, 14)], 1.0) | line([(35, 8), (32, 14)], 1.0) | line([(20, 13), (20, 15.5)], 1.0)
    face = circle(18.4, 19, 0.7) | circle(21.6, 19, 0.7)
    P = head | torso | arms | legs
    img = paint(img, down(strings), CREAM, 0.85)
    img = paint(img, down((bar & ~grain) | (P & ~joints)), CREAM)
    img = paint(img, down(star4(33, 30, 4, 0.22)), CREAM)
    return img

DESIGNS = [('cls_ソードマスター', d_edge_mastery), ('cls_カラドリオス', d_healing_wings), ('ucls_オルヘル', d_divinium_plating),
           ('ucls_ウーシュラ', d_quartermaster2), ('ucls_シロッコ', d_whirlwind), ('献潮', d_devoted_tide), ('傀儡糸', d_puppet_strings2)]
