"""CD_101: his own white robe with the tan triangles, the black pleated one with its folded gold edge and the plum sashes before and behind, only shorter, the waist as on foot; full cream trousers tucked into his grey stockings; the red arm scarf hangs less low"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;
    wh=g.fabric(640,1040,720,1260,size=90);tri=g.cut(28,1378,232,1446);gold=g.fabric(420,780,760,840,size=40);bl=g.fabric(1240,1200,1360,1500,size=90);gr=bl.dyed((74,72,78));pl=g.fabric(1630,700,1720,1100,size=60)
    a.pants('regular',wh,hem=.37,flare=.013,decos=[a.frieze(tri,.600,.540,n=4,r=.090),a.ring(.612,8,bl),a.ring(.528,8,bl),a.ring(.612,2.4,gold),a.ring(.528,2.4,gold),a.stripe(90,26,bl,y0=1.05,y1=.612,edge=(3.4,gold)),a.seam(270,ink=(150,140,130))])
    n=g.e.named('PartsA')[0];q=g.e.sh[n];y=q['P0'][:,1];q['P'][:,1]=np.where(y<1.12,1.12-(1.12-y)*.55,q['P'][:,1]);q['done'][:]=True   # the scarf's loops end above the knee
    a.mine(bl,([4],dict(y0=1.0,sew=.02,low=.20)),([2,3],dict(y0=1.0,low=.60,up=.05,fold=True,relief=.5,out=.016)),H=.66,front=.11,back=.27)
    a.drop([40,41])   # two small ends beside the clasp: crushed on the raised thigh
    g.last=[*getattr(g,"last",[]),lambda:a.lap([30],y0=.98,k=.22,tilt=.25,out=.030,narrow=0,back=True)]
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([25],y0=1.0,k=0.36,tilt=0.42,out=0.032,narrow=.1),a.lap([20],y0=0.99,k=0.49,tilt=0.40,out=0.038,narrow=.1),)]   # front panels whole over the lap
