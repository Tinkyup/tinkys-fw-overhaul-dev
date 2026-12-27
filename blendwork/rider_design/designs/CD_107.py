"""CD_107: dark red breeches with the gold horns of her skirt's hem, over her own stockings and bone greaves; the skirt and the chains of bone plates end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;K=g.e.named('Dress_Keep')[0];Z=g.e.named('PartsA__')[0];P=g.e.sh[Z]['P0'];pc=a.pc(Z);low=[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i][:,1].max()<.86];Y=g.e.named("PartsA_Keep")[0];a.ready({D:[2],K:[0],Z:low,Y:[1,2,6]});Q=g.e.sh[Y]
    for i in(1,2,6):   # the inner feathers under the cape, short enough to stay above the thigh
        v=np.flatnonzero(a.pc(Y)==i);R=Q["P0"][v];t=R[np.argmax(R[:,1])];w=np.linalg.svd(R-R.mean(0),full_matrices=False)[2][0];Q["P"][v]=R-.40*((R-t)@w)[:,None]*w;Q["done"][v]=True
    0;a.drop(low,Z);a.drop([2]);a.shift([13,23,31,99,100,101],dy=.075);a.coat(0,.80,slim=.5,sh=K);a.tier(1,None,.80,k=.55,sh=K,on=[0],hip=True,top=1.02)
    red=g.fabric(300,250,700,600,size=110);horn=g.cut(556,785,752,850,key=(116,30,28),tol=50,soft=20);bone=g.fabric(1650,560,1900,620,size=26,grain=.4);dk=g.fabric(1100,40,1600,180,size=90)
    p=a.pants('tight',red,hem=.45,decos=[a.frieze(g.cut(560,770,680,856,key=(116,30,28),tol=50,soft=20),.640,.585,n=6,r=.076) if 0 else a.motif(g.cut(560,775,676,852,key=(116,30,28),tol=50,soft=20),6,.625,.045,r=.078),a.ring(.592,3.4,bone),a.ring(.660,3.4,bone),a.stripe(90,18,dk,y0=1.05,y1=.675,edge=(3,bone)),a.seam(270)],most=.012,under=[8,9])
