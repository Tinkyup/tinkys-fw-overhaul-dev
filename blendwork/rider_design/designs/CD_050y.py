"""CD_050y: the blue gown and its white pleats end on the thigh under the gold hip wings; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    q=g.e.sh[D];P=q['P0'];uv=q['uv']*2048;f=g.e.faces(D,0);u=uv[f].mean(1);c=P[f].mean(1);k=(g.e.pieces(D)[f]==0).all(1)&(c[:,1]<1.0)&(u[:,0]>1195)&(u[:,0]<1650)&(u[:,1]>115)&(u[:,1]<1120)&(np.degrees(np.abs(np.arctan2(c[:,0],c[:,2])))>62)
    g.e.cover(D,np.unique(f[k]))   # the white petticoat is seen in the front only; behind and at the sides it came through the short skirt
    a.frame([5,6],(.13,1.10,0.),.60,12)   # the gold wings of the hips, smaller, as one piece with the hip
