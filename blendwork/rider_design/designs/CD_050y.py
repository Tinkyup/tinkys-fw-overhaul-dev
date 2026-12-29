"""CD_050y: her own blue gown with its ruffled opening and white pleats, only shorter, joined at the golden belt as on foot; the gold hip wings smaller; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);D=g.shape
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    w=a.bycolour([0],lambda c,p:np.ptp(c)<30)   # the white pleats and the white underskirt
    a.mine(bl,([0],dict(where=w,y0=.95,relief=.3,low=.42,fold=True,mid=.20)),([0],dict(where=~w,y0=.95,relief=.25,out=.006,low=.42,fold=True,mid=.20)),H=.62,front=.06,back=.19,flare=.22)
    a.frame([5,6],(.13,1.10,0.),.60,12)   # the gold wings of the hips, smaller, as one piece with the hip
    q=g.e.sh[D];P=q['P0'];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[1,2])&(np.abs(P[:,0])>.30)&(P[:,1]<1.20));A0=np.c_[np.sign(P[v,0])*.33,np.full(len(v),1.17),np.full(len(v),-.07)];d=P[v]-A0;t=np.clip((np.linalg.norm(d,axis=1)-.05)/.10,0,1)[:,None];X[v]=A0+d*(1-.62*t);q['done'][v]=True   # the long ends of the sleeves, a hand long: they went through skirt and saddle
    g.ironed={}   # one line from the belt over the lap
