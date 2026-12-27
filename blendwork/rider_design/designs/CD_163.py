"""CD_163: the cape and the back of the tunic end above the saddle (capelist.py); riding shorts in the cream of the tunic with its gold braid"""
from atelier import *
def build(g):
    a=A(g);wh=g.fabric(1434,594,1740,778,size=110).dyed((214,196,186));gold=g.fabric(1100,1960,1500,2030,size=40)
    a.shorts(wh,hem=.76,top=.88,decos=[a.ring(.772,6,gold),a.seam(90),a.seam(270)])
    b=next(k for k in g.e.sh if 'Mat_Body' in k and 'hadow' not in k);P=g.e.sh[b]['P0'];g.e.cover(b,np.flatnonzero((P[:,1]>.6)&(P[:,1]<.915)&(np.abs(P[:,0])<.25)&(g.e.on(b,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)))   # skin that shorts and leggings cover came through the skirt
    a.drop([0,1],sh=next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k))   # the ends of the leggings under the shorts
