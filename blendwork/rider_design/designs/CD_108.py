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
    fu=g.fabric(60,60,300,300,size=90);fl_=lambda x:.895+.022*np.abs(np.sin(np.radians((np.asarray(x)-180)*180/11.)))+.10*np.clip((150-np.asarray(x))/26,0,1)**1.4
    def plumes(c):
        for j,y in enumerate(np.arange(.925,1.13,.034)):
            for i in range(-1,7):
                x=180-11*i-(5.5 if j%2 else 0);k=.94+.05*((i*7+j*3)%4);m=c.poly([(x-5.6,y+.060),(x-5.9,y+.026),(x-3.2,y+.004),(x-1.2,y-.004),(x,y-.022),(x+2.0,y-.002),(x+4.4,y+.010),(x+5.9,y+.028),(x+5.6,y+.060)]);c.put(m,fu.dyed(k=k),up=1.1,ao=.45,aomm=5);c.ink(m,1.1,(120,104,84));c.groove(c.line([(x,y-.012),(x+.3,y+.034)],1.),.6,(150,134,110))
        for y in np.arange(.930,1.12,.036):m=c.poly([(173.6,y+.004),(180,y-.018),(186.4,y+.004),(180,y+.018)]);c.put(m,gold,up=1.8,ao=.6,aomm=4);c.ink(m,1.2,dark(gold))
    a.skirt(fu,fl_,top=1.15,name='pelt',span=(124.,180.),flare=.16,lift=.020,on=[],level=True,decos=[plumes])
