"""CD_033: aqua breeches with the coral and yellow steps of her skirt's petals above the knee; the skirt and the navy ribbon end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,4,66,88,89]});a.drop([4,88,89]);a.coat(0,.80,slim=.5);a.coat(66,.80,slim=.8)
    aq=g.fabric(420,1650,560,1950,size=100);teal=g.fabric(1620,540,1960,710,size=60);yel=g.fabric(100,930,440,1010,size=60);navy=g.fabric(1300,1120,1900,1230,size=60);cor=g.fabric(1440,440,1470,480,size=16)
    st=g.cut(545,455,765,722)
    p=a.pants('tight',aq,hem=.49,decos=[a.frieze(st,.655,.52,n=4,r=.075),a.ring(.658,5,yel),a.ring(.505,9,navy),a.seam(270)],most=.012)
