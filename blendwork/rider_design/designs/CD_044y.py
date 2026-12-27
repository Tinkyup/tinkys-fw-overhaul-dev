"""CD_044y: the shawl's long end stops on the thigh, her own bands and blue greaves below; navy riding shorts with a red edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    nv=g.fabric(1660,300,1980,420,size=80);cr=g.fabric(1420,690,1980,740,size=30);red=g.fabric(400,1580,640,1630,size=50)
    a.shorts(nv,decos=[a.ring(.786,4,red),a.seam(90),a.seam(270)])
