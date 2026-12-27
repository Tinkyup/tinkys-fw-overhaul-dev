"""CD_309b: the white robe ends on the thigh, her own wrapped boots below; white riding shorts with a grey edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    wh=g.fabric(760,270,980,440,size=110);gr=g.fabric(40,1570,680,1605,size=50);ink=(110,110,134)
    a.legfrom=.53;a.shorts(wh,decos=[a.ring(.786,4,gr),a.seam(90),a.seam(270)])
