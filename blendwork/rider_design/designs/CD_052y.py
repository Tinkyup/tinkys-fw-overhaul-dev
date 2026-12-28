"""CD_052y: her white skirt short with the ringed border, over it the teal one in points, and the teal strip with the gold scrolls before; white riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([0,1,12])
    cr=g.fabric(1480,1640,1720,1900,size=120);ch=g.cut(1045,1950,1538,1996);te=g.fabric(1120,60,1200,420,size=60).dyed((64,134,118));gold=g.fabric(330,1130,760,1190,size=60);st=g.cut(1922,706,2042,1184,key=(188,188,188),tol=22,soft=10)
    a.shorts(cr,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)]);H=.735;k=dict(top=1.12,on=[])
    a.skirt(cr,H,front=.05,back=.125,flare=.17,lift=.003,pleats=24,depth=.004,ppm=1100,decos=[a.pleats(24,1.05,H+.05,(150,146,150)),a.frieze(ch,H+.034,H+.012,r=.21)],**k)
    h=lambda x:H+.075+.05*np.exp(-(x/32.)**2)+.115*np.exp(-((180-x)/48.)**2)+.030*np.abs((x/18.)%2-1)
    a.skirt(te,h,flare=.18,lift=.016,pleats=20,depth=.006,name='skirt over',ppm=1000,decos=[a.pleats(20,1.08,.86,(36,84,80))],**k)
    a.tab(gold,st,0,.825,w=10.,top=1.10,point=.04,lift=.022,r=.17,flare=.17)
