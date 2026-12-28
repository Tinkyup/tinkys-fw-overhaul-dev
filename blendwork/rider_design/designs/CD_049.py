"""CD_049: gown and cream apron end on the thigh with their borders, her own laced sandals below; mulberry riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    mu=g.fabric(420,640,1000,710,size=100);pl=g.fabric(1250,1560,1400,1640,size=70);br=g.cut(1160,105,1670,165);orn=a.lines(1442,1650,1708,1836,tol=34);cr=g.fabric(480,1400,700,1750,size=60).dyed((166,142,112))
    a.shorts(mu,decos=[a.ring(.786,4,pl),a.seam(90),a.seam(270)])
    a.void([0])
