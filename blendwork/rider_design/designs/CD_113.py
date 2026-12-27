"""CD_113: the gown, its ruffles and the crimson lining end on the thigh; crimson riding shorts with a gold edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);br=g.cut(1346,1932,1732,2030);cr=g.fabric(260,620,620,860,size=90)
    a.newleg=True;a.legfrom=0.;a.shorts(red,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
