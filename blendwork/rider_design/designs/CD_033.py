"""CD_033: aqua breeches with the coral and yellow steps of her skirt's petals above the knee; the skirt and the navy ribbon end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[0,4,66,88,89]});a.drop([4,88,89,90]);a.coat(0,.80,slim=.5);a.coat(66,.80,slim=.8)
    aq=g.fabric(420,1650,560,1950,size=100);teal=g.fabric(1620,540,1960,710,size=60);yel=g.fabric(100,930,440,1010,size=60);navy=g.fabric(1300,1120,1900,1230,size=60);cor=aq.dyed((236,164,138))
    def step(c):   # the petals of her skirt: coral with a yellow bar, a stepped teal hem
        c.put(c.poly([(-125,.655),(305,.655),(305,.52),(-125,.52)]),cor)
        t=[(-125,.505)]
        for i in range(-2,4):x=90*i;t+=[(x+dx,y) for dx,y in((-45,.592),(-31,.592),(-31,.573),(-15,.573),(-15,.554),(15,.554),(15,.573),(31,.573),(31,.592),(45,.592))]
        m=c.poly(t+[(325,.505)]);c.put(m,teal,up=.4);c.ink(m,1.2,(30,92,96))
        for i in range(-1,4):
            m=c.poly([(90*i-7,.640),(90*i+7,.640),(90*i+7,.578),(90*i-7,.578)]);c.put(m,yel,up=.4);c.ink(m,1.1,(170,96,70))
    p=a.pants('tight',aq,hem=.49,decos=[step,a.ring(.658,5,yel),a.ring(.505,9,navy),a.seam(270)],most=.012)
