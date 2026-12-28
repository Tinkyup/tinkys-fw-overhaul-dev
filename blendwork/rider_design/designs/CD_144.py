"""CD_144: his blue tunic whole and short with the grey lozenges along its hem, a white pleat before; sash, bag, book and cloak as they were, the cloak above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;n=D;P=g.e.sh[n]['P0'];pc=g.e.pieces(n);g.e.cover(n,np.flatnonzero((pc==0)&(P[:,1]<1.045)))
    a.drop([5,9])   # the sash's ends behind lay folded on the saddle, under the long coat
    bl=g.fabric(980,1700,1700,1900,size=130).dyed((30,64,94));gy=g.fabric(1000,2010,1700,2034,size=20).dyed((104,120,134));wh=g.fabric(740,1275,1080,1320,size=40);H=.80
    def hem(c):
        m=c.poly([(-10,H+.012),(195,H+.012),(195,H-.05),(-10,H-.05)]);c.put(m,gy,up=.6);c.ink(m,1.1,(20,36,54))
        for x in np.arange(0,190,10.):m=c.poly([(x,H+.060),(x+4.6,H+.038),(x,H+.016),(x-4.6,H+.038)]);c.put(m,gy,up=.5);c.ink(m,1.,(24,44,64))
        m=c.poly([(-6,1.2),(6,1.2),(8,H-.05),(-8,H-.05)]);c.put(m,wh,up=.3)
        for x in(-3,0,3):c.groove(c.line([(x*.6,1.1),(x,H)],1.3),.8,(140,136,130))
        for s in(-1,1):m=c.line([(6*s,1.2),(8.5*s,H-.05)],6);c.put(m,gy,up=.9);c.ink(m,1.,(20,36,54))
    a.drop([14,15]);cu=g.fabric(980,1700,1700,1900,size=130).dyed((44,56,72))
    def side(c):   # the coat's border of diamonds goes down the outside of the leg and round above the boot
        for y in np.arange(.80,.60,-.040):m=c.poly([(90,y+.018),(97,y),(90,y-.018),(83,y)]);c.put(m,gy,up=.5);c.ink(m,1.,(24,34,46))
        m=c.line([(-120,.560),(300,.560)],7);c.put(m,gy,up=.6);c.ink(m,1.,(24,34,46))
    p=a.pants('regular',cu,hem=.45,decos=[side,a.seam(270)],under=[1,2]);g.inside(p,D,[1,2],gap=.003,wide=2)
    a.skirt(bl,H,front=.06,back=.13,top=1.08,on=[],flare=.10,lift=.003,decos=[hem])
    a.drop([10,26,27,50]);a.rigid([11,19,20,23,24,51],size=.62,move=(-.005,-.005,-.075),lean=4)   # one of the two bags, smaller, on the hip behind the thigh: the other hung through the back of the saddle
