"""CD_050y: the blue gown and its white pleats end on the thigh under the gold hip wings; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
