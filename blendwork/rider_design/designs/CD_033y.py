"""CD_033y: a short aqua skirt with the stepped diamonds of the long one along its hem, under her own peplum; navy bands and greaves below; teal riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([0])
    aq=g.fabric(560,640,760,720,size=80);dia=g.cut(470,378,862,628,key=(104,188,184),tol=62,soft=20);yel=g.fabric(1120,1000,1250,1080,size=50);teal=g.fabric(1310,1320,1490,1345,size=24);dk=g.fabric(1120,1240,1230,1270,size=24);H=.725
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
    a.skirt(aq,H,top=1.02,front=.05,back=.125,flare=.19,lift=.003,on=[],over=[8],pleats=18,depth=.004,decos=[a.pleats(18,1.0,H+.13,(60,130,128)),a.frieze(dia,H+.140,H+.022,r=.21),lambda c:(lambda m:(c.put(m,dk,up=.6),c.ink(m,1.,(16,60,60))))(c.poly([(-10,H+.012),(195,H+.012),(195,H-.05),(-10,H-.05)]))])
