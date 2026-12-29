"""CD_113w: her own cream gown with its swags, ruffles and flounce, open before over the red one, and the ribbons behind, only shorter, the waist as on foot; the gold chain ends above the saddle; red riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24)
    a.shorts(red,least=.007,most=.013,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)]);a.trim([9],.80,front=True)
    a.mine(red,([1],dict(y0=1.0,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),([0],dict(y0=1.02,out=.006,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),flare=.18)
    a.forward(y0=1.02,k=.34)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2],y0=1.04,k=.27,tilt=.30,out=.022,narrow=0,back=True)]   # the two ribbons behind whole, with their points
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=1.05,k=.36,tilt=.42,out=.034,narrow=0)]   # the golden band whole over the lap
