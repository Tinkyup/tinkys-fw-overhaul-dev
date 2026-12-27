"""CD_097y: her short pleats and belt as they are; burgundy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    a.shorts(bu,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
