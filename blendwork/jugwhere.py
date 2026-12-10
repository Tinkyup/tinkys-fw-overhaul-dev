import sys; sys.path[:0]=['/mnt/c/Users/cheng/AppData/Local/Temp','/home/claude/blendwork']
import survey, numpy as np, bfresw
from scipy.spatial import cKDTree
b=survey.B_('CD_054r'); w=survey.B_('W3_001')
P_=np.concatenate([p for n,p,uv,t,a in bfresw.bfres_shapes(w.d) if 'hadow' not in n])
d,A,M=survey.clipf(['990FA'],'W3','IdleLoop')
sk=b.skin(b.pose(d,A,0)); lab=np.concatenate([[i]*len(q) for i,q in enumerate(sk)]); shn=[s[0] for s in b.sh]
for f in map(int, sys.argv[1:]):
    W=b.pose(d,A,f); V=np.concatenate(b.skin(W)); Mw=W['Loc_R_Weapon']; X=P_@Mw[:3,:3].T+Mw[:3,3]; hand=W['Jnt_R_Hand'][:3,3]
    keep=np.linalg.norm(X-hand,axis=1)>.12; dist,ix=cKDTree(V).query(X); m=keep&(dist<.015)
    print(f, 'axe local z', P_[m,2].min().round(2) if m.any() else '-', P_[m,2].max().round(2) if m.any() else '-', 'shapes', sorted(set(shn[lab[i]] for i in ix[m])), 'hand', hand.round(2), 'contact y', V[ix[m],1].mean().round(2) if m.any() else '')
