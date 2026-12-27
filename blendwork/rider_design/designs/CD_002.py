"""CD_002: the bright blue gown and the feather train end on the thigh; night-blue riding shorts, court shoes in feather purple with her gold"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    night=g.fabric(1300,1080,1800,1250,size=140);blue=g.fabric(640,1660,1000,1940,size=140);gold=g.fabric(1720,60,1820,110,size=44);plum=g.fabric(60,170,200,230,size=50);sky=blue.dyed((70,150,226))
    a.shorts(night,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    s=a.shoes('Fcourt',plum,[((214,186,110),70,gold),((40,190,190),60,sky)])
