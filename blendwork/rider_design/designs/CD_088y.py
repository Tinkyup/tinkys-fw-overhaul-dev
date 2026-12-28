"""CD_088y: his own teal tunic with the cream arrows, the violet strips and their tassels, only a little shorter; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;te=g.fabric(1570,860,1740,1120,size=80);P=g.e.sh[D]['P0'];pc=a.pc()
    a.mine(te,([3,4],dict(y0=1.0,low=.78)),([21],dict(y0=1.0,low='own',wide=.20,out=.006)),([50,51],dict(y0=1.0,low='own',out=.010)),H=.69,front=.11,back=.27)
    for i in range(22,50):
        k=pc==i
        if k.any() and P[k,1].max()<.86:c=P[k].mean(0);a.follow([i],21 if c[2]<0 else 50 if c[0]<0 else 51,size=.8)
