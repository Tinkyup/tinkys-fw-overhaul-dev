"""CD_097y: burgundy breeches with her belt's braids and studs above the knee and the orange stripes of her scarf, in her own golden greaves and orange thigh wraps"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;w=a.find(.50,.86);Z=g.e.named('Acc')[0];a.ready({Z:list(range(a.pc(Z).max()+1))});[a.coat(i,h,slim=.9,top=.94,sh=Z,cut=False) for i,h in((0,.805),(3,.79))]
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    p=a.pants('tight',bu,hem=.46,decos=[a.frieze(belt,.560,.500,n=1,r=.070),a.ring(.565,4,gold),a.ring(.496,4,gold),a.ring(.481,4,org),a.stripe(90,8,org,y0=1.05,y1=.60,edge=(2.4,gold)),a.seam(270)],most=.011,least=.002,under=[12,13,36,38]+w)
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==44)&(q["P"][:,1]<1.03));r=np.hypot(q["P"][v,0],q["P"][v,2]);k=1+.020*np.clip((1.03-q["P"][v,1])/.05,0,1)/r;q["P"][v,0]*=k;q["P"][v,2]*=k;q["done"][v]=True
    g.inside(p,g.e.named('Acc')[0],[0,1,5],gap=.006,wide=2)
