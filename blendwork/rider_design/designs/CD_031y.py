"""CD_031y: the layered skirt ends on the thigh with its feathers and frills; black riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(150,150,400,600,size=130);org=g.fabric(1250,1332,1600,1350,size=14);gold=g.fabric(1330,1925,1420,2030,size=40);red=g.fabric(560,920,760,1040,size=60)
    a.drop([11,36]);a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    g.bare(.79,1.0)
