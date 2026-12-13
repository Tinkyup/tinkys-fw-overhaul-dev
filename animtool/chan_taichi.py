"""Channel (凝神) stance: the event clip TaiChiLoop turned into an AB loop clip for the close-up / map idle slot.

Output (2026-12-13, owner asked for a fitting Channel stance instead of the guard stance):
  AB_999FA_W0_ChanLoop  <- AE_999F_TaiChiLoop, all 1324 frames
  AB_999MA_W0_ChanLoop  <- AE_999M_TaiChiLoop, all 1313 frames
The AnimSet's otherwise unused (on foot) "StrokeLoop" column points at these (animset_chan.py), stance_idle_code.py
returns StrokeLoop for a unit with the Channel status, and closeup_stance_code.py turns the close-up idle into it.
File: the unit's own AB_999xA_W0_IdleLoop is the base (same skeleton plus Loc_L_Shield2, same name length, one FSKA,
FSKA flags 0x1204 like every vanilla loop clip: the game loops IdleLoop-type slots itself, m_isLoop false).
Pose: every skeleton bone from the Tai Chi clip; over the last SEAM frames it is cross-faded (slerp) to the clip's own
frame 0, so the loop has no pop. Locators the game hangs things on (left weapon, shields, quiver, bird, centre,
cameras, reserve) stay at the idle's frame-0 values; bones the AE skeleton lacks (Loc_L_Shield2) too.
Event file: the idle's user data, m_duration = clip length, and the Tai Chi clip's Signal_Facial keys (eyes closed
in the slow parts). Its cloth-rustle sounds are left out (a looping map idle would rustle all the time).
usage: python3 chan_taichi.py <out dir>"""
import sys, os, re
sys.path.insert(0, '/home/claude/animtool')
from bfres import load, fskas, ext_files
from crit_jump import comps, e2q, q2m, slerp, m2e, smooth
from repair_forge import TGT, KEEP_IDLE, build1

GAME = os.environ.get('FW_ANIM', '/mnt/user-data/uploads/131072/romfs/Animation/')
SEAM = 60
JOBS = {
    'F': dict(base='AB/999FA/W0/AB_999FA_W0_IdleLoop', src='AE/999F/AE_999F_TaiChiLoop', name='AB_999FA_W0_ChanLoop'),
    'M': dict(base='AB/999MA/W0/AB_999MA_W0_IdleLoop', src='AE/999M/AE_999M_TaiChiLoop', name='AB_999MA_W0_ChanLoop'),
}

def event_text(d):
    return [d[o:o + s].decode() for _, o, s in ext_files(d) if b'm_duration' in d[o:o + s]][0]

def tracks(J):
    I = load(GAME + J['base'] + '.bfres.zst'); G = load(GAME + J['src'] + '.bfres.zst')
    ib = {b.name: b for b in fskas(I)[0].bones}; gb = {b.name: b for b in fskas(G)[0].bones}
    L = int(round(float(re.search(r'"m_duration"\s*:\s*([\d.]+)', event_text(G)).group(1))))
    out = {}; info = {'missing_in_src': [], 'kept_idle': []}
    for b in fskas(I)[0].bones:
        n = b.name; c0 = comps(I, ib[n], 0); q0 = e2q(c0[0x20], c0[0x24], c0[0x28])
        idle_only = bool(KEEP_IDLE.search(n)) or n not in gb
        if n not in gb: info['missing_in_src'].append(n)
        elif idle_only: info['kept_idle'].append(n)
        S = {t: [] for t in TGT}; prev = None
        if not idle_only:
            g0 = comps(G, gb[n], 0); qg0 = e2q(g0[0x20], g0[0x24], g0[0x28])
        for f in range(L + 1):
            if idle_only: v = c0; q = q0
            else:
                c1 = comps(G, gb[n], f); q1 = e2q(c1[0x20], c1[0x24], c1[0x28])
                w = smooth((f - (L - SEAM)) / SEAM) if f > L - SEAM else 0.0
                v = {t: (1 - w) * c1[t] + w * g0[t] for t in TGT}
                q = slerp(q1, qg0, w)
            e = m2e(q2m(q), prev if prev else (v[0x20], v[0x24], v[0x28])); prev = e
            for t in TGT[:6]: S[t].append(v[t])
            for t, x in zip((0x20, 0x24, 0x28), e): S[t].append(x)
        out[n] = S
    return out, info, I, G, L

def event_json(I, G, L):
    ud = re.search(r'"m_UserDataSize"\s*:\s*(\d+),\s*"m_pUserData":\[([^\]]*)\]', event_text(I))
    js = '{"m_name":"<noname>","m_duration":%d,"m_isLoop":false,"m_UserDataSize":%s,"m_pUserData":[%s]' % (
        L, ud.group(1), re.sub(r'\s', '', ud.group(2)))
    fac = []
    for m in re.finditer(r'"Signal_Facial"\s*:\s*\{([^{}]*)\}', event_text(G)):
        fr = float(re.search(r'"Frame"\s*:\s*([\d.]+)', m.group(1)).group(1))
        ex = int(re.search(r'"ExpressionType"\s*:\s*(\d+)', m.group(1)).group(1))
        if fr <= L - SEAM: fac.append((fr, ex))
    for fr, ex in fac: js += ',"Signal_Facial":{"Frame":%g,"ExpressionType":%d}' % (fr, ex)
    return js + '}', fac

if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for s, J in JOBS.items():
        T, info, I, G, L = tracks(J); js, fac = event_json(I, G, L)
        r = build1(GAME + J['base'] + '.bfres.zst', os.path.join(OUT, J['name'] + '.bfres.zst'), J['base'].split('/')[-1], J['name'], T, js)
        print(J['name'], r, 'frames', L, 'facial', fac, info)
