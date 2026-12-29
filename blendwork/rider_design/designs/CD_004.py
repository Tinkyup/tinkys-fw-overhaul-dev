"""CD_004: his own red kilt and the straps of his belt, only shorter, over riding trousers of the same cloth with its maroon acanthus growing up from the hem, studded leather boots in the green of his belt under the key-pattern anklets, his sun medal on the knees"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1,6,7,10,11,12,13,14,44,48,50,53,58]})
    red=g.fabric(250,1480,600,1640,size=70);wine=g.fabric(700,1250,760,1290,size=40).dyed((138,32,56));olive=g.fabric(1230,520,1500,660,size=110);gold=g.fabric(980,810,1040,830,size=18).dyed((226,200,92))
    vine=g.cut(300,1690,520,2010,key=(160,76,60),tol=34,soft=22);sun=g.cut(812,1266,1086,1541);pal=a.pick(555,810,975,1085);dia=g.cut(1660,540,1702,700)
    p=a.pants('baggy',red,hem=.44,decos=[a.motif(vine,3,.62,.36,r=.10),a.ring(.45,30,wine),a.seam(94)])
    b,t,c,*_=a.boots(olive,.46,[a.band(.020,.013,.41,.20,olive.dyed(k=1.4),(2.,gold)),a.studs([(0,y) for y in np.arange(.23,.41,.035)],5.,gold)],strap=False,out=.010,cuff=(olive.dyed(k=1.15),.050,[a.ring(.457,4,gold),a.ring(.417,4,gold),a.studs([(x,.437) for x in range(-90,270,30)],3.4,gold)]))
    for q in(b,t):g.inside(q,D,[6,7],gap=.002)
    a.knee('disc',gold,w=.050,y0=.602,lines=[],stamps=[(sun,.552,.101)],dome=.012)
    a.mine(red,([1],dict(y0=1.07,low=.52,fold=True,relief=.2)),([11,14,44,58],dict(y0=1.07,low='own',out=.016,lining=False)),H=.66,front=.11,back=.27)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([10,12,13,48,50,53],y0=1.03,k=.95,tilt=.28,out=.020,at=.10,narrow=0)]   # the three straps before, whole over the lap
