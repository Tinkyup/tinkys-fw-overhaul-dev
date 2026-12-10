import sys, os, numpy as np
sys.path[:0] = ['/mnt/c/Users/cheng/AppData/Local/Temp', '/home/claude/blendwork']
from gx import *
from cai_rb import step1b
OUT = '/home/claude/blendwork/calstr'; os.makedirs(OUT, exist_ok=True)
for tag, path in (('before', '/home/claude/p1rec/bak_calstraps/CD_287.bfres.zst'), ('after', '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/287/CD_287.bfres.zst')):
    for fr in (0, .5):
        mt = Body('BD_272b'); ar = Body('CD_287', path); rd = Body('CD_017q', '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/017q/CD_017q.bfres.zst')
        d, A, M = clip(('999MG', 'W1', 'IdleLoop')); F = int((A.frames - 1) * fr); Wm = mt.pose(d, M, F); Wa = ar.pose(d, M, F); Wr = rd.pose(d, A, F)
        Ws, _ = gsettle(ar, Wa, gcols(ar, Wa, {}), gcols(mt, Wm), pat='.', ovr=step1b(ar)); Q = ar.skin(Ws); mn = ar.main()
        isc = [np.array(['__Mf_' in x or '__Mt_' in x for x in n]) for n in mn]
        T2 = np.concatenate([q[s[2][ic[s[2]].any(1)]] for q, s, ic in zip(Q, ar.sh, isc)]); T1 = np.concatenate([q[s[2][~ic[s[2]].any(1)]] for q, s, ic in zip(Q, ar.sh, isc)])
        Tb = np.concatenate([q[s[2]] for q, s in zip(mt.skin(Wm), mt.sh)]); Tr = np.concatenate([q[s[2]] for q, s in zip(rd.skin(Wr), rd.sh)])
        v = np.concatenate([q[ic] for q, ic in zip(Q, isc)]); dd = depth(field(Tb), v)
        print(tag, fr, 'strap verts >2cm inside bird %.1f%%' % ((dd > .02).mean() * 100), 'strap z min %.2f' % v[:, 2].min())
        np.savez_compressed('%s/%s_%02d.npz' % (OUT, tag, fr * 100), body=np.concatenate([T1, Tr]).astype('f4'), cape=T2.astype('f4'), mount=Tb.astype('f4'), lance=np.zeros((0, 3, 3), 'f4'), hit=np.zeros((0, 3, 3), 'f4'))
