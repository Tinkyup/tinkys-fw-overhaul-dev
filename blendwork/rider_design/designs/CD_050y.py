"""CD_050y: her own blue gown with its ruffled opening and white pleats, only shorter, joined at the golden belt as on foot; the gold hip wings smaller; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);D=g.shape
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    pc=a.pc();P_=g.e.sh[D]['P0'];gd=a.bycolour([0],lambda c,p:np.median(c.reshape(-1,3)[:,0])>np.median(c.reshape(-1,3)[:,2])+25 and p[:,1].max()>.955);v=np.flatnonzero((pc==0)&(P_[:,1]<np.where(P_[:,2]<0,.985,1.015))&~(gd&(P_[:,1]>.925)));g.e.cover(D,v);dp=bl.dyed(k=.80)   # her gown made anew for the saddle: gathered up it lay in patches over the lap (critics, 2026-12-30)
    H,f_,b_,w_=a.short(.68,.08,.12,.20);lo=H;ink=dark(bl,.5)
    def flower(c,x,y,r=.017):
        k=r/.0030;o=np.linspace(0,2*np.pi,60);R=.42+.58*np.abs(np.cos(2*o))**.8;z=np.c_[x+k*R*np.cos(o),y+r*R*np.sin(o)];c.put(c.poly(z),gold,up=.9);c.ink(c.line(z,1.3,True),1.,dark(gold,.45))
    def gown(c):
        for x_ in (52,68,86,104,122,142,162):c.groove(c.line([(x_,1.08),(x_+1.5,lo+.02)],1.7),.8,ink)
        yy=np.linspace(1.08,lo-.03,60);u=(1.08-yy)/(1.08-lo);e1=5+17*u;e2=e1+10+4.5*np.sin(yy*48)
        c.put(c.poly([(-120,1.09),*zip(e2,yy),(-120,lo-.03)]),dp,up=.5);c.ink(c.line(list(zip(e2,yy)),1.5),1.1,ink)   # the ruffle at the opening
        c.put(c.poly([(-120,1.09),*zip(e1+2.5*np.sin(yy*48+.8),yy),(-120,lo-.03)]),wh,up=.2);c.ink(c.line(list(zip(e1+2.5*np.sin(yy*48+.8),yy)),1.6),1.1,ink)
        for x_ in (0,4.5,9.5):c.groove(c.line([(x_*.4,1.0),(x_,lo)],1.2),.5,(150,152,170))
        for k,y in enumerate((1.01,.965,.92,.875)):u_=(1.08-y)/(1.08-lo);flower(c,5+17*u_+8.+(1.5 if k%2 else -1.),y,.013)
        for x_ in np.arange(46,186,17.):flower(c,x_,lo+.042)
        c.groove(c.line([(-9,lo+.006),(190,lo+.006)],1.4),.6,ink)
    a.skirt(bl,H,f_,b_,on=[],top=1.045,flare=w_,lift=.001,ppm=760,decos=[gown])
    a.asis([0],out=.011)   # the golden belt over it as on foot
    a.frame([5,6],(.13,1.10,0.),.60,12)   # the gold wings of the hips, smaller, as one piece with the hip
    q=g.e.sh[D];P=q['P0'];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[1,2])&(np.abs(P[:,0])>.30)&(P[:,1]<1.20));A0=np.c_[np.sign(P[v,0])*.33,np.full(len(v),1.17),np.full(len(v),-.07)];d=P[v]-A0;t=np.clip((np.linalg.norm(d,axis=1)-.05)/.10,0,1)[:,None];X[v]=A0+d*(1-.62*t);q['done'][v]=True   # the long ends of the sleeves, a hand long: they went through skirt and saddle
