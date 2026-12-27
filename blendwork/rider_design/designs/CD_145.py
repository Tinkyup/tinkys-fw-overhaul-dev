"""CD_145: teal breeches with the feathered border of her gown and the turquoise fans of her cape at the side, bound at the shin with violet; the gown ends over the thighs with its feathers"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,99]});a.coat(0,.80,slim=.42,cut=False);a.tier(99,None,.785,k=.42,on=[0],hip=True,gap=.002,top=.95);a.above([2,21,22,23,24],over=[0,99])
    te=g.fabric(300,1620,900,1860,size=110);fe=g.cut(32,1880,362,2032);vi=g.fabric(940,30,1340,120,size=70);fan=a.lines(1190,1645,1280,1745,tol=40);st=g.fabric(30,110,440,210,size=60)
    p=a.pants('tight',te,hem=.22,decos=[a.frieze(fe,.655,.545,n=2,r=.076),a.emblem(fan,90,.735,.075,r=.085),a.ring(.542,5,vi),a.field([(-125,.345),(305,.345),(305,.10),(-125,.10)],vi),a.ring(.345,3,te.dyed(k=1.15)),a.seam(270,ink=(24,70,84))],most=.012)
