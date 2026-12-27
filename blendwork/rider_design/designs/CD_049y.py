"""CD_049y: her own full lavender trousers and boots stay; the green tails and the apron end over the saddle with their embroidered corners"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,7,18]});a.legs([1]);a.coat(0,.80,slim=.6,cut=False);a.coat(7,.805,slim=.6,cut=False);a.coat(18,.80,slim=.8,cut=False);P=g.e.sh[D]['P'];v=np.flatnonzero(a.pc()==7);t=np.clip((1.05-P[v,1])/.04,0,1);P[v,2]+=.034*t;P[v,0]*=1-.35*t
