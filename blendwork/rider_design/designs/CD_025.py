"""CD_025: his tunic's leaves as they are, over bare knees and his own boots; blue riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(1150,640,1350,740,size=90);tan=g.fabric(200,1130,250,1180,size=18).dyed((156,138,114));pale=g.fabric(560,1450,640,1560,size=60)
    a.shorts(blue,decos=[a.ring(.786,4,tan),a.seam(90),a.seam(270)])
    a.drop(range(18,28))   # the drops of the old hem lie on the thighs
    a.above([1,2],gap=.008,low=.70)   # the lower skirt showed through the upper one in blots
