"""CD_131: plum trousers with tan riding patches cut to the point of his robe's flounce and sewn with its double seam, ribbed cuffs, over his own dark stockings and shoes; his own plum skirt and tan robe with its panels before and behind, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape
    pl=g.fabric(300,830,1100,900,size=110);tan=g.fabric(470,300,940,450,size=110);tr=g.fabric(40,1600,680,1640,size=50);rib=g.fabric(1810,1950,1980,2030,size=60);ink=(70,48,36)
    def patch(c):
        z=[(-125,1.05),(-125,.67),(-90,.585),(0,.69),(90,.585),(180,.69),(270,.585),(305,.67),(305,1.05)];a.field(z,tan)(c)
        for o in(0.,.013):c.groove(c.line([(x,y+.018+o) for x,y in z[1:-1]],1.2),.7,ink)
        c.put(c.line(z[1:-1],5),tr,up=.9,ao=.4,aomm=3)
    p=a.pants('regular',pl,hem=.49,decos=[patch,a.field([(-125,.535),(305,.535),(305,.40),(-125,.40)],rib),a.pleats(34,.535,.50,ink),a.seam(270)]);g.outside(p,D,[6,7],.49,.54)
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[0,1])&(P[:,1]<1.075)&(g.e.on(D,'Arm|Hand|Elbow|Finger')<.2)));H,f_,b_,w_=a.short(.67,.07,.14,.12);lo=H   # taken up, the plum robe tore at its slit before the lap (critics, 2026-12-30): made new, cut to a point over the tan one, both with their double seam
    def draw(c):
        z=[(4,1.14),(5,lo+.150),(24,lo+.085),(52,lo+.075),(90,lo+.030),(128,lo+.075),(156,lo+.085),(175,lo+.150),(176,1.14)];m=c.poly(z);c.put(m,pl,up=1.8,ao=.7,aomm=7)
        for l,f_ in ((z[1:-1],m),([(-9,lo+.009),(190,lo+.009)],1.)):k=c.line(l,15)*f_;c.put(k,tr,up=.8,ao=.4,aomm=3);c.ink(k,1.,ink)
        c.ink(c.line(z[1:-1],2.),1.4,ink)
        for o in(.020,.031):c.groove(c.line([(-9,lo+o),(190,lo+o)],1.1),.6,ink)
        for t in (22,44,68,90,112,136,158):c.groove(c.line([(t*.9+9,1.03),(t,lo+.11)],1.6),.7,(52,34,56))
        for t in (0,180):c.groove(c.line([(t,1.03),(t,lo+.03)],1.6),.6,ink)
    a.skirt(tan,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
