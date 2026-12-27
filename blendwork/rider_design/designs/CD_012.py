"""CD_012: the red skirt ends on the thigh, the pale train above the saddle; blue riding shorts, night-blue boots with her red thorns"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(860,60,900,190,size=40).dyed((36,58,82));red=g.fabric(800,800,1000,900,size=70);line=red.dyed((196,58,84));ink=g.fabric(980,1020,1040,1080,size=40).dyed((30,28,46));night=blue.dyed((28,44,64))
    a.shorts(blue,decos=[a.ring(.786,4,line),a.seam(90),a.seam(270)])
    web=lambda c:[a.zig(4,y,y-.035,3.,line)(c) for y in(.45,.395,.34,.285)];a.boots(night,.47,[web],foot='Flow',cuff=(red,.030,[a.ring(.466,2.4,ink),a.ring(.444,2.4,ink)]))
