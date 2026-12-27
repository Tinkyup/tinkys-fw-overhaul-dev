"""CD_024: her white gown ends over the thighs with its feathered hem; under it white breeches with the same row of feathers, a sage stripe between braids down the side and her taupe shoes laced over them"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;L=g.e.named('Mat_DressA')[0];a.ready({D:[1],L:[0]});a.drop([10,11]);a.coat(1,.80,slim=.45);g.crop(D,[6],.815);a.coat(0,.805,slim=.40,sh=L)
    white=g.fabric(1300,1560,1420,1760,size=100);sage=g.fabric(1760,160,1900,230,size=50);feath=a.lines(1100,1822,2010,2020,tol=40,soft=40)
    p=a.pants('tight',white,hem=.40,close=.44,decos=[a.ring(.409,8,sage),a.ring(.421,2.4,sage),a.frieze(feath,.66,.55,n=1,r=.075),a.stripe(90,17,sage,y0=1.05,y1=.68,edge=(3,white.dyed(k=.86))),a.ring(.535,9,sage),a.ring(.519,2.6,sage),a.seam(270,ink=(150,140,150))],most=.012,under=[2,3])
