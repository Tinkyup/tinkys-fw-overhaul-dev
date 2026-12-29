"""CD_010: her own gown, only shorter: the blue skirt with its pink tier and gold tracery open over the white one, garland, stars and bead chains on it, joined at the golden belt as on foot; blue riding shorts with a gold edge; white boots with gold cuffs (she is barefoot)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(700,1440,900,1560,size=90).dyed((94,112,200));gold=g.fabric(1360,60,1420,180,size=50);white=g.fabric(300,650,420,760,size=60).dyed((238,238,244))
    a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.boots(white,.46,[a.band(.014,.010,.45,.16,blue,(2.6,gold))],foot='Flow',cuff=(gold,.032,[a.ring(.455,2,blue),a.ring(.435,2,blue)]))
    a.mine(blue,([2],dict(relief=.5,low=.60,fold=True,lining=False)),([0],dict(out=.008,relief=.5,low=.32,fold=True)),H=.63,front=.06,back=.20,flare=.20)
    P=g.e.sh[D]['P0'];pc=a.pc();on=[i for i in range(3,pc.max()+1) if (pc==i).any() and .40<P[pc==i,1].mean()<.97 and np.hypot(*P[pc==i][:,[0,2]].mean(0))>.14]
    a.follow([i for i in on if i in range(8,31)],0,size=.62);a.follow([6,7],0,size=.8);a.follow([i for i in on if i>30],0,size=.8)
