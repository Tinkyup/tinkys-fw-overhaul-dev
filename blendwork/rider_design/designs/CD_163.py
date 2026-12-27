"""CD_163: the cape and the back of the tunic end above the saddle (capelist.py); riding shorts in the red of the cape with its gold braid"""
from atelier import *
def build(g):
    a=A(g);red=g.fabric(1434,594,1740,778,size=110).dyed(k=1.5);gold=g.fabric(1100,1960,1500,2030,size=40)
    a.shorts(red,hem=.76,decos=[a.ring(.772,6,gold),a.seam(90),a.seam(270)])
