import sys, os; sys.path[:0]=['/mnt/c/Users/cheng/AppData/Local/Temp','/home/claude/blendwork']
import survey, numpy as np, bfresw
from gcloth import gsettle, gcols
from fz3 import step1
b=survey.B_('CD_054r'); w=survey.B_('W3_001'); OUT='/home/claude/blendwork/jug'; os.makedirs(OUT, exist_ok=True)
sh=[(p,t) for n,p,uv,t,a in bfresw.bfres_shapes(w.d) if 'hadow' not in n]
d,A,M=survey.clipf(['990FA'],'W3','IdleLoop')
for f in (24,30,36,42,47,52,57,62,66,100):
    W=b.pose(d,A,f)
    try: W,_=gsettle(b,W,gcols(b,W,{}),[],pat='.',ovr={})
    except Exception as e: print('settle',e)
    T=np.concatenate([q[s[2]] for q,s in zip(b.skin(W),b.sh)]); Mw=W['Loc_R_Weapon']
    WT=np.concatenate([((p@Mw[:3,:3].T)+Mw[:3,3])[t.reshape(-1,3)] for p,t in sh])
    np.savez_compressed('%s/f%03d.npz'%(OUT,f), body=T.astype('f4'), cape=WT.astype('f4'), mount=np.zeros((0,3,3),'f4'), lance=np.zeros((0,3,3),'f4'), hit=np.zeros((0,3,3),'f4'))
print('ok')
