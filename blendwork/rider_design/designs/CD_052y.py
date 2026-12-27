"""CD_052y: cream breeches with the teal scroll of her cape on the side of the leg and the ring border of her skirt above the ankle; skirt, teal drapes and front panel end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1,12]});a.coat(1,.80,slim=.40);a.coat(0,.83,slim=.42,cut=False);a.tier(12,None,.785,k=.42,on=[0,1],hip=True,top=1.03,tuck=.02)
    cr=g.fabric(1480,1640,1720,1900,size=120);scr=a.vivid(44,1660,206,1888);ch=g.cut(1045,1950,1538,1996);te=g.fabric(1150,1180,1450,1280,size=80);gold=g.fabric(330,1130,760,1190,size=60)
    p=a.pants('tight',cr,hem=.24,decos=[a.emblem(scr,90,.655,.20,r=.080),a.frieze(ch,.345,.293,n=1,r=.060),a.ring(.265,12,te),a.ring(.280,3,gold),a.ring(.250,3,gold),a.seam(270,ink=(150,140,124))],most=.012)
