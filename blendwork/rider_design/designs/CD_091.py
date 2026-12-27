"""CD_091: the pleated skirt and its cream overskirt end on the thigh, her own boots below; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    tan=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));cr=g.fabric(400,860,640,1040,size=90);grn=g.fabric(1480,560,1520,640,size=30);tau=g.fabric(1820,960,1960,1100,size=60)
    a.shorts(tan,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
