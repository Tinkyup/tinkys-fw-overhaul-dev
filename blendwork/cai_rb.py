"""Cai on Caladrius, left hip ribbon Rb_ (owner 2026-12-10, screenshot: the long braided ribbon hangs through the bird's wing; "either make it shorter / or make it
lie on top of the saddle"). Shipped CD_017q, Caladrius BD_272b + CD_287 posed with the 999MG idle (as cai_tuck.py), 4 frames per weapon idle.
Prints per variant: ribbon vertices >2 cm inside bird + armour (%), lowest ribbon point below his hip; dumps npz for bl_render."""
import sys, os, numpy as np, multiprocessing as mp
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp', '/home/claude/blendwork']
from gx import *
import re
def step1b(b):
    U = udm(b); o = {}
    for g, js in groups(b).items():
        js = sorted(js); r = js[0][2]; x = b.par[r]; sk = False
        while x:
            if re.search('Skir|Apro', x): sk = True
            x = b.par[x]
        if sk or any(len(U[n].get('cloth_param2', [])) > 2 and U[n]['cloth_param2'][2] > 0 for _, _, n in js) or any(U[n].get('cloth_flag', [0])[0] for _, _, n in js): continue
        q = list(U[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o[r] = {'cloth_param2': [q[0], q[1], 1.]}
    return o
MODP = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/017q/CD_017q.bfres.zst'; OUT = '/home/claude/blendwork/cairb'
def job(a):
    tag, shk, mc, stiff, w, fr = a; m = 'CD_017q'; b = Body(m, MODP)
    if shk:
        y1, kk = shk; sh2 = []
        for (n_, p_, t_, i_, w_), m_ in zip(b.sh, b.main()):
            c_ = np.array(['__Rb' in x for x in m_]) & (p_[:, 1] < y1); p_ = p_.copy(); p_[c_, 1] = y1 - (y1 - p_[c_, 1]) * kk; sh2.append((n_, p_, t_, i_, w_))
        b.sh = sh2
    mt = Body('BD_272b'); AR = [Body('CD_287')]; d, A, M = clip(('999MG', w, 'IdleLoop'))
    o = step1b(b); u = udm(b); r = 'Jnt_L_ClothCD1__Rb_00'
    if mc: q = list(u[r].get('cloth_param2', [0., 0.])) + [0., 0., 0.]; o.setdefault(r, {})['cloth_param2'] = [q[0], q[1], 1.]
    if stiff is not None: cp = list(u[r]['cloth_param']); cp[1] = stiff; o.setdefault(r, {})['cloth_param'] = cp
    F = int((A.frames - 1) * fr); Wr = b.pose(d, A, F); Wm = mt.pose(d, M, F); Wa = [x.pose(d, M, F) for x in AR]
    h = Wm['Jnt_C_Neck1'][:3, 3] - Wm['Jnt_C_Hip'][:3, 3]; hd = np.arctan2(h[0], h[2]); cs, sn = np.cos(hd), np.sin(hd); R = np.eye(4); R[:3, :3] = [[cs, 0, -sn], [0, 1, 0], [sn, 0, cs]]
    L = [{k: R @ v for k, v in w_.items()} for w_ in [Wr, Wm] + Wa]; cx = L[1]['Jnt_C_Hip'][0, 3]
    for w_ in L:
        for k in w_: w_[k][0, 3] -= cx
    Wr, Wm, Wa = L[0], L[1], L[2:]
    W, _ = gsettle(b, Wr, gcols(b, Wr, {}), gcols(mt, Wm), pat='.', ovr=o); Qm = b.skin(W); mn = b.main()
    Tm = np.concatenate([q[s_[2]] for x, w_ in [(mt, Wm)] + list(zip(AR, Wa)) for q, s_ in zip(x.skin(w_), x.sh)]); fld = field(Tm)
    isc = [np.array(['__Rb' in x for x in n]) for n in mn]; v = np.concatenate([q[ic] for q, ic in zip(Qm, isc)]); dd = depth(fld, v)
    T1 = np.concatenate([q[s_[2][~ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)]); T2 = np.concatenate([q[s_[2][ic[s_[2]].any(1)]] for q, s_, ic in zip(Qm, b.sh, isc)])
    hip = W['Jnt_C_Hip'][:3, 3]
    np.savez_compressed('%s/%s_%s_%02d.npz' % (OUT, tag, w, fr * 100), body=T1.astype('f4'), cape=T2.astype('f4'), mount=Tm.astype('f4'), lance=np.zeros((0, 3, 3), 'f4'), hit=np.zeros((0, 3, 3), 'f4'))
    return tag, w, fr, round(float((dd > .02).mean() * 100), 1), round(float(v[:, 1].min() - hip[1]), 3)
if __name__ == '__main__':
    import shutil, collections; shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    VAR = [('a_ship', None, 0, None), ('b_k5', (.85, .5), 0, None), ('c_k3', (.85, .3), 0, None), ('d_stiff5', None, 0, .5), ('e_k5_stiff5', (.85, .5), 0, .5), ('f_k2', (.85, .2), 0, None)]
    V = [v + (w, fr) for v in VAR for w in ('W1', 'W2') for fr in (0, .25, .5, .75)]
    S = collections.defaultdict(list)
    with mp.Pool(12) as P:
        for r in P.imap(job, V): S[r[0]].append(r[3:]); print(r, flush=True)
    for k, x in S.items(): print('SUM', k, 'inside avg %.1f max %.1f' % (np.mean([a for a, b in x]), max(a for a, b in x)), 'lowest %.3f' % min(b for a, b in x))
