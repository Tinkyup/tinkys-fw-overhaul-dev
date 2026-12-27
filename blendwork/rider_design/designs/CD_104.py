"""CD_104: the scarf skirt ends on the thigh, her own straps and laced boots below; violet riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    vi=g.fabric(320,1500,560,1700,size=110);bd=g.cut(84,1735,590,2025,key=(138,106,190),tol=44,soft=20);gold=g.fabric(1500,1300,1640,1440,size=60);cor=g.fabric(120,1980,180,2035,size=40);dk=g.fabric(1320,1450,1370,1700,size=50)
    a.shorts(vi,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
