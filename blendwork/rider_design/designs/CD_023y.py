"""CD_023y: the drop skirt, violet drape and beads end on the thigh, her own blue wraps below; black riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    black=g.fabric(1400,1180,1700,1420,size=140);vio=g.fabric(1100,120,1200,300,size=80);gold=g.fabric(300,440,460,480,size=36).dyed((226,196,140));drop=g.cut(1172,1546,1276,2010,only=None)
    a.shorts(black,decos=[a.ring(.786,4,vio),a.seam(90),a.seam(270)])
