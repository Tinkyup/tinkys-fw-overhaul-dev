"""CD_038: its own trousers; their loose seat lies closer, it stood in the raised back of the saddle; the cape ends above the saddle (capelist.py)"""
import numpy as np
def build(g):
    D=g.shape;q=g.e.sh[D];v=np.flatnonzero((g.e.pieces(D)==1)&(q['P0'][:,1]>.66)&(q['P0'][:,1]<1.02)&(q['P0'][:,2]<-.11));y,z=q['P0'][v,1],q['P0'][v,2]
    k=np.clip((y-.66)/.10,0,1)*np.clip((1.02-y)/.08,0,1);q['P'][v,2]=z+(-.11+(z+.11)*.35-z)*k;q['done'][v]=True
    from atelier import A
    a=A(g);a.above([3,4,7,8,9,17,51,52,53,54,*range(71,112)],over=[1],gap=.006,low=.70,top=1.16)   # the leather belts and tabs lie on the trousers: these came through them
