"""CD_097y: her own wine-red skirt with the green pleats before, the strips at the hip and the bone tassels, laid over the seated legs, the waist as on foot; burgundy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    a.shorts(bu,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    C=g.e.named('Acc')[0];a.mine(bu,([1],dict(sh=C,y0=1.0)),([0],dict(sh=C,y0=1.0,out=.010)),([3],dict(sh=C,y0=1.0,wide=.20,out=.018)),([41,42,43,44],dict(y0=1.0,low=.72,out=.018,lining=False)),H=.725,front=.0)
    a.follow([10,13,14,19,20,21,26,27,28,38,40,45,46,49,50,51,52,53],0,sh=C,size=1.)
