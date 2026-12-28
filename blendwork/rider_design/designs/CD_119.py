"""CD_119: his slate tunic whole and short, with the leather edge along hem and sides, over slate trousers wound with leather; belt, medallions and sword as before"""
from atelier import *
from kit import pictures
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,2]});a.drop([2,18,19]);P=g.e.sh[D]['P0'];pc=a.pc();uv=g.e.sh[D]['uv']%1;bc=pictures(g.m)['BC'];c=bc[(uv[:,1]*bc.shape[0]).astype(int)%bc.shape[0],(uv[:,0]*bc.shape[1]).astype(int)%bc.shape[1]].astype(int);leather=(c[:,0]>c[:,2]+12)&(P[:,1]>1.03);g.e.cover(D,np.flatnonzero((pc==0)&((P[:,1]<1.085)|(P[:,1]<1.13)&(abs(uv[:,1]-.796)<.012))&~leather));g.e.cover(D,np.flatnonzero((pc==17)&(P[:,1]<1.10)))
    sl=g.fabric(1100,1600,1660,1880,size=120);lea=g.fabric(1850,1190,1930,1370,size=70);iron=g.fabric(860,650,900,720,size=40);dk=sl.dyed(k=.72)
    p=a.pants('regular',dk,hem=.375,under=[9,10,11,12],decos=[a.ring(.540,9,lea),a.ring(.553,3,iron),a.ring(.527,3,iron),a.seam(90),a.seam(270)])
    H=.80
    def edge(c):
        for x in(74,):m=c.line([(x,H-.05),(x,1.2)],12);c.put(m,lea,up=.9);c.ink(m,1.2,(40,28,20));[c.groove(c.line([(x-3,y),(x+3,y+.012)],1.3),.8,(40,28,20)) for y in np.arange(H+.02,1.1,.022)]
    a.skirt(sl,H,front=.06,back=.13,top=1.14,on=[],over=[27,28,29],flare=.09,lift=.004,pleats=10,depth=.003,decos=[a.pleats(10,1.05,H+.05,(34,40,50)),edge,a.ring(H+.010,12,lea),a.ring(H+.020,2,iron)])
