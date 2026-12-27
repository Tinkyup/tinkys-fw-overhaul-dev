"""CD_033: the petal skirt as it is; aqua riding shorts with a yellow edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([66])   # the long blue ribbon lay across the lap as a bar
    aq=g.fabric(420,1650,560,1950,size=100);teal=g.fabric(1620,540,1960,710,size=60);yel=g.fabric(100,930,440,1010,size=60);navy=g.fabric(1300,1120,1900,1230,size=60);cor=aq.dyed((236,164,138))
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
