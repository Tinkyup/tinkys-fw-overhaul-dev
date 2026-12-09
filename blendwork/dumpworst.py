"""dump the worst pose of every flagged (unit, class, cloth group) from survey.pkl, cloth group highlighted, for bl_render.py
usage: dumpworst.py <unit regex> [outdir]"""
import sys, re, os, pickle, collections, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork']
import survey
X = pickle.load(open('/home/claude/blendwork/survey.pkl', 'rb'))
def worst(flt):
    R = collections.defaultdict(list)
    for x in X:
        if not re.search(flt, x['key'][0]): continue
        for p, res in x['poses'].items():
            if isinstance(res, dict):
                for g, (rb, rm, wx, *_) in res.items(): R[(x['key'][0], x['key'][1], g)].append((max(rb, rm or 0) + (5 if p[0] == 'IdleLoop' else 0) * (rb > 3 or (rm or 0) > 2), x['key'], p))
    J = {}
    for (u, j, g), L in R.items():
        s, k, p = max(L)
        if s > 5: J.setdefault(k, {})[p] = '__' + g
    return J
if __name__ == '__main__':
    J = worst(sys.argv[1]); print(J)
    with mp.Pool(12) as P: P.map(survey.one, [(k, {k: d}) for k, d in J.items()])
