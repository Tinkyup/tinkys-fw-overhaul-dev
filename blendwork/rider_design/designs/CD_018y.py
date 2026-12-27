"""CD_018y: dark red breeches with the gold double hem of his tunic, the emblem of his shield cloth on a rounded panel over each hip, his white and red strips, plates and greaves over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1,2,20,27]});a.drop([20,27,*range(46,61)])
    red=g.fabric(560,740,740,900,size=110).dyed(k=1.25);wine=g.fabric(1550,960,1620,1000,size=40).dyed((86,24,30));gold=g.fabric(910,1380,980,1800,size=60);seal=a.pick(1515,700,2047,1225)
    p=a.pants('baggy',red,hem=.42,decos=[a.stripe(90,20,wine,y1=.60,edge=(3,gold)),a.ring(.595,9,gold),a.ring(.578,3,gold),a.seam(270)],under=[12,13]);g.inside(p,D,[14,15,38,4,19]+list(range(41,46)),gap=.004)
    q=a.hip('seal','round',90,wine,.052,1.04,.775,w1=.088,lift=.024,lines=[(0,3.4,gold)],stamps=[(seal,.890,.205)])
    g.outside(q,D,[9],.80,1.02,gap=.005,blend=.04);g.inside(q,D,[0],gap=.003,wide=0,deep=.03);g.inside(p,q,gap=.003)
    P=g.e.sh[D]['P'];g.e.cover(D,np.flatnonzero((a.pc()==1)&(P[:,2]<-.05)&(np.abs(P[:,0])<.12)&(P[:,1]<.915)))   # the corner of the tunic behind lay on the saddle
