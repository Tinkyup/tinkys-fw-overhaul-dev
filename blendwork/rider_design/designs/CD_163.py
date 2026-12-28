"""CD_163: the white tunic skirt whole, with its gold fringe along the hem, on the thigh and before the back of the saddle; the cape ends above it (capelist.py); riding shorts in the cream of the tunic with its gold braid"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;wh=g.fabric(1434,594,1740,778,size=110).dyed((214,196,186));gold=g.fabric(26,500,54,1900,size=26).dyed((224,178,120));P=g.e.sh[D]['P0'];pc=a.pc()
    a.shorts(wh,hem=.76,top=.88,decos=[a.ring(.772,6,gold),a.seam(90),a.seam(270)])
    b=next(k for k in g.e.sh if 'Mat_Body' in k and 'hadow' not in k);Q=g.e.sh[b]['P0'];g.e.cover(b,np.flatnonzero((Q[:,1]>.6)&(Q[:,1]<.915)&(np.abs(Q[:,0])<.25)&(g.e.on(b,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)))
    a.drop([0,1],sh=next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k));a.drop([0]);H=.735;lt=wh.dyed((226,212,202));dg=gold.dyed(k=.72)
    def fringe(c):
        m=c.poly([(-10,H+.030),(195,H+.030),(195,H-.05),(-10,H-.05)]);c.put(m,gold,up=.8);c.groove(np.max([c.line([(x,H+.026),(x,H-.02)],.9) for x in np.arange(-2,184,1.6)],0),.9,(150,110,60));r=c.line([(-10,H+.029),(195,H+.029)],3.6);c.put(r,gold,up=1.4);c.ink(r,1.1,(120,84,44))
    a.skirt(lt,H,top=1.13,on=[],over=[1],front=.05,back=.125,pleats=24,depth=.003,flare=.16,decos=[a.pleats(24,1.12,H+.04,(170,150,142)),fringe])
    N=g.e.named('PartsA')[0];q=g.e.sh[N];P=q['P0'];v=np.flatnonzero((a.pc(N)==0)&(P[:,1]>.95)&(P[:,1]<1.20)&(P[:,2]>.04)&(P[:,0]<.14));q['P'][v,2]+=.016;q['done'][v]=True   # its gold edge came through the red flap
    g.e.cover(N,np.flatnonzero((a.pc(N)==0)&(P[:,0]<.035)&(P[:,2]>.05)&(P[:,1]<1.075)))
