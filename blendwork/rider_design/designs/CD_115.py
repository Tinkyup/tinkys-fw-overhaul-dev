"""CD_115: white trousers laced with black cords like his sleeves, in his own golden greaves; tunic and white skirt end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,3]});a.coat(0,.80,slim=.5);a.coat(3,.77,slim=.2)
    wh=g.fabric(60,1030,800,1150,size=100);bk=g.fabric(950,980,1350,1150,size=80);gold=g.fabric(1000,1770,1060,1880,size=40)
    p=a.pants('regular',wh,hem=.42,decos=[a.lace(92,1.0,.60,24,bk,gold,bk,n=9,mm=7),a.lace(180,.70,.48,14,bk,gold,bk,n=5,mm=5),a.ring(.755,5,bk),a.seam(270,ink=(110,110,130))],under=[7,8])
