"""CD_010: the flounces, gold flowers and chains of her gown end on the thigh; blue riding shorts, white boots with a blue band and gold cuff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(700,1440,900,1560,size=90).dyed((94,112,200));pink=g.fabric(760,1980,900,2030,size=40);gold=g.fabric(1360,60,1420,180,size=50);white=g.fabric(300,650,420,760,size=60).dyed((238,238,244));lil=g.fabric(1360,1560,1400,1580,size=16).dyed((150,112,186))
    a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.boots(white,.46,[a.band(.014,.010,.45,.16,blue,(2.6,gold))],foot='Flow',cuff=(gold,.032,[a.ring(.455,2,blue),a.ring(.435,2,blue)]))
