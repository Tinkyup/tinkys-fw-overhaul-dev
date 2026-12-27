"""CD_103: the bow gown ends on the thigh with its pleats and lace, her own navy stockings below; navy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    nv=g.fabric(60,60,180,240,size=90);bl=g.fabric(1500,1560,1640,1800,size=110);gold=g.fabric(860,1880,1060,1960,size=40);li=g.cut(50,505,960,602,key=(44,44,64),tol=50,soft=24)
    a.legfrom=.38;a.shorts(nv,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
