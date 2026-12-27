"""CD_125: the long panels end on the thigh; black riding shorts with an ember edge, her own thigh straps and boots below"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    dk=g.fabric(100,970,340,1030,size=50);em=g.fabric(1440,1060,1550,1400,size=70)
    a.shorts(dk,decos=[a.ring(.786,4,em),a.seam(90),a.seam(270)])
