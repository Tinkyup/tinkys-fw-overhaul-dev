"""Caladrius armour CD_287 cloth groups vs the bird BD_272b in the 999MG idles: % of each group's vertices >2 cm inside the bird, settled."""
import sys, numpy as np, multiprocessing as mp, collections
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp', '/home/claude/blendwork']
from gx import *
from cai_rb import step1b
def job(a):
    w, fr = a; mt = Body('BD_272b'); ar = Body('CD_287'); d, A, M = clip(('999MG', w, 'IdleLoop')); F = int((A.frames - 1) * fr)
    Wm = mt.pose(d, M, F); Wa = ar.pose(d, M, F); G = groups(ar)
    try: Ws, _ = gsettle(ar, Wa, gcols(ar, Wa, {}), gcols(mt, Wm), pat='.', ovr=step1b(ar))
    except Exception as e: return w, fr, 'settle ' + str(e)
    Q = ar.skin(Ws); mn = ar.main(); Tb = np.concatenate([q[s[2]] for q, s in zip(mt.skin(Wm), mt.sh)]); fld = field(Tb); out = {}
    for g, js in G.items():
        jn = {n for _, _, n in js}; v = np.concatenate([q[np.isin(n_, list(jn))] for q, n_ in zip(Q, mn)])
        if len(v): out[g] = (round(float((depth(fld, v) > .02).mean() * 100), 1), round(float(np.linalg.norm(v.max(0) - v.min(0))), 2))
    return w, fr, out
if __name__ == '__main__':
    with mp.Pool(8) as P:
        for r in P.imap(job, [(w, f) for w in ('W1', 'W2') for f in (0, .25, .5, .75)]): print(r, flush=True)
