"""CD_091y: her own gown, the green panels with their woven border over the pale pleats, only shorter, the teal strip with its chain before; olive riding shorts"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    ol=g.fabric(630,500,800,740,size=100);cr=g.fabric(560,1035,800,1075,size=40)
    a.shorts(ol,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
    w=a.bycolour([0],lambda c,p:p[:,1].max()<.47 and p[:,1].min()<.06)   # the pale pleats with their rings
    g.e.cover(D,np.flatnonzero(w))   # they end below the riding length: the panels go on over them
    a.mine(ol,([0],dict(where=~w,y0=1.0,low=.60,fold=True,out=.012)),H=.63,front=.06,back=.20,flare=.20)
    a.drop([i for i in range(14,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<.40 and P[pc==i,1].min()>.10 and np.hypot(P[pc==i,0],P[pc==i,2]).mean()>.18])
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([13],y0=1.0,k=0.37,tilt=0.42,out=0.016,at=.12,narrow=.1),)]   # front panels whole over the lap
    a.forward(y0=1.0,k=.34,out=.006)   # the front whole over the lap
    g.ironed={}   # one line from the belt over the lap
