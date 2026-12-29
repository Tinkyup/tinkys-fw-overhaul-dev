"""CD_113: her own cream gown with its swags, ruffles and flounce, open in front over the crimson one, and the ribbons behind, only shorter, the waist as on foot; the long gold band before; crimson riding shorts with a gold edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k)
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24)
    a.newleg=True;a.legfrom=0.;a.shorts(red,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(red,([1],dict(sh=K,y0=1.0,sew=.02,low=('half',0.62,100,145))),([0],dict(sh=K,y0=1.02,sew=.10,out=.012,low=('half',0.62,100,145))),flare=.18)
    a.trim([2],.80,front=True,sh=K)
    a.forward(y0=1.02,k=.34)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2],sh=K,y0=1.05,k=.36,tilt=.42,out=.034,narrow=0)]   # the front whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([1],y0=1.04,k=.27,tilt=.30,out=.022,narrow=0,back=True)]   # the two ribbons behind whole, with their points
