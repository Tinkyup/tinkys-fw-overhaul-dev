"""CD_052: his tunic ends on the thigh: a short tunic skirt with the grey border all round and down the front, its two turquoise scrolls below the belt, closed with his own knots, over his own wide trousers"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([2]);cr=g.fabric(480,1300,1250,1500,size=90);gr=g.fabric(1330,1960,1600,2000,size=18).dyed((166,160,140));ln=(110,106,96);H=.72
    sc=a.vivid(596,1120,1046,1330)
    def border(c):
        m=c.poly([(-20,H-.05),(200,H-.05),(200,H+.030),(-20,H+.030)]);c.put(m,gr);c.ink(m,1.2,ln)
        m=c.poly([(-4.5,H-.05),(4.5,H-.05),(4.5,1.2),(-4.5,1.2)]);c.put(m,gr,up=.5);c.ink(m,1.2,ln);c.groove(c.line([(0,H-.05),(0,1.2)],1.2),.8,ln)
        t=np.linspace(0,np.pi,40);l=np.c_[72-17*np.cos(t),H+.026+.088*np.sin(t)];b=c.line(l,11);c.put(b,gr);c.ink(b,1.2,ln)   # the round arch of his border
        a.emblem(sc,0,.962,.078,r=.18)(c)
    kn=[21,22,23,26,27,28,32,33,34,50,51,52]
    a.skirt(cr,H,top=1.12,front=.05,back=.125,on=[(D,4)],flare=.12,lift=.004,over=[5,6],decos=[border])
    P=g.e.sh[D]['P0'];pc=a.pc();lo=[i for i in kn if P[pc==i,1].max()<.82];a.drop(lo);a.above([i for i in kn if i not in lo],gap=.010)
    q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc();v=np.flatnonzero(np.isin(pc,[12,13,37,38,49,55]));X[v,2]-=.020*np.clip((1.08-P[v,1])/.06,0,1);q['done'][v]=True
