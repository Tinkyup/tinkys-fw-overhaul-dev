"""CD_138: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);a.closed(18,lo=.82,hi=1.0,f=a.clothof(0,.80,.98).dyed((62,30,66)))   # the trousers end where the tunic hid them: closed to the waist
