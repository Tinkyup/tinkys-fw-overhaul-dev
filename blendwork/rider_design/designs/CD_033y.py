"""CD_033y: her own aqua skirt with its pattern and slit, only shorter, under the woven tabs and shells as on foot; navy bands and greaves below; teal riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;
    aq=g.fabric(560,640,760,720,size=80);dia=g.cut(470,378,862,628,key=(104,188,184),tol=62,soft=20);yel=g.fabric(1120,1000,1250,1080,size=50);teal=g.fabric(1310,1320,1490,1345,size=24);dk=g.fabric(1120,1240,1230,1270,size=24);H=.725
    a.shorts(teal.dyed((20,104,104)),hem=.722,decos=[a.field([(-125,.772),(305,.772),(305,.68),(-125,.68)],teal.dyed((38,36,78))),a.ring(.786,4,yel),a.seam(90),a.seam(270)])
    a.mine(aq,([0],dict(y0=.99,low=.42,fold=True,relief=.5)),([50,51,54,55,59,60,61],dict(y0=1.0,low=.58)),H=.63,front=.06,back=.20,flare=.20)
