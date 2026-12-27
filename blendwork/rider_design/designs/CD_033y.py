"""CD_033y: the long skirt ends on the thigh with its stepped diamonds, her own navy bands and greaves below; teal riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    aq=g.fabric(560,640,760,720,size=80);dia=g.cut(535,375,790,628,key=(104,188,184),tol=70,soft=20);yel=g.fabric(1120,1000,1250,1080,size=50);cor=g.fabric(1120,1140,1160,1230,size=36);teal=g.fabric(1310,1320,1490,1345,size=24);navy=g.fabric(1720,1050,1900,1200,size=90)
    a.shorts(teal,decos=[a.ring(.786,4,yel),a.seam(90),a.seam(270)])
