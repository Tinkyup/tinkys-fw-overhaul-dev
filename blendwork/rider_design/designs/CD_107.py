"""CD_107: skirt ends on the thigh over her own stockings and bone greaves (capelist.py); of the four chains of bone plates the part that lies on the short skirt stays"""
from atelier import *
def build(g):
    a=A(g);n=next(k for k in g.e.sh if 'PartsA__' in k and 'hadow' not in k);P=g.e.sh[n]['P0'];pc=a.pc(n);a.drop([i for i in range(9,53) if (pc==i).any() and P[pc==i,1].min()<(.76 if P[pc==i,2].mean()>0 else .82)],n)
