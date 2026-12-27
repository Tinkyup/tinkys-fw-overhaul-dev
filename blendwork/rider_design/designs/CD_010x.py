"""CD_010x: the gown ends on the thigh with its gold scrolls; blue riding shorts over her golden greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(560,1200,860,1420,size=120);pink=g.fabric(300,1700,700,1800,size=60);gold=g.fabric(560,300,680,400,size=60);white=g.fabric(1860,150,1980,400,size=90)
    a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
