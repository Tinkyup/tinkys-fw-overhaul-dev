"""CD_113: crimson breeches like the lining of her gown, with her belt's gold braid of rings above the knee and a gold cord at the hem; the gown and its long folds end over the thighs with the ruffle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1],K:[0,1,2]});a.drop([1],K);a.coat(0,.80,slim=.36,sh=K,cut=False);a.coat(2,.80,slim=.8,sh=K);a.coat(1,.80,slim=.5)
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);br=g.cut(1346,1932,1732,2030);cr=g.fabric(260,620,620,860,size=90)
    p=a.pants('tight',red,hem=.27,decos=[a.frieze(br,.640,.575,n=2,r=.076),a.field([(-125,0.304),(305,0.304),(305,0.250),(-125,0.250)],gold,up=2.),a.ring(0.287,3,red),a.ring(0.316,3,gold),a.stripe(90,16,cr,y0=1.05,y1=.645,edge=(3,gold)),a.seam(270)],most=.012)
