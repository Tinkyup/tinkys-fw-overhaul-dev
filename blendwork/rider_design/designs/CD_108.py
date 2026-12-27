"""CD_108: cream trousers with the violet border and the gold cords and rings of his cape at the knee, in his own strapped boots; the skirt ends over the thighs under the fur"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(front=[4]);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();s=[i for i in range(pc.max()+1) if (pc==i).any() and .59<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.66];a.ready({D:[0,1]+s});a.drop([1]+s);a.coat(0,.80,slim=.5,cut=False)
    cr=g.fabric(760,1640,900,1900,size=120);vi=g.fabric(1380,1500,1600,1900,size=110);cord=g.cut(1700,1925,2020,2015,key=(62,52,74),tol=44,soft=20);gold=g.fabric(900,1280,1000,1330,size=40)
    def loops(c):
        n=5
        for i in range(-1,n+1):
            x=-90+72*i;m=c.line([(x-26,.60),(x-20,.655),(x-6,.685),(x-10,.735)],3.6);k=c.line([(x+26,.60),(x+20,.655),(x+6,.685),(x+10,.735)],3.6)
            for z in(m,k):c.put(z,gold,up=1.2,ao=.4,aomm=3);c.ink(z,1.,dark(gold))
            for s in(-10,10):t=np.linspace(0,2*np.pi,20);z=c.line(np.c_[x+s+4.5*np.cos(t),.742+.0068*np.sin(t)],3.,True);c.put(z,gold,up=1.2);c.ink(z,1.,dark(gold))
    p=a.pants('regular',cr,hem=.425,decos=[a.field([(-125,.775),(305,.775),(305,.595),(-125,.595)],vi,edge=(3.4,gold)),loops,a.seam(270,ink=(130,122,110))],under=[8,9,12,13])
