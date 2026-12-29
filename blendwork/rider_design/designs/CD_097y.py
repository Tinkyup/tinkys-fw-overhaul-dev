"""CD_097y: her own wine-red skirt with the green pleats before, the strips at the hip and the bone tassels, laid over the seated legs, the waist as on foot; burgundy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    a.shorts(bu,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    C=g.e.named('Acc')[0];a.mine(bu,([1],dict(sh=C,y0=.97)),([0],dict(sh=C,y0=.97,low=.62,fold=True,out=.010)),([41,42,43,44],dict(y0=.97,low='own',out=.018,lining=False)),H=.67,front=.04,back=.17)
    P=g.e.sh[C]['P0'];pc=a.pc(C);bead=[i for i in range(7,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.08 and P[pc==i,1].min()>.55]
    a.follow([],0,sh=C);g.last=[*getattr(g,'last',[]),lambda:a.asis([5,*bead],sh=C,out=.008)]   # the turquoise sash and its bone chains in the game's own shape: laid on the skirt place by place the sash came out in shreds under the belt
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([3],sh=C,y0=0.97,k=0.80,tilt=0.30,out=0.032,narrow=.1),)]   # front panels whole over the lap
