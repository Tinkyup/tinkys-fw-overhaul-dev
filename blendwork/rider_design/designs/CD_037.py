"""CD_037: cream breeches with the lilac diamonds and dark points of her gown's hem above the knee, tucked into her laced shoes; panels of the gown with the same hem at the hips, her navy apron and train end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();fr=[i for i in range(pc.max()+1) if P[pc==i][:,1].max()<.30 and np.hypot(P[pc==i][:,0],P[pc==i][:,2]).mean()>.175];a.ready({D:[0,4,9]+fr});a.drop(fr);0
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40);lil=g.fabric(1960,900,2010,1600,size=40)
    hem=a.turn(g.cut(1722,1025,1910,1495,key=(232,212,192),tol=64,soft=16))
    p=a.pants('tight',cr,hem=.345,close=.385,decos=[a.frieze(hem,.665,.535,n=1,r=.075),a.ring(.528,4,gold),a.seam(270,ink=(150,130,110))],most=.012,under=[16,17])
    a.tier(0,None,.79,k=.38,top=.985,on='legs',gap=.008,tuck=.035);g.inside(p,D,[0],gap=.004,wide=2,deep=.03);a.tier(4,None,.755,k=.38,top=.99,on=[0],hip=True);a.tier(9,None,.77,k=.38,top=.99,on=[0])
