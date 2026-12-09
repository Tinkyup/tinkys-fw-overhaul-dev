"""Remove twitching from Blender-pass fixes (owner 2026-12-09: "some models have twitching issues"). For each copy: the fix's parts
(thicker colliders, stiffness, root turns) are taken out one at a time, greedily, until the animated cloth step (jit2.anim: idle + Attack1,
first 2 looks) shows no group twitching more than the source (mean <= source + 0.3 mm/frame^2, peak <= 1.3 x source + 5). The kept parts are
then scored for clipping with fixer.score.  usage: detwitch.py <new-name> ... -> blendwork/detwitch.json (merged)"""
import sys, json, os, pickle, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import numpy as np
from jit2 import anim, survey, groups, udm
import fixer
def ex_of(f, parts, U):
    e = {'Q': {}, 'bcol': {}, 'ovr': {}}
    for t, n in parts:
        if t == 'Q': e['Q'][n] = np.array(f['Q'][n])
        elif t == 'bcol': e['bcol'][n] = f['bcol'][n]
        else: q = list(U[n]['cloth_param']); q[1] = f['stiff'][n]; e['ovr'][n] = {'cloth_param': q}
    return e
def excess(base, R):
    tot, bad = 0., []
    for (bs, rs) in zip(base, R):
        if not bs or not rs: continue
        for gi, (x, y) in enumerate(zip(bs, rs)):
            e = max(y[0] - (x[0] + 3e-4), 0) * 1000 + max(y[1] - (1.3 * x[1] + 5e-3), 0) * 100
            if e > 0: bad.append(gi); tot += e
    return tot, bad
if __name__ == '__main__':
    FX = {f['new']: f for f in json.load(open('/home/claude/blendwork/fixes.json'))}; D = survey.D
    OUT = '/home/claude/blendwork/detwitch.json'; res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    with mp.Pool(12) as P:
        for new in sys.argv[1:]:
            f = FX[new]; U = udm(survey.B_(f['src']))
            ks = sorted(k for k in D['looks'] if k[0] == f['unit'] and k[1] in f['jids'])[:2]; J = [(k, cl) for k in ks for cl in ('IdleLoop', 'Attack1')]
            base = P.map(anim, [(k, f['src'], cl) for k, cl in J])
            parts = [('Q', n) for n in f['Q']] + [('bcol', n) for n in f['bcol']] + [('stiff', n) for n in f['stiff']]
            ev = lambda ps: excess(base, P.map(anim, [(k, f['src'], cl, ex_of(f, ps, U)) for k, cl in J]))
            cur = list(parts); e = ev(cur); print(new, 'full', round(e[0], 2), flush=True); removed = []
            while e[0] > 0 and cur:
                tries = [(ev([p for p in cur if p != q]), q) for q in cur]; (e, q) = min(tries, key=lambda t: t[0][0]); cur.remove(q); removed.append(q)
                print(new, 'removed', q, round(e[0], 2), flush=True)
            F = pickle.load(open('/home/claude/blendwork/fix/%s_%s.pkl' % (f['unit'], f['src']), 'rb'))
            sc = fixer.score(P.map(survey.one, [{'key': k, 'body': f['src'], **ex_of(f, cur, U)} for k in F['keys']])) if cur else F['base']
            res[new] = {'keep': cur, 'removed': removed, 'twitch_left': e[0], 'base': F['base'][0], 'after': sc[0], 'was': f['model'][1]}
            print('==', new, res[new], flush=True); json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
