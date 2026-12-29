"""CD_087: his own blue skirt with its red meander, under the red robe whose ends hang before and behind, only shorter, the waist as on foot; his lavender trousers, mended and gathered under the knee, over his strapped sandals"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);g.late=[];D=g.shape;a.ready({D:[5,6]});a.drop([5,6]);
    lav=g.fabric(120,1480,480,1600,size=110);blue=g.fabric(1300,1450,1700,1500,size=80);red=g.fabric(680,1200,740,1500,size=60);navy=g.fabric(1560,1090,1600,1300,size=40)
    p=a.pants('regular',lav,hem=.31,decos=[a.field([(-125,.665),(305,.665),(305,.575),(-125,.575)],blue),a.meander(11,.645,.605,5,red),a.ring(.590,4,red),a.ring(.665,3,red),a.ring(.335,12,navy),a.seam(270,ink=(96,88,108))])
    a.mine(blue,([1],dict(y0=1.08,low=.51,fold=True)),([0],dict(y0=1.03,out=.008)),H=.70,front=.0,flare=.14)
    a.forward(y0=1.0,k=.40)   # the front whole over the lap
    g.ironed={}   # one line from the belt over the lap
