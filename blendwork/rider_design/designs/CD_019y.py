"""CD_019y: the long kilt ends on the thigh, like his armoured hip skirt; close black breeches with a violet and midnight stripe, his own thigh straps, knee plates and boots over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape
    dk=g.fabric(800,1720,1240,1960,size=110);vi=g.fabric(1190,1312,1560,1334,size=22);nt=g.fabric(1355,1480,1450,1518,size=36)
    a.pants('tight',dk,hem=.50,decos=[a.stripe(90,15,nt,y1=.60,edge=(3,vi)),a.seam(270)],under=[21,31,24,34,37,43,50,73,78,99])
