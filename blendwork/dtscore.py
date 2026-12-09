"""Clipping score of detwitch.py's kept parts with the plain cloth step (detwitch.py's own score ran in workers with jit2's patched step)."""
import sys, json, pickle, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import numpy as np, survey, fixer
from gcloth import udm
def ex_of(f, parts, U):
    e = {'Q': {}, 'bcol': {}, 'ovr': {}}
    for t, n in parts:
        if t == 'Q': e['Q'][n] = np.array(f['Q'][n])
        elif t == 'bcol': e['bcol'][n] = f['bcol'][n]
        else: q = list(U[n]['cloth_param']); q[1] = f['stiff'][n]; e['ovr'][n] = {'cloth_param': q}
    return e
if __name__ == '__main__':
    FX = {f['new']: f for f in json.load(open('/home/claude/blendwork/fixes.json'))}; R = json.load(open('/home/claude/blendwork/detwitch.json'))
    with mp.Pool(12) as P:
        for new, r in R.items():
            f = FX[new]; U = udm(survey.B_(f['src'])); cur = [tuple(p) for p in r['keep']]
            F = pickle.load(open('/home/claude/blendwork/fix/%s_%s.pkl' % (f['unit'], f['src']), 'rb'))
            sc = fixer.score(P.map(survey.one, [{'key': k, 'body': f['src'], **ex_of(f, cur, U)} for k in F['keys']])) if cur else F['base']
            r['after'] = sc[0]; r['after_groups'] = sc[1]; print(new, r['base'], '->', r['was'], 'now', sc[0], 'keep', cur, flush=True)
    json.dump(R, open('/home/claude/blendwork/detwitch.json', 'w'), ensure_ascii=False, indent=1)
