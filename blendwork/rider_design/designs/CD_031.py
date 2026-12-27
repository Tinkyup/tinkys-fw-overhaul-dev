"""CD_031: her brown wrap skirt ends on the thigh, her own black lacings below it; riding shorts of the skirt's cloth with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    br=g.fabric(150,1350,430,1650,size=110);black=g.fabric(60,2,80,3,size=4) if 0 else g.fabric(460,520,700,560,size=30);gold=g.fabric(1345,1055,1500,1210,size=60);zz=g.cut(232,1045,900,1160);chain=g.cut(950,680,1010,1010,key=(48,42,38),tol=30,soft=30)
    a.shorts(br,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
