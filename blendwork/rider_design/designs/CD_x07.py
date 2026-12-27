"""CD_x07: teal breeches that pale into the feathers of her skirt, the row of gold-veined feathers with pink tips under the knee; the feather skirt and its long tails end over the thighs with their tips"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,23,24,34,35,36]});a.drop([34,35,36]);a.coat(0,.80,slim=.38);[a.coat(i,.82,slim=.6) for i in(23,24)]
    te=g.fabric(870,1090,1420,1560,size=90);aq=g.fabric(640,1100,800,1450,size=60);fe=g.cut(330,1604,846,2044);gold=g.fabric(1944,760,2040,1400,size=60)
    p=a.pants('tight',te,hem=.27,decos=[a.grad(aq,.62,.52,k=.55),a.frieze(fe,.62,.44,n=1,r=.070),a.ring(.435,3.4,gold),a.ring(.285,7,gold),a.seam(270,ink=(16,70,74))],most=.012)
