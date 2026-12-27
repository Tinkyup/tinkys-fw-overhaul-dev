"""CD_044: her skirt with its flames as it is, over her own red leg armour; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    nv=g.fabric(880,1080,1060,1220,size=90);pe=g.fabric(1300,130,1880,160,size=20);zz=g.cut(50,1808,1080,1905,key=(208,138,86),tol=60,soft=24)
    a.shorts(nv,decos=[a.ring(.786,4,pe),a.seam(90),a.seam(270)])
