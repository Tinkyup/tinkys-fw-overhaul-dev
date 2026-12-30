"""CD_018y: dark red breeches with the gold double hem of his tunic; his own red wrap skirt, shield cloth, white strips, plates and studded tongues, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([20,*range(52,61)])
    red=g.fabric(560,740,740,900,size=110).dyed(k=1.25);wine=g.fabric(1550,960,1620,1000,size=40).dyed((86,24,30));gold=g.fabric(910,1380,980,1800,size=60);seal=a.pick(1515,700,2047,1225)
    p=a.pants('baggy',red,hem=.42,bare=(.40,1.045),decos=[a.stripe(90,20,wine,y1=.60,edge=(3,gold)),a.ring(.595,9,gold),a.ring(.578,3,gold),a.seam(270)],under=[12,13]);g.inside(p,D,[14,15,38,4,19]+list(range(41,46)),gap=.004);g.inside(p,D,[14],gap=.008,wide=5,deep=.03);g.inside(p,D,[12,13],gap=.007,wide=2)
    a.mine(red,([9,27,46,47,48,49,50,51],dict(y0=1.04,low=.66)),([1],dict(y0=1.04,sew=.03,out=.010)),([2],dict(y0=1.04,out=.018,lining=False)),([0],dict(y0=1.05,low=.66,out=.026,lining=False)),H=.66,front=.11,back=.27)
    g.last=[*getattr(g,'last',[]),lambda:a.asis([26],out=.012)]
    a.drop([5,41,42,43,61,63,65]);g.untangle=True   # the studded tongues have no room between the belt and the lap: they stood up as boxes
