"""CD_044y: her own red shawl, only shorter, under the belt as on foot, round her left hip and behind, with its birds, white points and cream edge; leather flaps, bands and blue greaves her own; navy riding shorts with a red edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;C=g.e.named('Cloth')[0];P=g.e.sh[C]['P0']
    pc=a.pc();Q=g.e.sh[D]['P0'];fl=[i for i in range(pc.max()+1) if .68<Q[pc==i,1].min()<.76 and Q[pc==i,1].max()<1.0];a.drop([i for i in fl if not -112<np.degrees(np.arctan2(Q[pc==i,0].mean(),Q[pc==i,2].mean()))<12])   # the flaps under the shawl
    nv=g.fabric(1660,300,1980,420,size=80);cr=g.fabric(1420,690,1980,740,size=30);red=g.fabric(400,1580,640,1630,size=50).dyed((204,50,36))
    a.shorts(nv,decos=[a.ring(.786,4,red),a.seam(90),a.seam(270)])
    a.mine(red,([0],dict(sh=C,y0=.985)),H=.725)
