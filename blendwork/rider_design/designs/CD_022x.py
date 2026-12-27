"""CD_022x: the back apron ends above the saddle, the cape too (capelist.py); wine-red riding shorts with the gold edge of her hip plates, down to her own stockings"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([i for i in a.find(.4,.90,-1) if (pc==i).sum()<200 and P[pc==i,1].mean()<.83 and abs(P[pc==i,0].mean())<.09])   # bone plates of the back apron that hung below its new end
    wine=g.fabric(1590,480,1800,780,size=110);gold=g.fabric(1400,1900,1900,2040,size=40)
    a.shorts(wine,hem=.79,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)])
