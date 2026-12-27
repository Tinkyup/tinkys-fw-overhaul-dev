"""CD_052y: the teal skirt and the cream one with its ring border end on the thigh; cream riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1480,1640,1720,1900,size=120);scr=a.vivid(44,1660,206,1888);ch=g.cut(1045,1950,1538,1996);te=g.fabric(1150,1180,1450,1280,size=80);gold=g.fabric(330,1130,760,1190,size=60)
    a.shorts(cr,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
