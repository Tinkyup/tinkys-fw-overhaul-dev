"""CD_101: full cream trousers with the tan triangles of his underskirt between gold lines, tucked into his grey stockings and gold anklets; the black coat tails and sashes end over the thighs with their edges"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[2,3,4,20,25,30]});a.drop([4]);[a.coat(i,.80,slim=.45) for i in(2,3)];a.coat(25,.82,slim=.7);[a.tier(i,None,.80,k=.55,on=[2,3],hip=i==20) for i in(20,30)]
    wh=g.fabric(640,1040,720,1260,size=90);tri=g.cut(28,1378,232,1446);gold=g.fabric(420,780,760,840,size=40);bl=g.fabric(1240,1200,1360,1500,size=90)
    p=a.pants('regular',wh,hem=.37,flare=.013,decos=[a.frieze(tri,.600,.540,n=4,r=.090),a.ring(.612,8,bl),a.ring(.528,8,bl),a.ring(.612,2.4,gold),a.ring(.528,2.4,gold),a.stripe(90,26,bl,y0=1.05,y1=.612,edge=(3.4,gold)),a.seam(270,ink=(150,140,130))]);g.inside(D,p,[31,32],gap=.003) if 0 else None
