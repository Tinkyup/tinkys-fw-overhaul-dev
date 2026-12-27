"""CD_106: steel-blue trousers with rows of the gold scales from his robe over the knee, in his own strapped boots; the robe ends over the thighs under its own scales"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.93,also=[0]);D=g.shape;a.drop([8,12,14,15,19,74,116,121]);P=g.e.sh[D]['P0'];pc=a.pc();s=[i for i in range(81,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()<.800 and P[pc==i][:,1].max()<1.05 and i not in(1,2)];a.ready({D:[0]+s});a.drop(s);g.crop(D,[0],.822);
    bl=g.fabric(1100,560,1240,700,size=120);gold=g.fabric(560,1080,640,1130,size=30) if 0 else g.fabric(20,1220,80,1260,size=36);dk=g.fabric(1040,1250,1160,1440,size=60)
    def scales(c):
        for r,(y,k) in enumerate([(.70,1.),(.668,1.),(.636,1.)]):
            n=9
            for i in range(-1,n+1):
                x=-90+360/n*(i+.5*(r%2));w=360/n*.46;q=[(x,y+.026),(x+w,y+.004),(x,y-.030),(x-w,y+.004)];m=c.poly(q);c.put(m,gold,up=1.4,ao=.5,aomm=3);c.ink(c.line(q,1.2,True),.9,dark(gold));c.groove(c.line([(x,y+.02),(x,y-.022)],1.2),.5,dark(gold))
    p=a.pants('regular',bl,hem=.41,decos=[scales,a.ring(.590,8,dk),a.seam(270)],under=[1,2])
