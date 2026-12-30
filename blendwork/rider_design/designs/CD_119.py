"""CD_119: his own slate tunic with its leather edges, only shorter, the waist as on foot, over slate trousers wound with leather; belt, medallions and sword as before"""
from atelier import *
from kit import pictures
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,2]});a.drop([18,19])
    sl=g.fabric(1100,1600,1660,1880,size=120);lea=g.fabric(1850,1190,1930,1370,size=70);iron=g.fabric(860,650,900,720,size=40);dk=sl.dyed(k=.72)
    p=a.pants('regular',dk,hem=.375,under=[9,10,11,12],decos=[a.ring(.540,9,lea),a.ring(.553,3,iron),a.ring(.527,3,iron),a.seam(90),a.seam(270)])
    a.mine(sl,([2],dict(y0=1.04,low=.60,fold=True)),([0],dict(y0=1.04,low=.60,fold=True,out=.012)),H=.66,front=.04,back=.23,flare=.10)
    P_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==17)&(P_[:,1]<1.12)))   # the end of the scarf came through under the belt
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([11,12],.008,skin=False,band=(.36,.45))]   # the trousers came through the tops of the boots
    g.last=[*getattr(g,'last',[]),lambda:a.asis([31],out=.010)]   # the strap over the bare back sank into the skin
