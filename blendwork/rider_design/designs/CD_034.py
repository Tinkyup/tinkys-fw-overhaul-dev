"""CD_034: her own long panels before and behind, only shorter, under the points of the bodice as on foot, held by the dark sash; her own patterned stockings show at the sides as they do on foot"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.legs([3]);pale=g.fabric(545,600,622,740,size=64)
    a.mine(pale,([9],dict(y0=1.08,low=.69,fold=True)),([2],dict(y0=1.08,low=.69,out=.007,lining=False)),H=.735,flare=.13)
    g.last=[*getattr(g,'last',[]),lambda:a.cords([0,1],[None,None],low=.955)]   # the two cords behind end above the seat
