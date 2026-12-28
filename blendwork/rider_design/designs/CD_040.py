"""CD_040: the cape ends above the saddle (capelist.py); everything else is its own, the blue cord round the sash lies on it all round (behind, under the long cape, it was half sunk in)"""
import numpy as np
def build(g):
    g.nosew=True;D=g.shape;pc=g.e.pieces(D);X=g.e.sh[D]['P'];v=np.flatnonzero((pc==11)&(X[:,2]<.06));t=1+.010*np.clip((.06-X[v,2])/.05,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.04);X[v,0]*=t;X[v,2]*=t;g.e.sh[D]['done'][v]=True
    g.e.cover(D,np.flatnonzero(pc==16))   # the ochre strap ended in the middle of the back
