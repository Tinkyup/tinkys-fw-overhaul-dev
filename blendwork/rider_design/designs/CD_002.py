"""CD_002: the bright blue gown and the feather train end on the thigh; night-blue riding shorts, court shoes in feather purple with her gold"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    night=g.fabric(1300,1080,1800,1250,size=140);blue=g.fabric(640,1660,1000,1940,size=140);gold=g.fabric(1720,60,1820,110,size=44);plum=g.fabric(60,170,200,230,size=50);sky=blue.dyed((70,150,226))
    P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.045)));K=g.e.named('Keep')[0];a.drop([1],K);H=.735;lil=g.fabric(860,60,940,160,size=50) if 0 else plum.dyed((104,86,112));wh=g.fabric(300,1360,480,1420,size=40).dyed((226,224,234))
    a.shorts(night,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.skirt(night,H,front=.05,back=.125,top=1.09,on=[],over=[7,12],flare=.11,pleats=14,depth=.004,decos=[a.pleats(14,1.06,H+.05,(16,14,30)),a.grad(sky,H+.13,H+.015)])
    for x0 in(150,):a.skirt(lil,lambda x:.86+.05*(180-x)/40-.02*np.sin((180-x)/40*9),top=1.075,on=[],over=[12],name='skirt tails',span=(146.,170.),flare=.12,lift=.012,level=True,decos=[lambda c:[c.groove(c.line([(x,1.1),(x+(x-158)*.35,.85)],1.4),.7,(60,46,70)) for x in(151,156,161,166)]])
    a.tube('lining',night,.505,.30,out=.0025,over=False)   # the boots are cut out at the shin
    s=a.shoes('Fcourt',plum,[((214,186,110),70,gold),((40,190,190),60,sky)])
    a.tab(plum.dyed((110,26,56)),g.cut(1916,806,2036,1640,key=(188,188,188),tol=22,soft=12),0,.80,w=9.,top=1.03,point=.03,lift=.022,r=.15)
