"""CD_033: her own skirt and woven tabs, a little shorter; aqua riding shorts with a yellow edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([66])   # the long blue ribbon lay across the lap as a bar
    aq=g.fabric(420,1650,560,1950,size=100);teal=g.fabric(1620,540,1960,710,size=60);yel=g.fabric(100,930,440,1010,size=60);navy=g.fabric(1300,1120,1900,1230,size=60);cor=aq.dyed((236,164,138))
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
    a.mine(aq,([0],dict(y0=1.02)),([55,56,57,58,59,60,61,62],dict(y0=1.02,low=.45)),H=.63,front=.06,back=.20,flare=.20)
    a.follow([20,21],0,size=('lie',.004));a.follow([9],0,size=('lie',.009,.62));a.charm([67,68,69,70,71,73,74,75,77,79])   # each shell of the belt keeps its shape
