"""CD_125: the red drape short over her right hip, with its black flame border before and behind and the black edge along the hem; dark riding shorts up to the belt with an ember edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.0)))
    dk=g.fabric(100,970,340,1030,size=50);em=g.fabric(1440,1060,1550,1400,size=70).dyed((150,42,46));bk=g.fabric(1600,1540,1880,1640,size=24) if 0 else dk
    a.shorts(dk,top=1.13,decos=[a.ring(.786,4,em),a.seam(90),a.seam(270)]);fl=g.cut(1818,820,1892,1200);H=.735
    def edge(c):
        for x,s in((14,1),(155,-1)):
            for y in(.80,.93,1.06):c.stamp(fl,[(x-9*s,y+.065),(x+9*s,y+.065),(x+9*s,y-.065),(x-9*s,y-.065)])
            m=c.line([(x-7.5*s,H-.02),(x-7.5*s,1.2)],8);c.put(m,bk)
        m=c.poly([(-10,H+.014),(195,H+.014),(195,H-.05),(-10,H-.05)]);c.put(m,bk);c.ink(m,1.2,(20,14,14))
    a.skirt(em,H,top=1.09,on=[],over=[16,23],front=.06,back=.125,span=(4.,164.),side=(-1,),flare=.14,lift=.010,pleats=10,depth=.003,decos=[edge])
