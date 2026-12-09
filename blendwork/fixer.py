"""Blender pass, fix search: for one unit + one body model, try cloth changes on the flagged groups and score every class look of the unit
that wears that body (survey.one on each), all groups counted so a fix that moves the clipping elsewhere loses.
Candidates per group: root turned out (away from the body's centre line) / up (lift) by 10-40 deg, stiffness x2 / x4, particle radius x1.5,
the body colliders near the group thicker (x1.5). Combinations of the best two per group are tried too.
usage: fixer.py <unit> <body> <groups comma> -> blendwork/fix/<unit>_<body>.pkl"""
import sys, re, os, pickle, itertools, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import numpy as np, survey
from gcloth import groups, udm
D = survey.D
def score(outs, only=None):
    s = 0.; per = {}
    for o in outs:
        for p, res in o['poses'].items():
            if not isinstance(res, dict): continue
            for g, (rb, rm, wx, n) in res.items():
                v = (rb + (rm or 0)) * (3 if p[0] == 'IdleLoop' else 1) + 10 * sum(a[1] for a in wx); per[g] = per.get(g, 0) + v; s += v
    return round(s, 1), {g: round(v, 1) for g, v in per.items()}
def rotab(axis, a):
    axis = axis / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def roots(b, g):
    js = groups(b)[g]; ch = {}
    for r, c, n in js: ch.setdefault(c, []).append((r, n))
    return [(sorted(v)[0][1], sorted(v)[-1][1]) for v in ch.values() if len(v) >= 2]
def turnQ(b, W, g, mode, deg):
    Q = {}; cen = W['Jnt_C_Spine1'][:3, 3] if 'Jnt_C_Spine1' in W else np.zeros(3)
    for r, tip in roots(b, g):
        p = W[r][:3, 3]; d = W[tip][:3, 3] - p; d /= np.linalg.norm(d)
        if mode == 'out': o = p - cen; o[1] = 0
        else: o = np.array([0, 1., 0])
        ax = np.cross(d, o)
        if np.linalg.norm(ax) < 1e-6: continue
        Rw = rotab(ax, np.radians(deg)); Rr = W[r][:3, :3] / np.linalg.norm(W[r][:3, 0]); Q[r] = Rr.T @ Rw @ Rr
    return Q
def run(keys, body, cand):
    jobs = [{'key': k, 'body': body, **cand} for k in keys]
    with mp.Pool(min(12, len(jobs))) as P: return P.map(survey.one, jobs)
def near_cols(b, W, g, r=0.25):
    pts = np.array([W[n][:3, 3] for _, _, n in groups(b)[g]]); out = {}
    for n, u in udm(b).items():
        if 'col' in u and np.min(np.linalg.norm(pts - W[n][:3, 3], axis=1)) < r: out[n] = [u['col'][0] * 1.5, u['col'][1]]
    return out
def merge(*xs):
    c = {'Q': {}, 'bcol': {}, 'ovr': {}}
    for x in xs: c['Q'].update(x.get('Q', {})); c['bcol'].update(x.get('bcol', {}))
    for x in xs:
        for k, v in x.get('ovr', {}).items(): c['ovr'].setdefault(k, {}).update(v)
    return c
if __name__ == '__main__':
    unit, body, gs = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
    keys = [k for k, L in D['looks'].items() if k[0] == unit and (L.get('体モデル') or '').split('(')[0] == body]
    b = survey.B_(body); U = udm(b)
    c = next(c for c in (survey.clipf(survey.sets_of(D['looks'][k].get('anim')), k[2], 'IdleLoop') for k in keys) if c)   # first look with an idle clip
    d, A, M = c; W = b.pose(d, A, 0)
    base = run(keys, body, {}); s0 = score(base); print('base', s0, flush=True)
    C = {}
    for g in gs:
        js = [n for _, _, n in groups(b)[g]]
        for mode in ('out', 'up'):
            for deg in (10, 20, 30, 40): C[(g, mode, deg)] = {'Q': turnQ(b, W, g, mode, deg)}
        for k in (2, 4):
            ov = {}
            for n in js:
                if 'cloth_param' in U[n]: q = list(U[n]['cloth_param']); q[1] = min(1., q[1] * k); ov[n] = {'cloth_param': q}
            if ov: C[(g, 'stiff', k)] = {'ovr': ov}
        C[(g, 'rad', 1.5)] = {'ovr': {n: {'cloth_radius': [((U[n].get('cloth_radius') or [0])[0] or .04) * 1.5]} for n in js}}
        nc = near_cols(b, W, g)
        if nc: C[(g, 'cols', 1.5)] = {'bcol': nc}
    R = {}
    for k, cand in C.items():
        R[k] = score(run(keys, body, cand)); print(k, R[k][0], {g: R[k][1].get(g) for g in gs}, flush=True)
    best = {}
    for g in gs:
        L = sorted([(v[1].get(g, 0) + 0.5 * (v[0] - v[1].get(g, 0) - (s0[0] - s0[1].get(g, 0))), k) for k, v in R.items() if k[0] == g])
        best[g] = [k for _, k in L[:2]]
    combos = [merge(C[a], C[b_]) for g in gs for a, b_ in [tuple(best[g])] if len(best[g]) == 2 and a[1] != b_[1]]
    combos.append(merge(*[C[best[g][0]] for g in gs]) if len(gs) > 1 else C[best[gs[0]][0]])
    RC = []
    for cand in combos:
        RC.append((score(run(keys, body, cand)), cand)); print('combo', RC[-1][0], flush=True)
    os.makedirs('/home/claude/blendwork/fix', exist_ok=True)
    pickle.dump({'keys': keys, 'base': s0, 'single': R, 'C': C, 'combos': RC}, open('/home/claude/blendwork/fix/%s_%s.pkl' % (unit, body), 'wb'))
