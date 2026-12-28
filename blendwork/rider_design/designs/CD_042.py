"""CD_042: dark green trousers with the gold zigzag of his skirt running down to the knee, in his own greaves; a new short kilt with the zigzag along its hem under the green wrap, his trefoil on a short tab"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,6]});u_=g.e.sh[D]['uv']%1;a.drop([2,4,6,17,28]+[i for i in range(30,a.pc().max()+1) if (a.pc()==i).any() and .285<u_[a.pc()==i,0].mean()<.345 and .24<u_[a.pc()==i,1].mean()<.36]);H=.785
    gr=g.fabric(760,1330,1000,1420,size=80);dk=g.fabric(600,1880,740,1980,size=80);gold=g.fabric(200,770,240,1000,size=50);tre=g.cut(1860,585,2022,736,only=((222,190,150),90),soft=30);teal=g.fabric(1870,480,1960,570,size=60)
    p=a.pants('regular',gr,hem=.44,decos=[a.zig(9,.70,.535,2.8,gold),a.ring(.520,3,gold),a.seam(270)],under=[9,10,14,15])
    k=dict(on=[],over=[1],front=.0,back=.13,top=1.03)
    a.tab(teal,None,0,.80,w=14.,top=1.03,point=-.012,lift=.014,flare=.10,on=[],decos=[a.emblem(tre,0,.872,.072,r=.21,up=.8)])
    # the green wrap round the hips and the kilt under it are one cloth, so that nothing of the one comes through the other in the lap: the wrap with its folds and the gold lines behind, its edge laid over the dark kilt with the zigzag
    w_=lambda x:np.interp(x,[0,30,80,130,180],[.900,.888,.868,.873,.878])
    def wrap(c):
        x=np.arange(-14,196,2.);c.put(c.poly(np.r_[np.c_[x,np.full(len(x),1.3)],np.c_[x,w_(x)][::-1]]),teal,up=1.6)
        for k in(.17,.36,.56,.78):y=1.035+(w_(x)-1.035)*k;c.groove(c.line(np.c_[x,y+.006*np.sin(np.radians(x*5+k*300))],2.4),1.,(20,80,64));c.light(c.line(np.c_[x,y+.006+.006*np.sin(np.radians(x*5+k*300))],2.),.16)
        c.ink(c.line(np.c_[x,w_(x)],1.8),1.2,(10,34,30));c.light(c.line(np.c_[x,w_(x)+.004],1.6),.2)
        for d,m_ in((.018,2.6),(.030,1.6)):l=c.line([(150,w_(150)+d),(165,w_(165)+d+.004),(196,w_(180)+d+.012)],m_);c.put(l,gold,up=.5)
    a.skirt(dk,H,flare=.14,lift=.010,pleats=14,depth=.003,decos=[a.grad(gr,H+.13,H+.03),a.zig(34,H+.075,H+.006,2.4,gold),a.pleats(14,H+.09,H+.02,(6,14,14)),wrap],**{**k,'over':[1,21,28],'top':1.062})
    a.tab(dk,None,180,.905,w=15.,top=1.09,point=.012,lift=.020,flare=.13,on=[],over=[23],decos=[lambda c:[c.groove(c.line([(180+x*.6,1.1),(180+x*1.5,.88)],1.8),.9,(6,14,14)) for x in(-7,-2.5,2.5,7)]])   # the dark tail under the golden plate, short; its old one stood up as a spike
    a.rigid([23]);a.above([21],over=[16],gap=.004)
    P0=g.e.sh[D]['P0'];pc=a.pc()
    for i in range(34,95):   # the beads over the back lie on the skin, each whole
        k=pc==i
        if k.any() and np.ptp(P0[k],axis=0).max()<.05 and P0[k,1].mean()>1.04 and P0[k,2].mean()<.02 and np.hypot(P0[k,0],P0[k,2]).mean()<.25:m=P0[k].mean(0);a.charm([i],move=(m[0]/np.hypot(m[0],m[2])*.012,0,m[2]/np.hypot(m[0],m[2])*.012))
