"""CD_049: her own mulberry skirt with the dark kilt behind and the cream apron before, only shorter, under the belt as on foot; belts, bags and bow are her own, her own laced sandals below; mulberry riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();H=.725
    mu=g.fabric(420,640,1000,710,size=100);pl=g.fabric(1250,1560,1400,1640,size=70);cr=g.fabric(560,1500,680,1720,size=70);fr=g.fabric(480,1400,700,1750,size=60).dyed((166,142,112));pk=g.cut(140,8,2040,100);em=a.lines(530,1838,694,1962,tol=26);dk=(60,36,44)
    a.shorts(mu,decos=[a.ring(.786,4,pl),a.seam(90),a.seam(270)]);a.drop([27,28])   # the long ends of the bow went through the saddle
    a.rigid([4,39]);a.mine(mu,([0],dict(y0=1.02,relief=.5,sew=.04)),H=.62,front=.06,back=.21,flare=.22);a.follow([57,58],0,size='ride')
    a.forward(y0=.96,k=.36,tilt=.46)   # the front panel whole over the lap
