"""CD_044y: her own red shawl, only shorter, under the belt as on foot, round her left hip and behind, with its birds, white points and cream edge; leather flaps, bands and blue greaves her own; navy riding shorts with a red edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;C=g.e.named('Cloth')[0];P=g.e.sh[C]['P0']
    nv=g.fabric(1660,300,1980,420,size=80);red=g.fabric(400,1580,640,1630,size=50).dyed((204,50,36));fl=[35,*range(42,53)]
    a.shorts(nv,decos=[a.ring(.786,4,red),a.seam(90),a.seam(270)])
    a.mine(red,(fl,dict(y0=1.02,relief=.7,lining=False,low=('half',0.62))),([0],dict(sh=C,y0=1.04,low=.60,fold=True,relief=.6,out=.012)),H=.63,front=.06,back=.21,flare=.20)
