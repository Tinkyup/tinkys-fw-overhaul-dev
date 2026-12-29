"""CD_115: white trousers laced with black cords like his sleeves, in his own golden greaves; his own white and red skirts with their ruffles, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,3]});
    wh=g.fabric(60,1030,800,1150,size=100);bk=g.fabric(950,980,1350,1150,size=80);gold=g.fabric(1000,1770,1060,1880,size=40)
    p=a.pants('regular',wh,hem=.42,decos=[a.lace(92,1.0,.60,24,bk,gold,bk,n=9,mm=7),a.lace(180,.70,.48,14,bk,gold,bk,n=5,mm=5),a.seam(270,ink=(110,110,130))],under=[7,8])
    C=g.e.sh[D];P=C['P0'];uv=C['uv']%1;g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<1.14)&(P[:,2]<-.03)&(uv[:,0]<.17)&(uv[:,1]<.26)|(a.pc()==4)&(P[:,1]<1.12)&(P[:,2]<-.03)))   # the leather end of the back plate stood out under the cape; the red skirt lies whole under it
    a.mine(wh,([3],dict(y0=1.06,relief=.3,out=-.010)),([0],dict(y0=1.06,low=.66,fold=True,relief=.6,out=.026)),H=.68,front=.11,back=.21)
    pc=a.pc();g.last=[*getattr(g,'last',[]),lambda:a.lap([14],y0=1.0,k=.40,tilt=.25,out=.020,narrow=0,back=True)];X=g.e.sh[D]["P"];v=np.flatnonzero(np.isin(pc,[15,29]));X[v,0]+=.012;X[v,2]+=.004;g.loose=[*getattr(g,"loose",[]),(D,15),(D,29)]
    a.forward(y0=1.0,k=.42,tilt=.66)   # the front panel whole over the lap
