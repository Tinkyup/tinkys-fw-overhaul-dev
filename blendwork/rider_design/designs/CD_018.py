"""CD_018: breeches of the slate cloth of his torn kilt, laced with leather at the side and gathered into the red greaves, his leather strips and red cloths over them, leather shoes in the greaves"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.87,front=[20,9],HF=.82);D=g.shape;torn=[0,15,16,24,27];tb=[48,49,50,52,53,54,56,57,58,59];a.ready({D:torn+[18,36,41,43]});a.drop(torn)
    slate=g.fabric(200,900,340,1000,size=80);hide=g.fabric(1090,220,1220,400,size=80);red=g.fabric(1320,760,1480,920,size=80);gold=g.fabric(1010,1480,1130,1500,size=18).dyed((214,166,112));lite=slate.dyed(k=1.35)
    p=a.pants('baggy',slate,hem=.445,under=[7,8],decos=[a.lace(90,.86,.62,16,hide.dyed(k=1.5),hide,red,n=5,mm=7),a.seam(270),a.ring(.60,5,lite),a.ring(.585,2,lite),a.pleats(24,.58,.515,(20,26,32))])
    g.inside(a.tube('under',slate,.53,.40,[a.field([(-125,.535),(305,.535),(305,.487),(-125,.487)],hide,up=2.),a.ring(.531,2.4,hide.dyed(k=1.6)),a.ring(.491,2.4,hide.dyed(k=1.6)),a.studs([(x,.511) for x in range(-75,270,30)],4.,gold)],out=.004),D,[7,8],gap=.003,wide=2,deep=.02);
    b=a.shoes('soft',hide.dyed(k=1.15),top=.165);g.inside(b,D,[7,8,33,34],gap=.002);g.bare(.11,.50)
    a.tier(18,None,.80,k=.75,on=[15,14],hip=True);a.tier([36,41,43],None,.835,k=.78,on=[18],hip=True,gap=.003)
