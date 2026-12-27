"""CD_131: plum trousers with tan riding patches cut to the point of his robe's flounce and sewn with its double seam, ribbed cuffs, over his own dark stockings and shoes; robe and panels end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.90,also=[0]);D=g.shape;a.ready({D:[0,1]});a.coat(1,.80,slim=.42,cut=False);a.coat(0,.80,slim=.5,top=1.0,cut=False);P=g.e.sh[D]['P'];v=(a.pc()==0)&(P[:,1]<1.0);P[v,2]*=1.05
    pl=g.fabric(300,830,1100,900,size=110);tan=g.fabric(470,300,940,450,size=110);tr=g.fabric(40,1600,680,1640,size=50);rib=g.fabric(1810,1950,1980,2030,size=60);ink=(70,48,36)
    def patch(c):
        z=[(-125,1.05),(-125,.67),(-90,.585),(0,.69),(90,.585),(180,.69),(270,.585),(305,.67),(305,1.05)];a.field(z,tan)(c)
        for o in(0.,.013):c.groove(c.line([(x,y+.018+o) for x,y in z[1:-1]],1.2),.7,ink)
        c.put(c.line(z[1:-1],5),tr,up=.9,ao=.4,aomm=3)
    p=a.pants('regular',pl,hem=.49,decos=[patch,a.field([(-125,.535),(305,.535),(305,.40),(-125,.40)],rib),a.pleats(34,.535,.50,ink),a.seam(270)]);g.outside(p,D,[6,7],.49,.54)
