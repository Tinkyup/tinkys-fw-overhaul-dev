"""CD_010x: her own skirt, only shorter, blue fading to pink with its gold scrolls and the white inside, open over the left thigh as on foot; belt, chains of beads and tassels lie on it; blue riding shorts with a gold edge, her own white stockings and golden greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();blue=g.fabric(560,1200,860,1420,size=120);gold=g.fabric(560,300,680,400,size=60)
    a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    lie=[i for i in range(pc.max()+1) if i not in (0,25) and (pc==i).any() and .78<P[pc==i,1].min()<1.02 and np.abs(P[pc==i,0]).max()<.26 and P[pc==i,1].max()<1.03]
    def closed(x,y):e=np.interp(y,[.15,.60,.90],[-36.,9.,33.]);return np.where((x>-150)&(x<=e+3),-150+(x+150)*(44+150)/(e+150),x)
    g.warp=closed
    a.mine(blue,([0],dict(y0=1.02,relief=.4,lining=False,low=('hem',0.),mid=.12)),H=.62,front=.06,back=.21,flare=.22);a.follow(lie,0)
