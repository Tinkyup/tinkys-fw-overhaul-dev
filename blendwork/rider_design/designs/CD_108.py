"""CD_108: cream trousers with the violet border and the gold cords and rings of his cape at the knee, in his own strapped boots; the cream skirt short and whole, pleated, the violet tabard with its golden flower before it, the fur behind"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();s=[i for i in range(pc.max()+1) if (pc==i).any() and .59<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.66];a.ready({D:[0,1]+s});a.drop([1,4,138,139,140,141,142,143,144,146]+s);
    cr=g.fabric(760,1640,900,1900,size=120);vi=g.fabric(1380,1500,1600,1900,size=110);cord=g.cut(1700,1925,2020,2015,key=(62,52,74),tol=44,soft=20);gold=g.fabric(900,1280,1000,1330,size=40)
    def loops(c):
        n=5
        for i in range(-1,n+1):
            x=-90+72*i;m=c.line([(x-26,.60),(x-20,.655),(x-6,.685),(x-10,.735)],3.6);k=c.line([(x+26,.60),(x+20,.655),(x+6,.685),(x+10,.735)],3.6)
            for z in(m,k):c.put(z,gold,up=1.2,ao=.4,aomm=3);c.ink(z,1.,dark(gold))
            for s in(-10,10):t=np.linspace(0,2*np.pi,20);z=c.line(np.c_[x+s+4.5*np.cos(t),.742+.0068*np.sin(t)],3.,True);c.put(z,gold,up=1.2);c.ink(z,1.,dark(gold))
    p=a.pants('regular',cr,hem=.425,decos=[a.field([(-125,.775),(305,.775),(305,.595),(-125,.595)],vi,edge=(3.4,gold)),loops,a.seam(270,ink=(130,122,110))],under=[8,9,12,13])
    g.outside(p,D,[12,13],.40,.52)
    q=g.e.sh[D];uv=q['uv']%1;g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.045+.055*np.clip((np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]))-122)/16,0,1))));H=.755;F=[n for n in g.e.sh if n.endswith('Mat_Far') and 'hadow' not in n and 'Dress' in n][0]
    a.loose(0,lambda d,y:y>.90 and abs(d)>128 or y>1.0,F)
    fl=g.cut(1826,1064,1954,1220,key=(56,46,68),tol=36,soft=16);side=lambda x:H+.055*np.exp(-(np.asarray(x)/32.)**2)+.120*np.exp(-((180-np.asarray(x))/48.)**2)
    a.skirt(cr,side,top=1.10,name='skirt',on=[],over=[],flare=.16,lift=.004,level=True,pleats=16,depth=.006,decos=[a.pleats(16,1.05,H+.03,(170,160,146)),lambda c:c.groove(c.line(np.c_[np.arange(-8,190,1.),side(np.abs(np.arange(-8,190,1.)))+.010],1.4),.7,(150,140,126))])
    def ends(c):
        for x in np.arange(-17,18,3.4):m=c.line([(x,.836),(x,.80)],9);c.put(m,vi,up=1.2);c.ink(m,1.,(30,24,38))
    a.tab(vi,None,0,.822,w=17.,top=1.10,point=0.,lift=.016,flare=.16,decos=[a.emblem(fl,0,.905,.105,r=.17,up=.8),lambda c:[c.groove(c.line([(x,1.1),(x,.80)],1.5),.8,(30,24,38)) for x in(-14.5,14.5)]])
    a.drop([19])   # a lone scale of the feather tail that went
    # the pelt behind with its feathers in rows and the gold scales down its middle, short, whole
    fu=g.fabric(60,60,300,300,size=90)
    # four rows of feathers one over the other, each with its own points standing free, as on the long tail
    for k,(y0,x0) in enumerate(((.900,128.),(.948,131.),(.996,135.))):
        n=12.;off=n/2*(k%2);tooth=lambda x,off=off:np.abs((((np.asarray(x)-180+off)/n)%1)*2-1)   # 0 at a feather's middle side, 1 at its tip
        hem=lambda x,y0=y0,x0=x0,tooth=tooth:y0+.030*(1-tooth(x)**1.3)+.055*np.clip((x0+20-np.asarray(x))/20,0,1)**1.3
        def plumes(c,y0=y0,off=off,k=k):
            for i in range(-1,6):
                x=180-n*i-off+n*0;t=x-n/2
                c.put(c.poly([(t-n/2,y0+.09),(t+n/2,y0+.09),(t+n/2,y0+.02),(t,y0-.03),(t-n/2,y0+.02)]),fu.dyed(k=.93+.05*((i*5+k*3)%3)),up=.6)
                c.groove(c.line([(t,y0+.004),(t+.4,y0+.075)],1.4),.9,(150,134,110))
                for s_ in(-1,1):
                    for u in(.2,.5):c.groove(c.line([(t+.2*s_,y0+.03+.05*u),(t+s_*n*.36,y0+.018+.05*u)],1.),.5,(176,160,134))
                c.groove(c.line([(t+n/2,y0+.03),(t+n/2,y0+.09)],1.3),.9,(120,104,84))
            m=c.poly([(174.4,y0+.050),(180,y0+.022),(185.6,y0+.050),(180,y0+.074)]);c.put(m,gold,up=1.8,ao=.6,aomm=4);c.ink(m,1.2,dark(gold))
        a.skirt(fu,hem,top=1.10,name='pelt %d'%k,span=(x0,180.),flare=.16+.02*k,lift=.016+.007*k,on=[],level=True,ppm=1300,decos=[plumes])
