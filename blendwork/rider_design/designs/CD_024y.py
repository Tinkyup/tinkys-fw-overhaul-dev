"""CD_024y: the feathered peplum and a short white skirt under it, the apron before the lap, white riding shorts with a gold edge over her own white and gold leg armour (capelist.py); the long ruffles at the sides are left off for riding"""
from atelier import *
def build(g):
    a=A(g);a.drop([1,2,10]);wh=g.fabric(1700,520,1780,690,size=50).dyed((232,232,236));gold=g.fabric(1220,1780,1370,1980,size=60)
    a.shorts(wh,hem=.79,least=.008,most=.016,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)])
