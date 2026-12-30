"""CD_027y: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    g.fine=False;a=A(g);a.above([49],gap=.016,low=.80)   # gold came through the violet cloth behind
    D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();k=pc==49;x0,x1=P[k,0].min()-.006,P[k,0].max()+.006;y0=P[k,1].min()+.03;g.e.cover(D,np.flatnonzero(np.isin(pc,[3,13,14,17,26,27])&(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,2]<-.05)))   # nothing lies under the violet cloth any more
    q=g.e.sh[D];q['P'][k,2]-=.012;q['P'][k,0]*=1.10;q['done'][k]=True
    g.e.cover(D,np.flatnonzero((pc==3)&(P[:,1]>1.120)|(pc==17)&(P[:,1]>1.085)))   # its points came out above the belt when he bends
