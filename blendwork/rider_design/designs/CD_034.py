"""CD_034: her own patterned stockings stay; the pale front and back panels end over the saddle with their crossing ribbons"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[9]});a.legs([3]);a.tier(9,None,.775,k=.70,top=1.012,on=[3],hip=True,tuck=.015,gap=.006);a.above([2],over=[9],gap=.004,top=1.02)
    g.worn=[*getattr(g,'worn',[]),*[(D,i) for i in(2,5,6,7,8,19)]]   # the bodice's points lie on the new white panel
    P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==2)&(P0[:,1]<1.045)&(P0[:,2]>.0)))   # its two points before the body crumpled over the panel
    a.above([6,7,8,19],over=[3],gap=.007,low=.85,top=1.02)
