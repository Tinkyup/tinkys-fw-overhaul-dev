"""CD_029y: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<.86)&(P[:,2]<-.09)&(np.abs(P[:,0])<.17)))   # the strips in the middle behind went through the saddle: only their ends came out of it
    a.above([3],gap=.008,low=.70)
