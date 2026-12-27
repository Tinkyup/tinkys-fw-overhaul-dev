"""CD_107: skirt ends on the thigh over her own stockings and bone greaves (capelist.py); of the four chains of bone plates the part that lies on the short skirt stays"""
from atelier import *
def build(g):
    a=A(g);n=next(k for k in g.e.sh if 'PartsA__' in k and 'hadow' not in k);P=g.e.sh[n]['P0'];pc=a.pc(n);a.drop([i for i in range(9,53) if (pc==i).any() and P[pc==i,1].min()<(.76 if P[pc==i,2].mean()>0 else .82)],n)
    k=g.e.named('Dress_Keep')[0];P=g.e.sh[k]['P'];g.e.cover(k,np.flatnonzero((a.pc(k)==0)&(P[:,2]<-.05)&(np.abs(P[:,0])<.14)&(P[:,1]<.79)))   # the corner of the slit behind lay on the saddle
    P=g.e.sh[a.D]['P'];g.e.cover(a.D,np.flatnonzero((a.pc()==2)&(P[:,1]>.80)))   # her shorts under the skirt came through at the hip
