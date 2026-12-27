"""CD_048y: teal breeches with the grey knot of her skirt on the thigh, meeting her own rings, ribbons and white leggings; the skirt with its drapes ends over the thighs above its coral braid"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,3]});a.drop([3]);a.coat(0,.80,slim=.42)
    te=g.fabric(1130,1120,1230,1200,size=70);br=g.cut(1360,85,1880,138);kn=a.lines(850,1010,1110,1235,tol=30);bro=g.fabric(1290,1360,1430,1420,size=50)
    p=a.pants('tight',te,hem=.46,decos=[a.emblem(kn,90,.768,.13,r=.09),a.frieze(br,.655,.625,n=3,r=.078),a.seam(270,ink=(20,80,78))],most=.010,least=.002,under=[11,12,21,22,41,42,52,53,70])
