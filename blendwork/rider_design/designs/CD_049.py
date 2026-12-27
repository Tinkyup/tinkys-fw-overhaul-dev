"""CD_049: mulberry breeches with the pink scalloped braid of her hems and the cream ornament on the side, down to her laced sandals; gown, fringed overskirt and apron end over the thighs with their borders"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0]},keep=[1, 6]);a.coat(0,.80,slim=.42,cut=True);g.crop(D,[27,28],.815);a.tier(0,[(120,960,1100,2047),(1580,340,2040,825)],.755);a.tier(0,[(1110,1420,2030,2040),(150,100,480,335)],.775);a.above([57,58])
    mu=g.fabric(420,640,1000,710,size=100);pl=g.fabric(1250,1560,1400,1640,size=70);br=g.cut(1160,105,1670,165);orn=a.lines(1442,1650,1708,1836,tol=34);cr=g.fabric(480,1400,700,1750,size=60).dyed((166,142,112))
    p=a.pants('straight',mu,hem=.25,decos=[a.frieze(br,.300,.262,n=2,r=.060),a.ring(.303,4,pl),a.emblem(orn,90,.66,.075,r=.085),a.stripe(90,13,pl,y0=1.05,y1=.715,edge=(3,cr)),a.seam(270,ink=(60,24,36))])
