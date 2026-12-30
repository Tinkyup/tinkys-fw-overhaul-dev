"""CD_050: her own blue gown made anew for the saddle (the long one gathered up was torn at the back corner), straight from under the coral belt: folds, the coral zigzag band and the scallops with their gold-eyed arrows at the hem, the white frills before; corset and golden cage as they were; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=q=None;q=g.e.sh[D];P=q['P0'];pc=a.pc();bl=g.fabric(1000,1660,1200,1900,size=110);gold=g.fabric(1810,1100,1970,1160,size=40);wh=g.fabric(1590,790,1680,880,size=40)
    sc=g.cut(112,18,1888,243,key=(188,188,188),tol=8,soft=10);zz=g.cut(478,240,2030,336);dk=g.fabric(20,2,1400,14,size=12)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero(pc==19);q['P'][v,1]=np.interp(P[v,1],[P[v,1].min(),.96],[.87,.975]);q['P'][v,2]=P[v,2]*.86;q['done'][v]=True   # the golden point behind ends above the saddle
    g.loose=[(D,4),(D,5),(D,19)]   # the golden cage is metal: it keeps its shape and its own joints
    v=np.flatnonzero(pc==1);q['drop'][v]=9;q['done'][v]=True
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;ink=dark(bl,.5);n=13
    def draw(c):
        for x_ in (30,47,66,86,107,129,150,170):c.groove(c.line([(x_,1.10),(x_+1.5,lo+.135)],1.6),.8,ink)
        y0,y1=lo+.098,lo+.128;w=36.   # coral band
        for i in range(-1,3):c.stamp(zz,[(i*96.,y1),(i*96.+96,y1),(i*96.+96,y0),(i*96.,y0)],relief=.4)
        c.ink(c.line([(-9,y1),(190,y1)],1.4),1.,ink);c.ink(c.line([(-9,y0),(190,y0)],1.4),1.,ink)
        for i in range(8):   # the scallops: one arrow with its gold eye to each
            x0=i*24.;m=c.poly([(x0+t,lo+.030-.028*np.sin(np.pi*t/24.)**.7) for t in np.linspace(0,24,24)]);c.ink(c.line([(x0+t,lo+.030-.024*np.sin(np.pi*t/24.)**.7) for t in np.linspace(0,24,24)],1.6),1.2,ink)
            z=x0+12;ar=c.poly([(z,lo+.088),(z+6,lo+.052),(z+1.2,lo+.050),(z+.8,lo+.012),(z-.8,lo+.012),(z-1.2,lo+.050),(z-6,lo+.052)]);c.put(ar,dk,up=.5);c.ink(ar,1.1,dark(bl,.25));e=c.poly([(z,lo+.078),(z+2.6,lo+.058),(z-2.6,lo+.058)]);c.put(e,gold,up=.6);c.ink(e,.9,dark(gold))
    a.skirt(bl,H,f_,b_,on=[],top=1.07,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    a.drop([57,58,59,63,64,65,*[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<.35 and np.ptp(P[pc==i],0).max()<.07 and abs(P[pc==i,0].mean())<.24 and P[pc==i,2].mean()>.15]])
    a.drop([i for i in range(pc.max()+1) if (pc==i).any() and i not in(1,3,21,4,5,19) and P[pc==i,1].max()<.90 and P[pc==i,1].min()>.10 and np.hypot(*P[pc==i][:,[0,2]].mean(0))>.17])
    a.asis([2,23])   # the white lacing behind in one piece
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([3,21],y0=0.98,k=0.36,tilt=0.42,out=0.024,narrow=0),)]   # the frills whole over the lap
