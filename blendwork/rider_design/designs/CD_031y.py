"""CD_031y: her own layered skirt, only shorter: black under bronze, red drape, frill and scarf, joined at the rolled waistband as on foot; black riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(150,150,400,600,size=130);org=g.fabric(1250,1332,1600,1350,size=14);gold=g.fabric(1330,1925,1420,2030,size=40);red=g.fabric(560,920,760,1040,size=60)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(bl,([1,36],dict(y0=1.02,low=.60,fold=True,relief=.6,up=.03)),([11],dict(y0=1.02,low=.60,fold=True)),([0],dict(y0=1.06,low=.60,fold=True,relief=.7,out=.014)),H=.63,front=.06,back=.20,flare=.20);a.follow([7],1,size='ride')
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([4],y0=0.97,k=0.46,tilt=0.42,out=0.022,at=.12,narrow=.1),)]   # front panels whole over the lap
