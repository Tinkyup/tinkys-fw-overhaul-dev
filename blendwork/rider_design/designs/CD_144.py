"""CD_144: his own blue tunic with the grey lozenges along its hem, only shorter, the waist as on foot; sash, bag, book and cloak as they were, the cloak above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;n=D;P=g.e.sh[n]['P0'];pc=g.e.pieces(n)
    a.drop([5,9])   # the sash's ends behind lay folded on the saddle, under the long coat
    bl=g.fabric(980,1700,1700,1900,size=130).dyed((30,64,94));gy=g.fabric(1000,2010,1700,2034,size=20).dyed((104,120,134));wh=g.fabric(740,1275,1080,1320,size=40)
    a.drop([14,15]);cu=g.fabric(980,1700,1700,1900,size=130).dyed((44,56,72))
    def side(c):   # the coat's border of diamonds goes down the outside of the leg and round above the boot
        for y in np.arange(.80,.60,-.040):m=c.poly([(90,y+.018),(97,y),(90,y-.018),(83,y)]);c.put(m,gy,up=.5);c.ink(m,1.,(24,34,46))
        m=c.line([(-120,.560),(300,.560)],7);c.put(m,gy,up=.6);c.ink(m,1.,(24,34,46))
    p=a.pants('regular',cu,hem=.388,decos=[side,a.seam(270)],under=[1,2]);g.inside(p,D,[1,2],gap=.003,wide=2)
    a.mine(bl,([0],dict(y0=1.05,sew=.03,low=('half',0.62,100,145))),H=.66,front=.11,back=.27)
    a.drop([10,26,27,50]);a.rigid([12,28,33],turn=-20,move=(0,.03,.02));a.rigid([11,19,20,23,24,51],size=.62,move=(-.005,-.005,-.075),lean=4)   # one of the two bags, smaller, on the hip behind the thigh: the other hung through the back of the saddle
