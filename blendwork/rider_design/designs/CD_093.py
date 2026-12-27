"""CD_093: the skirt ends on the thigh over her own shorts (capelist.py)"""
import numpy as np
def build(g):   # the shorts are seen in the slit at her left; under the skirt behind they go, or they come through it on a raised thigh
    n=g.e.named('Dress')[0];P=g.e.sh[n]['P0'];pc=g.e.pieces(n);t=np.degrees(np.arctan2(P[:,0],P[:,2]+.02));g.e.cover(n,np.flatnonzero((pc==2)&(P[:,1]>.765)&((t>115)|(t<-60))))
