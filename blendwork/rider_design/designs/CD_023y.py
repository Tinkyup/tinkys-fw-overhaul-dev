"""CD_023y: close black breeches with the violet drops and the red chains of her skirt climbing the legs, under her violet drape, pearls and beads; her own blue wraps"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.87);D=g.shape;K=g.e.named('Keep__Mat_Dress')[0];a.ready({K:[0]});a.drop([0],K)
    black=g.fabric(1400,1180,1700,1420,size=140);vio=g.fabric(1100,120,1200,300,size=80);gold=g.fabric(300,440,460,480,size=36).dyed((226,196,140));drop=g.cut(1172,1546,1276,2010,only=None)
    d1=a.lines(1172,1546,1276,2010,tol=22,soft=14)
    p=a.pants('tight',black,top=1.02,hem=.412,close=(.435,-.008),decos=[a.motif(d1,7,.655,.40,r=.070),a.seam(270,ink=(8,8,14)),a.ring(.452,5,vio)],most=.010,least=.004,under=[6,9])
