"""CD_002: her own gown, only shorter: the night-blue skirt that fades to bright blue and the red tabard before it, joined at the belt as on foot; night-blue riding shorts, court shoes in feather purple with her gold"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[0]
    night=g.fabric(1300,1080,1800,1250,size=140);blue=g.fabric(640,1660,1000,1940,size=140);gold=g.fabric(1720,60,1820,110,size=44);plum=g.fabric(60,170,200,230,size=50);sky=blue.dyed((70,150,226))
    a.shorts(night,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(night,([0],dict(y0=1.06,low=lambda d,s:.40+.24*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True,relief=.7)))
    a.tube('lining',night,.505,.30,out=.0025,over=False)   # the boots are cut out at the shin
    a.shoes('Fcourt',plum,[((214,186,110),70,gold),((40,190,190),60,sky)])
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([1],sh=K,y0=0.98,k=0.36,tilt=0.42,out=0.026,narrow=.1),)]   # front panels whole over the lap
