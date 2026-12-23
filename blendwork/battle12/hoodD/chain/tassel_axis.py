import sys
sys.argv=['x','credna-chain-h6jvi1fy']
src=open('/home/claude/deliver195/native12/credna-chain/verify_chain.py').read().split("for k in (104,106,58,59):")[0]
exec(src)
import numpy as np
def axis(P):
    c=P-P.mean(0); u=np.linalg.svd(c,full_matrices=False)[2][0]; return np.ptp(c@u)
from scipy.spatial.distance import pdist
for k in (104,106,58,59):
    m=lab==k
    print('piece %d (%d verts): original z-extent %.4f, axis %.4f, longest span %.4f | built z-extent %.4f, axis %.4f, longest span %.4f'%(k,m.sum(),np.ptp(V[m][:,2]),axis(V[m]),pdist(V[m]).max(),np.ptp(BQ[m][:,2]),axis(BQ[m]),pdist(BQ[m]).max()))
