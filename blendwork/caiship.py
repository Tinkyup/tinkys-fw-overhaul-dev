"""Cai on Caladrius: the SHIPPED CD_017q (Mods) posed on the bird, as in game. Dumps npz (hit = front panel, for ZOOM renders) to caiship/."""
import sys, os, numpy as np
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp', '/home/claude/blendwork']
from gx import *
from fz3 import step1
import cai_tuck
MODP = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/017q/CD_017q.bfres.zst'; OUT = '/home/claude/blendwork/caiship'
def job(a):
    tag, path, w, fr = a; b = Body('CD_017q', path); mt = Body('BD_272b'); AR = [Body('CD_287')]; d, A, M = clip(('999MG', w, 'IdleLoop'))
    try: o = step1('CD_017q')
    except Exception as e: print('step1', e); o = {}
    F = int((A.frames - 1) * fr); Wr = b.pose(d, A, F); Wm = mt.pose(d, M, F); Wa = [x.pose(d, M, F) for x in AR]
    h = Wm['Jnt_C_Neck1'][:3, 3] - Wm['Jnt_C_Hip'][:3, 3]; hd = np.arctan2(h[0], h[2]); cs, sn = np.cos(hd), np.sin(hd); R = np.eye(4); R[:3, :3] = [[cs, 0, -sn], [0, 1, 0], [sn, 0, cs]]
    L = [{k: R @ v for k, v in w_.items()} for w_ in [Wr, Wm] + Wa]; cx = L[1]['Jnt_C_Hip'][0, 3]
    for w_ in L:
        for k in w_: w_[k][0, 3] -= cx
    Wr, Wm, Wa = L[0], L[1], L[2:]
    W, _ = gsettle(b, Wr, gcols(b, Wr, cai_tuck.BC), gcols(mt, Wm), pat='.', ovr=o); Qm = b.skin(W); mn = b.main()
    Tm = np.concatenate([q[s_[2]] for x, w_ in [(mt, Wm)] + list(zip(AR, Wa)) for q, s_ in zip(x.skin(w_), x.sh)])
    isc = [np.array([('__Sk_0' in x or '__Sk_7' in x or '__Sk_5' in x or '__Sz_' in x) for x in n]) for n in mn]
    T1 = np.concatenate([q[s_[2][~ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)]); T2 = np.concatenate([q[s_[2][ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)])
    v = np.concatenate([q[ic] for q, ic in zip(Qm, isc)]); print(tag, 'panel inside bird+armour >2cm %.1f %%' % ((depth(field(Tm), v) > .02).mean() * 100))
    np.savez_compressed('%s/%s.npz' % (OUT, tag), body=T1.astype('f4'), cape=T2.astype('f4'), mount=Tm.astype('f4'), lance=np.zeros((0, 3, 3), 'f4'), hit=T2.astype('f4'))
    return tag
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for t, p in [(x, sys.argv[i + 1]) for i, x in enumerate(sys.argv[1::2]) for _ in [0]] if False else [(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else MODP)]:
        for w in ('W2',):
            print(job((t + '_' + w, p, w, 0)))
