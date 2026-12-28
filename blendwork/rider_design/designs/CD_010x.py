"""CD_010x: her skirt short, blue fading to pink, with its border of gold scrolls and the white edge, open over the left thigh as before; belt, chains of beads and tassels lie on it; blue riding shorts with a gold edge, her own white stockings and golden greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();n=a.D
    blue=g.fabric(560,1200,860,1420,size=120);pink=g.fabric(300,1700,700,1800,size=60);gold=g.fabric(560,300,680,400,size=60);white=g.fabric(1860,150,1980,400,size=90);fr=g.cut(60,1950,1430,2036);H=.72;ln=(120,116,130)
    a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.035)&(np.abs(P[:,0])<.42)))
    lie=[i for i in range(pc.max()+1) if i not in (0,25) and (pc==i).any() and .78<P[pc==i,1].min()<1.02 and np.abs(P[pc==i,0]).max()<.26 and P[pc==i,1].max()<1.03]
    def edge(*xs):
        def d(c):
            m=c.poly([(-20,H+.020),(200,H+.020),(200,H-.05),(-20,H-.05)]);c.put(m,white,up=.6);c.ink(m,1.2,ln)
            for x in xs:m=c.line([(x,H-.05),(x,1.2)],9);c.put(m,white,up=.7);c.ink(m,1.2,ln)
        return d
    dec=[a.grad(pink,H+.17,H+.075),a.frieze(fr,H+.060,H+.016,r=.21)];k=dict(top=1.085,on=[],over=[6]+lie,front=.05,back=.125,flare=.17,lift=.004,ppm=1200)
    a.skirt(blue,H,side=(-1,),decos=dec+[edge()],**k);a.skirt(blue,H,side=(1,),span=(0,16),name='skirt front',decos=dec+[edge(16)],**k);a.skirt(blue,H,side=(1,),span=(42,180),name='skirt back',decos=dec+[edge(42)],**k)
    for i in lie:   # the beads lie on the skirt and go with it: on their old joints they stood in the air
        v=np.flatnonzero(pc==i)
        if np.ptp(P[v],axis=0).max()<.06:a.drape(D,v,mid=g.e.sh[D]['P'][v].mean(0))
    a.waist([p for p in g.parts if p.name.startswith('skirt')],y0=.98,y1=1.07)
