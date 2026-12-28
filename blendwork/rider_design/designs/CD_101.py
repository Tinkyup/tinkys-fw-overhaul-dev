"""CD_101: the black pleated coat skirt whole and short, open before, with its grey edge and gold line; the plum sash ends with fringes before and behind; full cream trousers with the tan triangles of his underskirt, tucked into his grey stockings; the red arm scarf hangs less low"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[2,3,4,20,25,30]});a.drop([2,3,4,20,25,30])
    wh=g.fabric(640,1040,720,1260,size=90);tri=g.cut(28,1378,232,1446);gold=g.fabric(420,780,760,840,size=40);bl=g.fabric(1240,1200,1360,1500,size=90);gr=bl.dyed((74,72,78));pl=g.fabric(1630,700,1720,1100,size=60)
    a.pants('regular',wh,hem=.37,flare=.013,decos=[a.frieze(tri,.600,.540,n=4,r=.090),a.ring(.612,8,bl),a.ring(.528,8,bl),a.ring(.612,2.4,gold),a.ring(.528,2.4,gold),a.stripe(90,26,bl,y0=1.05,y1=.612,edge=(3.4,gold)),a.seam(270,ink=(150,140,130))])
    H=.80;h=lambda x:H+.13*np.exp(-((180-x)/48.)**2)+.10*np.clip((60-x)/34,0,1)**1.5
    def edge(c):
        m=c.poly([(-10,H+.018),(195,H+.018),(195,H-.05),(-10,H-.05)]);c.put(m,gr,up=.6);c.ink(m,1.,(30,28,32));m=c.line([(-10,H+.024),(195,H+.024)],2.2);c.put(m,gold,up=.8)
    a.skirt(bl,h,top=1.13,on=[],over=[1,11,19],span=(26.,180.),flare=.12,pleats=22,depth=.005,decos=[a.pleats(22,1.1,H+.03,(16,16,18)),edge])
    t=lambda lo:[a.fringe(150,lo+.030,lo-.02,pl.dyed(k=.86),(40,28,30))]
    a.tab(pl,None,0,.86,w=15.,top=1.08,point=.0,lift=.017,on=[],decos=t(.86));a.tab(pl,None,180,.945,w=15.,top=1.10,point=.0,lift=.019,on=[],decos=t(.945))
    n=g.e.named('PartsA')[0];q=g.e.sh[n];y=q['P0'][:,1];q['P'][:,1]=np.where(y<1.12,1.12-(1.12-y)*.55,q['P'][:,1]);q['done'][:]=True   # the scarf's loops end above the knee
    a.drape(D,np.flatnonzero(np.isin(a.pc(),[11,19])&(g.e.sh[D]['P0'][:,1]<1.06)));a.drop([11,19]);a.above([1],gap=.010,low=.80,top=1.2)   # the loops of the sash lie on hip and thigh
