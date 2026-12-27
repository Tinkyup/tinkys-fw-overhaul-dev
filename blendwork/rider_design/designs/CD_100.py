"""CD_100: the magenta drape and the navy gown end on the thigh; navy riding shorts with a magenta edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    navy=g.fabric(1260,1560,1600,1900,size=130);mag=g.fabric(130,1330,600,1700,size=90);ivory=g.fabric(860,690,1030,850,size=44);deep=mag.dyed(k=.62);pink=mag.dyed((226,128,232),mu=(0,90,255,255))
    a.drop([44,45,60,61,74,75]);a.shorts(navy,decos=[a.ring(.786,4,mag),a.seam(90),a.seam(270)])
