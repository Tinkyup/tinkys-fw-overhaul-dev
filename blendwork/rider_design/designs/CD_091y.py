"""CD_091y: olive breeches with her cream lozenge braid down the side and the rings of her gown's corners at the knee; the gown ends over the thighs with its braid, tassels and ringed border"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(pc.max()+1) if (pc==i).any() and .16<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.29];a.ready({D:[0,13]+t});a.drop(t);a.coat(0,.80,slim=.38,cut=False);a.tier(13,None,.785,k=.42,on=[0],hip=True)
    ol=g.fabric(630,500,800,740,size=100);cr=g.fabric(560,1035,800,1075,size=40);br=g.cut(137,90,222,1010);rg=a.lines(285,1738,705,1936,tol=40)
    side=lambda c:c.stamp(br,[(81,1.0),(99,1.0),(103,.55),(77,.55)])
    p=a.pants('tight',ol,hem=.24,decos=[side,a.frieze(rg,.590,.485,n=2,r=.074,phase=0),a.ring(.300,10,cr),a.ring(.262,16,cr),a.seam(270,ink=(80,82,50))],most=.012)
