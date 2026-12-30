"""CD_348a: the cape ends above the saddle (capelist.py); his own short fringed tunic, tags and belts sit over the thighs as the game made them, as on CD_138 (the same outfit in purple)"""
from atelier import *
def build(g):
    a=A(g);a.rise([0,11],.115)   # the fringe behind lies on the back of the saddle
    a.closed(20,lo=.82,hi=1.0,f=a.clothof(0,.80,.98).dyed((196,196,206)))   # the trousers end where the tunic hid them: closed to the waist
