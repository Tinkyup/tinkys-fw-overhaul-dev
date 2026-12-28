"""CD_088y: his teal tunic whole and short with the cream arrows and the corded hem, over it the violet strips with their arches and fringes, before and behind; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([3,4,21,50,51,*range(22,52)])
    te=g.fabric(1570,860,1740,1120,size=80).dyed((40,104,106));cr=g.fabric(1590,1890,1640,2040,size=24).dyed((222,196,156));vi=g.fabric(1730,1330,1840,1420,size=40);t=g.cut(1656,1300,1862,1630,key=(188,188,188),tol=20,soft=10);H=.80
    def arrow(c):
        for x in(46,134):
            m=c.poly([(x-3,1.2),(x+3,1.2),(x+3,H+.075),(x+9,H+.075),(x,H+.035),(x-9,H+.075),(x-3,H+.075)]);c.put(m,cr,up=.8);c.ink(m,1.1,(90,70,50))
    a.skirt(te,H,front=.06,back=.13,top=1.14,on=[(D,0)],flare=.12,lift=.016,decos=[arrow,a.fringe(190,H+.012,H-.05,cr,(120,96,70))])
    k=dict(top=1.13,on=[(D,0)],point=.0);a.tab(vi,t,24,.845,w=12.,lift=.023,name="skirt front",**k);a.tab(vi,t,180,.945,w=12.,lift=.024,**k)
    K=g.e.named('Add')[0];a.above([26],K,gap=.005);a.above([31,30],K,gap=.005)
