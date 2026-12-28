"""CD_103: her own ball gown, the navy skirt with its gold lilies and the blue overskirt with its folds and chain border, the ends of the bow behind, only shorter, the waist as on foot; navy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;
    nv=g.fabric(60,60,180,240,size=90);bl=g.fabric(1250,1480,1700,1700,size=60).dyed((52,56,138));gold=g.fabric(860,1880,1060,1960,size=40)
    a.legfrom=.38;a.shorts(nv,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(nv,([2],dict(y0=1.03,relief=.5)),([0],dict(y0=1.03,low=.12,relief=.3,out=.02)),([5,6],dict(y0=1.04,sew=.04,low=.12,out=.014)),flare=.20,back=.150)
