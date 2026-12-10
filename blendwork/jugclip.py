"""Halvin juggling idle: per frame, axe mesh vertices closer than 1.5 cm to her model (body + cloth), ignoring the part within 12 cm of the hand."""
import sys; sys.path[:0]=['/mnt/c/Users/cheng/AppData/Local/Temp','/home/claude/blendwork']
import survey, numpy as np, bfresw
from scipy.spatial import cKDTree
b=survey.B_('CD_054r'); w=survey.B_(sys.argv[1] if len(sys.argv)>1 else 'W3_001'); clip=sys.argv[2] if len(sys.argv)>2 else '990FA'
P_=np.concatenate([p for n,p,uv,t,a in bfresw.bfres_shapes(w.d) if 'hadow' not in n])
d,A,M=survey.clipf([clip],'W3','IdleLoop'); tot=0; worst=[]
for f in range(0,121,2):
    W=b.pose(d,A,f); V=np.concatenate([q for q in b.skin(W)])
    names=[]; Mw=W['Loc_R_Weapon']; X=P_@Mw[:3,:3].T+Mw[:3,3]; hand=W['Jnt_R_Hand'][:3,3]
    X=X[np.linalg.norm(X-hand,axis=1)>.12]; dist,_=cKDTree(V).query(X); k=int((dist<.015).sum()); tot+=k
    if k: worst.append((f,k,round(float(dist.min()),3)))
print(clip, 'frames with contact', len(worst), 'vertex-frames', tot); print(worst)
