"""CD_091: olive breeches with the green zigzag and lozenges of her overskirt on a cream border, laced at the side like her bodice, in her own boots; the overskirt ends over the thighs with its border"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Skirt')[0];a.ready({K:[0,1]});a.drop([0],K);a.coat(1,.80,slim=.38,sh=K,top=.97)
    tan=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));cr=g.fabric(400,860,640,1040,size=90);grn=g.fabric(1480,560,1520,640,size=30);tau=g.fabric(1820,960,1960,1100,size=60)
    lo=lambda y,ph:(lambda c:[(c.put(m,grn,up=.4),) for i in range(-1,11) for m in[c.poly([(-90+ph+36*i,y+.009),(-90+ph+36*i+4.5,y),(-90+ph+36*i,y-.009),(-90+ph+36*i-4.5,y)])]])
    p=a.pants('tight',tan,hem=.24,decos=[a.field([(-125,.665),(305,.665),(305,.565),(-125,.565)],cr),a.zig(10,.635,.595,6,grn),lo(.648,18),lo(.582,0),a.ring(.667,2.4,grn),a.ring(.563,2.4,grn),a.lace(92,.50,.30,13,cr,tau,tan.dyed(k=.55),n=5,mm=4),a.seam(270,ink=(60,62,34))],most=.012,under=[6,7])
