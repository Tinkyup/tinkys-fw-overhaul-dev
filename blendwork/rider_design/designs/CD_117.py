"""CD_117: his own armour; the leather apron before short down to the saddle, the ends of the scarf above it"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];fr=(P[:,2]>.05)&(np.abs(P[:,0])<.10)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=.98,out=.010,narrow=0,mask=fr,on=([171],[192])),lambda:a.lap([29],y0=.98,out=.016,narrow=0)]
