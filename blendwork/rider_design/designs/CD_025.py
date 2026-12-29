"""CD_025: her own dress, only shorter, both tiers with their loops and the drops along the hem, joined at the belt as on foot; blue riding shorts"""
from atelier import *
def build(g):
    a=A(g);blue=g.fabric(1150,640,1350,740,size=90);tan=g.fabric(200,1130,250,1180,size=18).dyed((156,138,114))
    a.shorts(blue,decos=[a.ring(.786,4,tan),a.seam(90),a.seam(270)])
    a.mine(blue,([3],dict(y0=1.08)),([1,2],dict(y0=1.08,low=.54)),flare=.18);a.follow(range(18,28),3,size=1.)
