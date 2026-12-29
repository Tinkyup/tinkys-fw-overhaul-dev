"""CD_106: his own steel-blue robe with its golden scales, only shorter, under the belts as on foot; steel-blue trousers with rows of the scales over the knee, in his own strapped boots"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([8,12,14,15,19,74,116,121]);P=g.e.sh[D]['P0'];pc=a.pc()
    bl=g.fabric(1100,560,1240,700,size=120);gold=g.fabric(560,1080,640,1130,size=30) if 0 else g.fabric(20,1220,80,1260,size=36);dk=g.fabric(1040,1250,1160,1440,size=60)
    def scales(c):
        for r,(y,k) in enumerate([(.70,1.),(.668,1.),(.636,1.)]):
            n=9
            for i in range(-1,n+1):
                x=-90+360/n*(i+.5*(r%2));w=360/n*.46;q=[(x,y+.026),(x+w,y+.004),(x,y-.030),(x-w,y+.004)];m=c.poly(q);c.put(m,gold,up=1.4,ao=.5,aomm=3);c.ink(c.line(q,1.2,True),.9,dark(gold));c.groove(c.line([(x,y+.02),(x,y-.022)],1.2),.5,dark(gold))
    p=a.pants('straight',bl,hem=.41,decos=[scales,a.ring(.590,8,dk),a.seam(270)],under=[1,2])
    s=[i for i in range(20,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.05 and np.ptp(P[pc==i],0).max()<.25];lo=[i for i in s if P[pc==i,1].min()<.60];a.drop(lo)
    w=a.bycolour([0],lambda c,p:c[2]>2.15*c[0] or c[2]>1.7*c[0] and p[:,1].min()>.80,top=1.10);g.e.cover(D,np.flatnonzero(w))   # the dark inside of robe and hip plates, which came through
    h=a.bycolour([0],lambda c,p:p[:,1].min()>.80,top=1.10)   # hip plates with their cloth edge: they lie on the robe
    a.mine(bl,([0],dict(where=~w&~h,y0=1.03,low=.66,fold=True,lining=False)),([0],dict(where=~w&h,y0=1.03,low=.69,out=.006,relief=.5,lining=False)),H=.685,front=.11,back=.27)
    a.follow([i for i in s if i not in lo],0,size='ride')
    g.ironed={}   # one line from the belt over the lap
