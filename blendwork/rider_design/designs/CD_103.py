"""CD_103: her own ball gown, the navy skirt with its gold lilies and the blue overskirt with its folds and chain border, the ends of the bow behind, only shorter, the waist as on foot; navy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;
    nv=g.fabric(60,60,180,240,size=90);bl=g.fabric(1250,1480,1700,1700,size=60).dyed((52,56,138));gold=g.fabric(860,1880,1060,1960,size=40)
    a.legfrom=.38;a.shorts(nv,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(nv,([2],dict(y0=1.09,relief=.5,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),([0],dict(y0=1.09,relief=.3,out=.02,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),flare=.20,back=.150)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([5,6],y0=1.04,k=.27,tilt=.30,out=.026,narrow=0,back=True)]   # the ends of the bow whole
