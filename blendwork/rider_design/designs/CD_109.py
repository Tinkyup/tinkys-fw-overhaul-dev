"""CD_109: slate trousers with dark side panels and the gold cords and rings of his robe, gathered into dark ribbed boots; robe, front and back ends lie over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.84,also=[19,21,23],front=[20,16]);D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1,3,4],K:[0]});a.drop([1]);a.drop([0],K);[a.coat(i,.80,slim=.6) for i in(3,4)]
    sl=g.fabric(1500,1450,1620,1650,size=110);dk=g.fabric(1160,900,1300,1100,size=110);nv=g.fabric(860,1830,1400,1880,size=60);gold=g.fabric(100,430,440,470,size=50)
    def cord(c):
        for s in(1,-1):
            x=90+s*20;m=c.line([(x,1.0),(x,.66)],4.2);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[x+5*np.cos(t),.652+.0085*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('straight',sl,hem=.238,flare=.006,decos=[a.field([(58,1.05),(122,1.05),(118,.62),(90,.585),(62,.62)],dk,edge=(6,nv)),cord,a.field([(-125,.46),(305,.46),(305,.20),(-125,.20)],nv),a.pleats(30,.455,.25,(20,24,32)),a.seam(270)])
