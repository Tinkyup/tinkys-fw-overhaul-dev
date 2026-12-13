"""Aim (瞄准) stance, 2026-12-13 (owner: "aim also does not keep the bow draw stance").
A unit with the Aim status holds the bow drawn on the map and in the R3 close-up: a loop clip cut from the hold part of
the set's own bow Charge clip (the draw the Aim command already plays as its BMAP motion), in the AnimSet column
GambitLoop (empty on every W4 row; p1rec/aim_stance.py), which stance_idle_code.py / closeup_stance_code.py return
for SID_[e]FW_狙い[効果].
Segments (2026-12-13 second cut; owner screenshot "the arrow should be on the bow": the Charge hold was a crouch with the
arrow pointing down): the full draw of the set's own W4 AttackS1 clip, where the summed joint rotation change per frame stays
low between the draw and Signal_Shoot (FA shoot 40, MA 40, FC / MC 35; read 2026-12-13):
  FA 28..38   MA 27..37   FC 22..35   MC 22..35   (mounted: rider FSKA 0 and mount FSKA 1 cut the same way)
played forward at half speed and back (pingpong), so the loop ends on its first frame (no seam).
File: the set's own W4 IdleLoop is the base (same rig, same name length, the game loops idle-type slots itself).
Every bone comes from the Charge clip (same rig, so the bow / arrow locators follow the draw); over the last SEAM frames
the pose is cross-faded (slerp) back to the segment's first frame, so the loop has no pop. Event file: the idle's user
data and m_duration = segment length; no sounds (a looping map idle would replay them).
usage: FW_ANIM=<romfs Animation dir> python3 aim_draw.py <out dir>"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bfres import load, fskas, ext_files
from crit_jump import comps, e2q, q2m, slerp, m2e, smooth
from repair_forge import TGT, build1
import bake_clip

GAME = os.environ.get('FW_ANIM', '/mnt/user-data/uploads/131072/romfs/Animation/')
SEAM = 8
JOBS = {'FA': (28, 38), 'MA': (27, 37), 'FC': (22, 35), 'MC': (22, 35)}   # AttackS1 full draw, before Signal_Shoot (40 / 35)
SRC = 'AttackS1'

def pingpong(s, e):   # s..e at half speed, then back: ends on the first frame, so the loop needs no seam
    f = [s + 0.5 * k for k in range(2 * (e - s) + 1)]
    return f + f[-2::-1]

def event_text(d):
    return [d[o:o + s].decode() for _, o, s in ext_files(d) if b'm_duration' in d[o:o + s]][0]

def cut(I, G, fi, s, e):
    ib = fskas(I)[fi].bones; gb = {b.name: b for b in fskas(G)[fi].bones}; out = {}
    seq = pingpong(s, e); L = len(seq) - 1
    for b in ib:
        n = b.name; src = (G, gb[n]) if n in gb else (I, b)
        a0 = comps(*src, s); qa0 = e2q(a0[0x20], a0[0x24], a0[0x28])
        S = {t: [] for t in TGT}; prev = None
        for k in range(L + 1):
            c1 = comps(*src, seq[k]); q1 = e2q(c1[0x20], c1[0x24], c1[0x28])
            w = 0.0
            v = {t: (1 - w) * c1[t] + w * a0[t] for t in TGT}; q = slerp(q1, qa0, w)
            eu = m2e(q2m(q), prev if prev else (v[0x20], v[0x24], v[0x28])); prev = eu
            for t in TGT[:6]: S[t].append(v[t])
            for t, x in zip((0x20, 0x24, 0x28), eu): S[t].append(x)
        out[n] = S
    return out, [b.name for b in ib if b.name not in gb]

def ev(I, L):
    ud = re.search(r'"m_UserDataSize"\s*:\s*(\d+),\s*"m_pUserData":\[([^\]]*)\]', event_text(I))
    return '{"m_name":"<noname>","m_duration":%d,"m_isLoop":false,"m_UserDataSize":%s,"m_pUserData":[%s]}' % (
        L, ud.group(1), re.sub(r'\s', '', ud.group(2)))

if __name__ == '__main__':
    OUT = sys.argv[1]
    for sx, (s, e) in JOBS.items():
        base = 'AB/999%s/W4/AB_999%s_W4_IdleLoop' % (sx, sx); src = 'AB/999%s/W4/AB_999%s_W4_%s' % (sx, sx, SRC)
        I = load(GAME + base + '.bfres.zst'); G = load(GAME + src + '.bfres.zst')
        name = 'AB_999%s_W4_DrawLoop' % sx; od = os.path.join(OUT, '999%s' % sx, 'W4'); os.makedirs(od, exist_ok=True)
        op = os.path.join(od, name + '.bfres.zst')
        if len(fskas(I)) == 1:
            R, miss = cut(I, G, 0, s, e)
            r = build1(GAME + base + '.bfres.zst', op, 'AB_999%s_W4_IdleLoop' % sx, name, R, ev(I, len(pingpong(s, e)) - 1))
        else:
            R, miss = cut(I, G, 0, s, e); M, miss2 = cut(I, G, 1, s, e); miss += miss2
            r = bake_clip.build(GAME + base + '.bfres.zst', op, 'AB_999%s_W4_IdleLoop' % sx, name, R, M, ev(I, len(pingpong(s, e)) - 1))
        print(name, r, 'frames', len(pingpong(s, e)) - 1, 'bones kept from the idle (not in the source clip):', miss)
