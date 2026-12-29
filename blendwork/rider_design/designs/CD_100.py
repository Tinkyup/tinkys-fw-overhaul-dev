"""CD_100: her own navy gown with its magenta chain and the magenta drape over it, only shorter, under the draped sashes as on foot; navy riding shorts with a magenta edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;navy=g.fabric(1260,1560,1600,1900,size=60);mag=g.fabric(130,1330,600,1700,size=60).dyed((186,74,180))
    a.drop([53,55,44,45,60,61,74,75]);a.shorts(navy,decos=[a.ring(.786,4,mag),a.seam(90),a.seam(270)])
    a.mine(navy,([1],dict(y0=.97,sew=.04)),([0],dict(y0=.97,low=.60,fold=True,out=.026,relief=.4)),H=.62,front=.06,back=.21,flare=.22)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([20],y0=1.0,k=0.79,tilt=0.30,out=0.044,narrow=.1),)]   # front panels whole over the lap
