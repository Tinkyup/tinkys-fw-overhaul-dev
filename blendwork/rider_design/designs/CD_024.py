"""CD_024: the feathered white gown ends on the thigh, her own sage bands and laced shoes below; white riding shorts with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    white=g.fabric(1300,1560,1420,1760,size=100);sage=g.fabric(1760,160,1900,230,size=50);feath=a.lines(1100,1822,2010,2020,tol=40,soft=40)
    a.shorts(white,decos=[a.ring(.786,4,sage),a.seam(90),a.seam(270)])
