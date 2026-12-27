"""CD_103: navy breeches with the gold lilies of her underskirt above the knee and a blue stripe with her gold chain, tucked into her own stockings; gown, underskirt and bow end over the thighs with their borders"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,2,5,6]});a.coat(0,.835,slim=.38,cut=False);a.coat(2,.785,slim=.38,cut=False);[a.coat(i,.82,slim=.5,cut=False) for i in(5,6)]
    nv=g.fabric(60,60,180,240,size=90);bl=g.fabric(1500,1560,1640,1800,size=110);gold=g.fabric(860,1880,1060,1960,size=40);li=g.cut(50,505,960,602,key=(44,44,64),tol=50,soft=24)
    p=a.pants('tight',nv,hem=.34,decos=[a.stripe(90,24,bl,y0=1.05,y1=.648,edge=(3.,gold)),a.frieze(li,.650,.600,n=1,r=.076),a.ring(.592,3,gold),a.frieze(li,.445,.405,n=1,r=.066) if 0 else a.ring(.36,3,gold),a.seam(270)],most=.012,under=[13,14])
