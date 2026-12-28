"""CD_097y: her wine-red skirt whole, with the orange chevrons of its front flap along the hem; belt, tassels and flap as they are; burgundy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    a.shorts(bu,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    C=g.e.named('Acc')[0];a.drop([0,3],C);a.drop([41,42,43,44]);wi=g.fabric(1440,1310,1520,1400,size=40) if 0 else bu.dyed((124,38,62));H=.735;org=org.dyed((222,104,48));k=dict(top=1.05,on=[],oversh=C,over=[1],front=.05,back=.13,flare=.13,pleats=14,depth=.004,ppm=1100)
    dec=[a.pleats(14,1.02,H+.045,(70,18,34)),a.zig(14,H+.040,H+.020,4.,org),a.ring(H+.006,5,org)]
    a.skirt(wi,H,side=(1,),span=(14.,180.),lift=.008,decos=dec,**k);dec=[a.pleats(14,1.02,H+.097,(70,18,34)),a.zig(14,H+.092,H+.072,4.,org),a.ring(H+.058,5,org)];a.skirt(wi,lambda x:H+.13*np.exp(-((180-x)/48.)**2)+.05*np.clip((135-x)/30,0,1),side=(-1,),span=(104.,180.),name='skirt back',lift=.008,decos=dec,**k)
    a.tab(bu.dyed((92,28,46)),None,0,.805,w=24.,top=1.02,point=-.012,lift=.016,flare=.13,r=.17,decos=[lambda c:[(lambda m:(c.put(m,org,up=.8),c.ink(m,1.,(90,36,16))))(c.line([(-24,y+.045),(0,y),(24,y+.045)],mm)) for y,mm in((.835,9),(.862,5))]])
    a.charm((10,13,14),C,group=True,move=(.004,0,-.022))
    for k in((19,20,21),(26,27,28),(38,46,49),(40,45,50),(51,52,53)):a.charm(k,C,group=True)   # medal, bead and bone hang as one thing
