"""CD_037: the hooped gown ends on the thigh with its frilled hem and lilac diamonds, her own laced shoes below; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40);lil=g.fabric(1960,900,2010,1600,size=40)
    a.shorts(navy,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
