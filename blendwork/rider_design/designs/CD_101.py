"""CD_101: his own white robe with the tan triangles, the black pleated one with its folded gold edge and the plum sashes before and behind, only shorter, the waist as on foot; full cream trousers tucked into his grey stockings; the red arm scarf hangs less low"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;
    wh=g.fabric(640,1040,720,1260,size=90);tri=g.cut(28,1378,232,1446);gold=g.fabric(420,780,760,840,size=40);bl=g.fabric(1240,1200,1360,1500,size=90);gr=bl.dyed((74,72,78));pl=g.fabric(1630,700,1720,1100,size=60)
    a.pants('regular',wh,hem=.37,flare=.013,decos=[a.frieze(tri,.600,.540,n=4,r=.090),a.ring(.612,8,bl),a.ring(.528,8,bl),a.ring(.612,2.4,gold),a.ring(.528,2.4,gold),a.stripe(90,26,bl,y0=1.05,y1=.612,edge=(3.4,gold)),a.seam(270,ink=(150,140,130))])
    n=g.e.named('PartsA')[0];q=g.e.sh[n];y=q['P0'][:,1];q['P'][:,1]=np.where(y<1.12,1.12-(1.12-y)*.55,q['P'][:,1]);q['done'][:]=True   # the scarf's loops end above the knee
    a.mine(bl,([4],dict(y0=1.0,sew=.02,low=.20)),([2,3],dict(y0=1.0,sew=.03,low=lambda d:.27-.20*np.clip((d-60)/80,0,1),out=.012)),([25],dict(y0=1.0,wide=.20,sew=.03,low=.28,out=.018)),([20],dict(y0=.99,wide=.20,sew=.03,low=.42,out=.024)),([30],dict(y0=.98,wide=.20,sew=.03,out=.014)),H=.66,front=.0,back=.19)
