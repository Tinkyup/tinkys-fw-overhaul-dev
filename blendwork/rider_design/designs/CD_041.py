"""CD_041: her own two skirts with petals, lace, ruffles and lacing, only shorter; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;
    bk=g.fabric(540,480,800,860,size=120);ch=g.fabric(560,1100,900,1350,size=110);lace=bk.dyed((24,22,24));rose=g.fabric(1970,850,2030,1020,size=20).dyed((98,72,78));blue=g.fabric(740,980,810,1080,size=40).dyed((124,150,200));H=.725
    a.mine(bk,([7],dict(y0=1.0,low=.63)),([*range(51,61),62,63],dict(y0=1.0,low=.63,lining=False,out=.004)),([0],dict(y0=1.04,low=.63,out=.012)),H=.690,front=.04,flare=.20)
    a.follow([15,16,19,20,21,22,23,24,25,26,35,37,40,41,*range(69,83),*range(94,104)],0,size='ride')
