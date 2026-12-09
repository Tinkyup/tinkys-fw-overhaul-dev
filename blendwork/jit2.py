"""Twitch check, animated (owner 2026-12-09: "some models have twitching issues"). The game's cloth step (gcloth / pycloth, 60 Hz) is run
through the clip frame by frame, 2 steps per 30 fps frame, carrying particle state; the first frame is settled (400 steps). Twitch score per
group = mean |second difference| of the particles (m / frame^2) minus that of their bones, i.e. motion the animation itself doesn't have.
Source body vs written copy, same looks.  usage: jit2.py [new-name ...]"""
import sys, re, json, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import numpy as np, pycloth, survey
from gcloth import gsettle, gcols, groups, udm
_orig = pycloth.run; ST = {'i': 0, 'S': [], 'first': True, 'rec': []}
def _run(N, steps, par, left, chi, right, bone, rx, rad, fric, cap, damp, stiff, grav, C, P, Pv):
    i = ST['i']; ST['i'] += 1
    if ST['first']: P = _orig(N, 400, par, left, chi, right, bone, rx, rad, fric, cap, damp, stiff, grav, C, P, Pv); ST['S'].append([[list(p) for p in P], [list(p) for p in Pv]])
    else:
        P0, Pv0 = ST['S'][i]; P = [list(p) for p in P0]; Pv = [list(p) for p in Pv0]
        P = _orig(N, 2, par, left, chi, right, bone, rx, rad, fric, cap, damp, stiff, grav, C, P, Pv); ST['S'][i] = [[list(p) for p in P], [list(p) for p in Pv]]
    ST['rec'].append((i, np.array(P), np.array(bone), [k for k in range(N) if par[k] >= 0])); return P
pycloth.run = _run
def anim(a):
    key, body, clip = a[:3]; ex = a[3] if len(a) > 3 else {}; L = dict(survey.D['looks'][key]); b = survey.B_(body); o = survey.step1(body); U = udm(b); G = groups(b)
    for k_, v_ in ex.get('ovr', {}).items(): o.setdefault(k_, {}).update(v_)
    for k_ in ('馬モデル',):
        if isinstance(L.get(k_), str): L[k_] = None if L[k_] == 'null' else L[k_].split('(')[0]
    mt = survey.B_(L['馬モデル']) if L.get('馬モデル') else None
    for g, js in G.items():
        r = sorted(js)[0][2]; x = b.par[r]; sk = False
        while x:
            if re.search('Skir|Apro', x): sk = True
            x = b.par[x]
        if not sk: q = list(U[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o.setdefault(r, {})['cloth_param2'] = [q[0], q[1], 1.]
    c = survey.clipf(survey.sets_of(L.get('anim')), key[2], clip)
    if c is None: return None
    d, A, M = c; ST.update(i=0, S=[], first=True, rec=[]); frames = []
    for f in range(A.frames):
        ST['i'] = 0; ST['rec'] = []; Wr = b.pose(d, A, f); Wm = mt.pose(d, M, f) if (mt and M is not None) else None
        if ex.get('Q'): Wr = survey.applyQ(b, Wr, ex['Q'])
        gsettle(b, Wr, gcols(b, Wr, ex.get('bcol', {})), gcols(mt, Wm) if Wm is not None else [], pat='.', ovr=o); ST['first'] = False; frames.append(ST['rec'])
    out = []
    for i in range(len(frames[0])):
        P = np.array([fr[i][1] for fr in frames]); B = np.array([fr[i][2] for fr in frames]); ks = frames[0][i][3]
        if len(P) < 3 or not ks: continue
        dP = np.linalg.norm(P[2:] - 2 * P[1:-1] + P[:-2], axis=2)[:, ks]; dB = np.linalg.norm(B[2:] - 2 * B[1:-1] + B[:-2], axis=2)[:, ks]
        out.append((float(np.mean(np.maximum(dP - dB, 0))), float(np.max(dP - dB))))
    return out
if __name__ == '__main__':
    F = json.load(open('/home/claude/blendwork/fixes.json')); D = survey.D
    F = [f for f in F if not sys.argv[1:] or f['new'] in sys.argv[1:]]
    jobs = []
    for f in F:
        ks = sorted(k for k in D['looks'] if k[0] == f['unit'] and k[1] in f['jids'])[:2]
        for k in ks:
            for cl in ('IdleLoop', 'Attack1'): jobs += [(k, f['src'], cl), (k, f['new'], cl)]
    with mp.Pool(12) as P: R = P.map(anim, jobs)
    res = {}
    for (k, body, cl), r in zip(jobs, R): res.setdefault((k[0], body), []).append(r)
    rows = []
    for f in F:
        G = [g for g, js in groups(survey.B_(f['src'])).items() if len(js) >= 2]
        worst = []
        for k in sorted({jk for (jk, b_, cl) in jobs if jk[0] == f['unit']}):
            for cl in ('IdleLoop', 'Attack1'):
                rs = R[jobs.index((k, f['src'], cl))]; rn = R[jobs.index((k, f['new'], cl))]
                if not rs or not rn: continue
                for gi, (x, y) in enumerate(zip(rs, rn)): worst.append((y[0] - x[0], G[gi] if gi < len(G) else gi, k[1][4:], k[2], cl, round(x[0] * 1000, 2), round(y[0] * 1000, 2), round(x[1] * 1000), round(y[1] * 1000)))
        worst.sort(reverse=True); rows.append((f['unit'], f['new'], worst[:3]))
        print(f['unit'], f['src'], '->', f['new'], [w[1:] for w in worst[:2]], flush=True)
    json.dump(rows, open('/home/claude/blendwork/jit2.json', 'w'), ensure_ascii=False)
