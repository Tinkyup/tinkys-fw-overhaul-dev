"""CD_144: the cloak and the robe at riding length (capelist.py); everything else is its own"""
import numpy as np
def build(g):   # his leggings are dark and end far above the robe's hem; what the robe always covers goes, so that it can't come through on a raised thigh
    n=g.e.named('Dress')[0];P=g.e.sh[n]['P0'];pc=g.e.pieces(n);g.e.cover(n,np.flatnonzero(np.isin(pc,(14,15))&(P[:,1]>.735)))
