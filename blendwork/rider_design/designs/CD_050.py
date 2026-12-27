"""CD_050: the scalloped skirt ends on the thigh under its gold frame; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(1120,1700,1230,1900,size=110);braid=g.cut(355,240,1135,335);drop=g.cut(122,28,1235,205);gold=g.fabric(1810,1100,1970,1160,size=40);cor=g.fabric(1870,390,1980,450,size=40)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
