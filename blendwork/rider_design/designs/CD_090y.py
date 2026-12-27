"""CD_090y: the tunic ends on the thigh (capelist.py); riding shorts in its deep green with the orange braid of its hem"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;gr=g.fabric(1500,990,1610,1200,size=80);br=g.fabric(300,260,370,600,size=30)
    a.shorts(gr,decos=[a.ring(.786,4,br),a.seam(90),a.seam(270)])
