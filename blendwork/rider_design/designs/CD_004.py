"""CD_004: riding trousers of his red kilt cloth with its maroon acanthus growing up from the hem, studded leather boots in the green of his belt under the key-pattern anklets, his sun medal on the knees"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1,6,7]});a.drop([1])
    red=g.fabric(250,1480,600,1640,size=70);wine=g.fabric(700,1250,760,1290,size=40).dyed((138,32,56));olive=g.fabric(1230,520,1500,660,size=110);gold=g.fabric(980,810,1040,830,size=18).dyed((226,200,92))
    vine=g.cut(300,1690,520,2010,key=(160,76,60),tol=34,soft=22);sun=g.cut(812,1266,1086,1541);pal=a.pick(555,810,975,1085);dia=g.cut(1660,540,1702,700)
    p=a.pants('baggy',red,hem=.44,top=1.14,tuck=1.04,decos=[a.motif(vine,3,.62,.36,r=.10),a.ring(.45,30,wine),a.seam(94)])
    b,t,c,*_=a.boots(olive,.46,[a.band(.020,.013,.41,.20,olive.dyed(k=1.4),(2.,gold)),a.studs([(0,y) for y in np.arange(.23,.41,.035)],5.,gold)],strap=False,out=.010,cuff=(olive.dyed(k=1.15),.050,[a.ring(.457,4,gold),a.ring(.417,4,gold),a.studs([(x,.437) for x in range(-90,270,30)],3.4,gold)]))
    for q in(b,t):g.inside(q,D,[6,7],gap=.002)
    a.knee('disc',gold,w=.050,y0=.602,lines=[],stamps=[(sun,.552,.101)],dome=.012)
    a.hip('tasset','point',88,olive,.062,1.04,.80,w1=.070,lift=.030,lines=[(0,4.,gold),(7,1.2,gold)],stamps=[(pal,.895,.068,gold.mu)])
    # the straps of his belt anew, whole, five in front as on the kilt: the old ones sank into the raised thigh
    a.drop([10,11,12,13,14,44,48,50,53,58]);st=g.cut(1742,520,1829,772);br=olive.dyed((52,49,30))
    for n_,c_ in enumerate((0,22,44)):a.tab(br,st,c_,.862,w=9.5,top=1.08,point=.016,lift=.012,flare=.12,name='strap%d'%n_,on=[],over=[2,3,17,22,43,46,56,59],decos=[a.studs([(c_,.905)],9.,gold)],r=.19)
