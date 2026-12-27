"""CD_104: violet breeches with the coral border and gold arabesques of her skirt from the knee down, over her two different laced shoes; the skirt ends over the thighs with its border"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5,also=[1]);D=g.shape;a.ready({D:[2,14,17]},keep=[37,39,42,77,85,87,97]);a.drop([14,17]);P=g.e.sh[D]['P'];g.e.cover(D,np.flatnonzero((a.pc()==2)&(P[:,2]>.04)&(P[:,0]>-.10)&(P[:,0]<.055)&(P[:,1]<.93)));a.coat(2,.80,slim=.45)
    vi=g.fabric(320,1500,560,1700,size=110);bd=g.cut(84,1735,590,2025,key=(138,106,190),tol=44,soft=20);gold=g.fabric(1500,1300,1640,1440,size=60);cor=g.fabric(120,1980,180,2035,size=40);dk=g.fabric(1320,1450,1370,1700,size=50)
    p=a.pants('tight',vi,top=1.03,hem=.40,close=.45,decos=[a.frieze(bd,.70,.575,n=2,r=.080),a.ring(.572,3.4,gold),a.ring(.47,3,gold),a.ring(.455,5,cor),a.seam(270,ink=(70,50,110))],most=.012,under=[10,11,47,48])
