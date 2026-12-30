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
    # the robe made anew for the saddle, straight from under the plates (gathered up it stood off like a dome and its scales were pulled apart): the scales in their pointed field before and behind the hip
    q=g.e.sh[D];v=np.flatnonzero((pc==0)&~w&~h&(P[:,1]<1.05));q['drop'][v]=9;q['done'][v]=True;a.drop(s)
    ink=dark(bl,.5);tail=lambda x:np.where(x<90,.865-.11*(1-np.abs(x-38)/52),.865-.11*(1-np.abs(x-150)/60))   # how far down the scales reach
    def draw(c):
        for x_ in (16,60,84,108,172):c.groove(c.line([(x_,.86),(x_+1.5,.70)],1.6),.7,ink)
        dy=.040;dx=11.
        for r in range(8):
            y=1.02-r*dy*.62
            for k in range(0,18):
                x=2+k*dx+(dx/2 if r%2 else 0)
                if y-.02<tail(x)+.02 or x>184:continue
                q_=[(x,y+.024),(x+dx*.44,y+.004),(x,y-.024),(x-dx*.44,y+.004)];m=c.poly(q_);c.put(m,gold,up=1.5,ao=.6,aomm=4);c.ink(c.line(q_,1.2,True),1.,dark(gold));c.groove(c.line([(x,y+.018),(x,y-.016)],1.1),.45,dark(gold))
        c.groove(c.line([(0,.88),(0,.60)],2.),1.1,ink);c.groove(c.line([(-9,.688),(190,.688)],1.2),.5,ink)
    g.keepguide=True   # the robe drawn above stays, the hip plates lie on it
    a.mine(bl,([0],dict(where=~w&h,y0=1.03,low=.69,out=.006,relief=.5,lining=False)),H=.68,front=.06,back=.12,flare=.20,top=1.08,lift=.002,swing=.35,ppm=560,decos=[draw])
    g.ironed={}   # one line from the belt over the lap
