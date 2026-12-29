"""CD_005x: his own black and violet legs with their gold lines stay; his own black coat tails, the draped cloth with the gold border and the violet hip cloth, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1]});a.legs([0]);H=.83
    bk=g.fabric(1100,1100,1300,1500,size=120) if 0 else g.fabric(1130,560,1330,860,size=60);bk=g.fabric(1060,1240,1300,1700,size=140);gold=g.fabric(1010,1840,1060,1980,size=36)
    P0_=g.e.sh[D]['P0'];M_=(np.abs(P0_[:,0])<.150)&(P0_[:,2]>.02)   # the long front panels of blue, white and black
    a.mine(bk,([9,10],dict(y0=1.06,low=.64,fold=True)),([13],dict(y0=1.06,wide=.20,low=.64,fold=True,out=.010)),([1],dict(y0=1.05,low=.66,fold=True,out=.010,lining=False,where=~M_)),H=.68,front=.11,back=.27)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([1],y0=.99,k=.33,tilt=.50,out=.030,narrow=0,mask=M_)]
