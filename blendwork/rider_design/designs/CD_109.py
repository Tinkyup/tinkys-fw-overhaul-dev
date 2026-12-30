"""CD_109: his own slate robe over the brown one, with its bindings and the corded flaps before and behind, only shorter, under the belt and shirt as on foot; trousers of the dark brown under-robe gathered into dark ribbed boots, a gold cord with its ring down the side"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1]});a.drop([1]);H=.74;ink=(20,24,32)
    sl=g.fabric(1500,1450,1620,1650,size=110);dk=g.fabric(1160,900,1300,1100,size=110);nv=g.fabric(860,1830,1400,1880,size=60);gold=g.fabric(100,430,440,470,size=50);gn=g.fabric(1000,1760,1060,1800,size=20) if 0 else nv
    def cord(c):
        x=90;m=c.line([(x,1.0),(x,.60)],4.2);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[x+5*np.cos(t),.592+.0085*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('straight',dk,hem=.238,flare=.006,decos=[cord,a.field([(-125,.46),(305,.46),(305,.20),(-125,.20)],nv),a.pleats(30,.455,.25,ink),a.seam(270)])
    a.drop([0],sh=K);a.drop([3,4]);H=.665;h_=lambda x:np.interp(abs(x),[0,60,120,180],[.775,.685,.69,.80])
    def robe(c):   # his slate robe with its dark bindings, open at the sides over the brown one
        br_=c.poly([(56,1.1),(60,.55),(114,.55),(110,1.1)]);c.put(br_,dk,up=-.6,ao=.7,aomm=6)
        for x,y in((56,60),(110,114)):b=c.line([(x,1.1),(y,.55)],13);c.put(b,nv,up=.9,ao=.5);c.ink(b,1.1,ink)
        b=np.minimum(c.line([(x,h_(x)+.012) for x in range(-9,190,3)],13),1-br_);c.put(b,nv,up=.9,ao=.5);c.ink(b,1.1,ink)
    g.keepguide=True   # laid on in layers his robe came out in shreds (critics' standard, 2026-12-30): made anew with its bindings, his own corded flaps on it
    a.drop([18,20,22]);a.mine(sl,([19,21,23],dict(y0=.985,low='own',up=.05,out=.014,relief=.5,lining=False)),H=H,front=.11,back=.27,top=1.05,flare=.14,decos=[robe],ppm=520)
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([17],out=.004),a.drop([16,18,20,22,37,38,39]))]
