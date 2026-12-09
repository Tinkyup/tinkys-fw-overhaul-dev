"""Cai on Caladrius (owner 2026-12-09: "cai can you make the front tunic fabric tug behind the saddle"). Front panel = skirt chains Sk_0 / Sk_7 of CD_017y,
turned th degrees forward (CD_017q has 90) with stiffness s; his CD_017q colliders; Caladrius BD_272b + CD_287 posed with the 999MG clip (the 999MB clips carry
no bird track), heading along +z. Prints per variant: panel vertices >2 cm inside bird+armour (%), panel tip forward of his hip / height; dumps npz for bl_render."""
import sys, os, numpy as np, multiprocessing as mp
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp', '/home/claude/blendwork']
from gx import *
import fz6
from fz3 import step1
BC = {'Jnt_C_Hip': [0.195, 0.06], 'Jnt_C_Spine1': [0.195, 0.05], 'Jnt_L_Leg1': [0.1275, 0.34], 'Loc_L_Leg2Col': [0.096, 0.38]}
S0 = ('Jnt_C_ClothCD1__Sk_00', 'Jnt_C_ClothCD1__Sk_01'); S7 = ('Jnt_C_ClothCD1__Sk_70', 'Jnt_C_ClothCD1__Sk_71')
OUT = '/home/claude/blendwork/caiv'
def job(a):
    tag, th, s, w, xt, mc = a[:6]; fr = a[6] if len(a) > 6 else 0; shk = a[7] if len(a) > 7 else None; m = 'CD_017y'; b = Body(m, VA(m))
    if shk:   # bind-pose shortening of the panel (as meshedit would write it): below y1, height compressed toward y1 by k
        y1, kk = shk; mn0 = b.main(); sh2 = []
        for (n_, p_, t_, i_, w_), m_ in zip(b.sh, mn0):
            c_ = np.array([('__Sk_0' in x or '__Sk_7' in x) for x in m_]) & (p_[:, 1] < y1); p_ = p_.copy(); p_[c_, 1] = y1 - (y1 - p_[c_, 1]) * kk; sh2.append((n_, p_, t_, i_, w_))
        b.sh = sh2
    mt = Body('BD_272b'); AR = [Body('CD_287')]; d, A, M = clip(('999MG', w, 'IdleLoop'))
    o = step1(m); u = udm(b)
    for r in ('Jnt_C_ClothCD1__Sk_00', 'Jnt_C_ClothCD1__Sk_70'):
        cp = list(u[r].get('cloth_param', u['Jnt_C_ClothCD1__Sk_00']['cloth_param'])); cp[1] = s; o[r] = {**o.get(r, {}), 'cloth_param': cp}
        if mc: q = list(u[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o[r]['cloth_param2'] = [q[0], q[1], 1.]
    F = int((A.frames - 1) * fr); Wr = b.pose(d, A, F); Wm = mt.pose(d, M, F); Wa = [x.pose(d, M, F) for x in AR]
    h = Wm['Jnt_C_Neck1'][:3, 3] - Wm['Jnt_C_Hip'][:3, 3]; hd = np.arctan2(h[0], h[2]); cs, sn = np.cos(hd), np.sin(hd); R = np.eye(4); R[:3, :3] = [[cs, 0, -sn], [0, 1, 0], [sn, 0, cs]]
    L = [{k: R @ v for k, v in w_.items()} for w_ in [Wr, Wm] + Wa]; cx = L[1]['Jnt_C_Hip'][0, 3]
    for w_ in L:
        for k in w_: w_[k][0, 3] -= cx
    Wr, Wm, Wa = L[0], L[1], L[2:]
    if isinstance(th, str): import pickle; Wr = fz6.applyQ(b, Wr, pickle.load(open('/mnt/c/Users/cheng/AppData/Local/Temp/mvQ_tuck.pkl', 'rb'))[th])
    elif th: Wr = fz6.applyQ(b, Wr, fz6.Qs(b, Wr, [S0, S7], 0., th, xt))
    W, _ = gsettle(b, Wr, gcols(b, Wr, BC), gcols(mt, Wm), pat='.', ovr=o); Qm = b.skin(W); mn = b.main()
    Tm = np.concatenate([q[s_[2]] for x, w_ in [(mt, Wm)] + list(zip(AR, Wa)) for q, s_ in zip(x.skin(w_), x.sh)]); fld = field(Tm)
    isc = [np.array([('__Sk_0' in x or '__Sk_7' in x) for x in n]) for n in mn]
    v = np.concatenate([q[ic] for q, ic in zip(Qm, isc)]); dd = depth(fld, v)
    T1 = np.concatenate([q[s_[2][~ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)]); T2 = np.concatenate([q[s_[2][ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)])
    hip = W['Jnt_C_Hip'][:3, 3]
    np.savez_compressed('%s/%s.npz' % (OUT, tag), body=T1.astype('f4'), cape=T2.astype('f4'), mount=Tm.astype('f4'), lance=np.zeros((0, 3, 3), 'f4'), hit=np.zeros((0, 3, 3), 'f4'))
    return tag, round(float((dd > .02).mean() * 100), 1), round(float(v[:, 2].max() - hip[2]), 3), round(float(v[:, 1].min() - hip[1]), 3)
if __name__ == '__main__':
    import shutil; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    V = [(t, th, s, 'W2', 0., mc, 0, sk) for t, th, s, mc, sk in [('a_game', 0, .05, 0, None), ('b_0k5', 0, .3, 1, (.9, .5)), ('c_0k35', 0, .3, 1, (.9, .35)), ('d_20k5', 20, .3, 1, (.9, .5)), ('e_20k35', 20, .3, 1, (.9, .35)), ('f_0k5g', 0, .05, 0, (.9, .5)), ('g_35k35', 35, .3, 1, (.9, .35)), ('h_0k2', 0, .3, 1, (.9, .2))]]
    with mp.Pool(8) as P:
        for r in P.map(job, V): print(r, flush=True)
