"""CD_024y: under the feathered peplum her own train, ruffles and apron, only shorter, so that the waist is that of the outfit on foot; white riding shorts with a gold edge over her own white and gold leg armour"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();K=g.e.named('Keep')[0];k=(pc==0)&(P[:,1]<.93)&(g.e.on(D,'Sk|Apron|Cloth')>.3);wh=g.fabric(1700,520,1780,690,size=50).dyed((232,232,236));gold=g.fabric(1220,1780,1370,1980,size=60)
    a.shorts(wh,hem=.79,least=.008,most=.016,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)])
    g.e.cover(D,np.flatnonzero(k&(P[:,2]>=.02)))   # the long feathers before, four layers deep over the raised lap
    a.mine(wh,([0],dict(where=k&(P[:,2]<.02),low=.67,fold=True,y0=.95,lining=False)),([1,2],dict(y0=.97,out=.006,relief=.6,low=.67,fold=True)),([11],dict(y0=.95,out=.012,relief=.5,low=.67,fold=True,lining=False)),([0],dict(sh=K,y0=.92,out=.016,wide=.20,relief=.5,lining=False)),H=.72,front=.03)
    a.rigid([10],size=.42,turn=-24,move=(0,.0,.030),bone={'Jnt_C_Hip':1.})   # the long pendant whole, a size smaller
