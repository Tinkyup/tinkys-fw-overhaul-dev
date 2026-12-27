"""CD_044y: the red shawl whole and short round her left hip and behind, with its birds, white points and cream edge; leather flaps, bands and blue greaves her own; navy riding shorts with a red edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;C=g.e.named('Cloth')[0];P=g.e.sh[C]['P0'];g.e.cover(C,np.flatnonzero(P[:,1]<.985));0
    pc=a.pc();Q=g.e.sh[D]['P0'];fl=[i for i in range(pc.max()+1) if .68<Q[pc==i,1].min()<.76 and Q[pc==i,1].max()<1.0];a.drop([i for i in fl if not -112<np.degrees(np.arctan2(Q[pc==i,0].mean(),Q[pc==i,2].mean()))<12])   # the flaps under the shawl
    nv=g.fabric(1660,300,1980,420,size=80);cr=g.fabric(1420,690,1980,740,size=30);red=g.fabric(400,1580,640,1630,size=50).dyed((204,50,36))
    a.shorts(nv,decos=[a.ring(.786,4,red),a.seam(90),a.seam(270)]);H=.735;b=g.cut(338,1150,700,1486)[::-1];k=dict(top=1.05,on=[(D,6)],over=[4],front=.05,back=.125,flare=.15,lift=.010,pleats=12,depth=.004,ppm=1100)
    dec=[a.frieze(b,H+.175,H+.012,r=.21),a.ring(H+.007,8,cr)]
    a.skirt(red,lambda x:H+.05*np.exp(-(x/32.)**2)+.125*np.exp(-((180-x)/48.)**2)+.05*np.clip((30-x)/25,0,1),side=(1,),span=(8.,180.),decos=dec,**k)
    a.skirt(red,lambda x:H+.125*np.exp(-((180-x)/48.)**2)+.06*np.clip((140-x)/30,0,1),side=(-1,),span=(108.,180.),name='skirt back',decos=dec,**k)
