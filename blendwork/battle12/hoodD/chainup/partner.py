import numpy as np,sys
from scipy.spatial import cKDTree
Z=np.load('/home/claude/deliver195/native12/credna-up/bp.npz'); P=Z['Credna • CD_414a_Dress|P']
for v in map(int,sys.argv[1:]):
    d,j=cKDTree(P).query(P[v]*[-1,1,1]); same=np.flatnonzero(np.linalg.norm(P-P[j],axis=1)<1e-6); print(v,np.round(P[v],4),'partner',j,'gap %.2f mm'%(d*1000),'coincident',list(same))
