"""CD_131: plum trousers with tan riding patches cut to the point of his robe's flounce and sewn with its double seam, ribbed cuffs, over his own dark stockings and shoes; over them his robe short and whole all round, tan down to its pointed double seam and plum below, with the plum panel before and behind in its tan binding, ribbed at the end"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([1]);g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.055)))
    pl=g.fabric(300,830,1100,900,size=110);tan=g.fabric(470,300,940,450,size=110);tr=g.fabric(40,1600,680,1640,size=50);rib=g.fabric(1810,1950,1980,2030,size=60);ink=(70,48,36)
    def patch(c):
        z=[(-125,1.05),(-125,.67),(-90,.585),(0,.69),(90,.585),(180,.69),(270,.585),(305,.67),(305,1.05)];a.field(z,tan)(c)
        for o in(0.,.013):c.groove(c.line([(x,y+.018+o) for x,y in z[1:-1]],1.2),.7,ink)
        c.put(c.line(z[1:-1],5),tr,up=.9,ao=.4,aomm=3)
    p=a.pants('regular',pl,hem=.49,decos=[patch,a.field([(-125,.535),(305,.535),(305,.40),(-125,.40)],rib),a.pleats(34,.535,.50,ink),a.seam(270)]);g.outside(p,D,[6,7],.49,.54)
    H=.775;bn=g.fabric(40,1600,680,1640,size=50);lie=[4,19,21,23,25,27,31,32,34];pts=lambda o:[(-20,H+.075+o),(0,H+.075+o),(45,H+.075+o),(90,H+.022+o),(135,H+.075+o),(180,H+.075+o),(200,H+.075+o)]
    def robe(c):
        z=pts(0);c.put(c.poly([(-20,1.2)]+z+[(200,1.2)]),tan,up=.5);[c.groove(c.line(pts(o),1.3),.8,ink) for o in(0,.012,.022)];c.groove(c.line([(-20,H+.010),(200,H+.010)],1.1),.6,(40,24,44))
    a.skirt(pl,H,top=1.075,front=.06,back=.13,flare=.17,lift=.003,on=[],over=lie,pleats=12,depth=.003,decos=[robe])
    def panel(x0,lo):
        def d(c):
            for s_ in(-1,1):m=c.line([(x0+s_*17,1.2),(x0+s_*12.2,1.0),(x0+s_*10.8,.93),(x0+s_*10.8,lo-.02)],7);c.put(m,bn,up=.7);c.ink(m,1.,ink)
            m=c.poly([(x0-13,lo+.022),(x0+13,lo+.022),(x0+13,lo-.02),(x0-13,lo-.02)]);c.put(m,rib,up=.7);c.ink(m,1.1,ink)
            for x in np.arange(x0-11,x0+12,1.8):c.groove(c.line([(x,lo+.020),(x,lo-.02)],1.),.6,ink)
        return d
    a.tab(pl,None,0,.815,w=12.,top=1.075,point=0.,lift=.012,flare=.18,on=[],over=lie,decos=[panel(0,.815)]);a.tab(pl,None,180,.875,w=12.,top=1.075,point=0.,lift=.012,flare=.18,on=[],over=lie,decos=[panel(180,.875)])
