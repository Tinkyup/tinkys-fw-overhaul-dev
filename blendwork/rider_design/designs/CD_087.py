"""CD_087: his lavender trousers, mended and gathered under the knee, with the red meander of his blue skirt around them; skirt and red panels end over the thighs with their torn hem and fringe, over his strapped sandals"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[0,1,5,6]});a.drop([5,6]);a.coat(1,.80,slim=.5,cut=False);a.coat(0,.80,slim=.5,cut=False)
    lav=g.fabric(120,1480,480,1600,size=110);blue=g.fabric(1300,1450,1700,1500,size=80);red=g.fabric(680,1200,740,1500,size=60);navy=g.fabric(1560,1090,1600,1300,size=40)
    p=a.pants('regular',lav,hem=.31,decos=[a.field([(-125,.665),(305,.665),(305,.575),(-125,.575)],blue),a.meander(11,.645,.605,5,red),a.ring(.590,4,red),a.ring(.665,3,red),a.patch(118,.755,20,.040,blue,(24,26,44)),a.patch(20,.49,16,.034,blue,(24,26,44)),a.ring(.335,12,navy),a.seam(270,ink=(96,88,108))])
