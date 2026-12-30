"""Nuzzuo: teal hunting breeches quilted and laced like his vest, with the zigzag of his belt; over them his own skirt, the lower row of fur, the brown pleats and the dark blue cloth, only shorter; spiked gold knee guards from his shoulder armour,
cloth wraps and his own sandals below; his fur, belt, rings and tassel stay"""
from atelier import *
def build(g):
    a_=A(g);g.late=[];e=g.e;D=g.shape
    teal=g.fabric(860,1040,1020,1110,size=56);blue=g.fabric(1540,700,1640,880,size=64);indigo=g.fabric(1330,1290,1520,1390,size=60);brown=g.fabric(1870,1700,2020,1800,size=80);tan=g.fabric(60,1640,130,1720,size=40);gold=g.fabric(630,775,745,835,size=44);violet=g.fabric(1040,560,1190,700,size=22);sky=g.fabric(955,535,1025,570,size=24);wrap=g.fabric(1215,815,1400,868,size=30).dyed((226,217,212))
    tink=(12,38,50);gink=(84,60,36);bink=(52,34,30);wink=(132,118,116)
    pc=e.pieces(D);g.bare(.16,1.055)
    # the upper row of fur stays; the lower one, the ring and the tassel behind would lie in every saddle. The belt shows under it
    q=e.sh[D];P=q['P0']
    def close(P):   # as a whole: the tufts keep their relief, only the ground they stand on comes closer
        b=np.clip((1.12-P[:,1])/.10,0,1);b=b*b*(3-2*b);o=P.copy();k=np.flatnonzero(P[:,2]<-.06);T=cKDTree(P[k]*[1,1,.3]);n=[P[k][i,2].mean() for i in T.query_ball_point(P[k]*[1,1,.3],.035)];e_=np.minimum(np.array(n),-.12);o[k,2]+=(-e_-.12)*.80*b[k];return o
    for i_ in(1,5,36):v=np.flatnonzero(pc==i_);q['P'][v]=close(P[v]);q['done'][v]=True
    q['same']=np.flatnonzero(pc==1)
    v=np.flatnonzero(np.isin(pc,[5,36]));q['P'][v,2]+=.034*np.clip((P[v,1]-.955)/.02,0,1)*np.clip((-P[v,2]-.05)/.05,0,1)   # belt and waistband stay under the fur
    v=np.flatnonzero((pc==1)&(P[:,2]<-.02));y=q['P'][v,1];q['P'][v,1]=np.where(y<1.005,1.005-(1.005-y)*.95,y)   # no lock of fur hangs down behind the hip
    orn=[i for i in range(1,pc.max()+1) if P[pc==i][:,2].mean()<-.14 and P[pc==i][:,1].max()<1.0 and P[pc==i][:,1].min()>.68];e.cover(D,np.flatnonzero(np.isin(pc,orn)));v=np.flatnonzero(np.isin(pc,[1,36]));s_=.45*np.clip((P[v,1]-1.03)/.10,0,1);g.hang(D,v,{'Jnt_C_Hip':1-s_,'Jnt_C_Spine1':s_})
    # leather strips, knot, gold ring and tassel in front: the same pieces, shorter, one with the hip
    v=np.flatnonzero(np.isin(pc,[103,125,126,127,128]));d=np.clip(1.0-P[v,1],0,None);q['P'][v,1]=np.where(P[v,1]<1.0,1.0-d*.50,P[v,1]);q['P'][v,0]=P[v,0]*(1-.42*np.clip((.985-P[v,1])/.08,0,1));q['P'][v,2]=P[v,2]+d*.24-.013*np.clip((P[v,1]-.970)/.02,0,1);g.hang(D,v,{'Jnt_C_Hip':1.})
    v=np.flatnonzero(np.isin(pc,[13,41]));c=np.array([0,.965,.150]);q['P'][v]=(P[v]-c)*[.66,.58,.66]+c+[0,0,.022];g.hang(D,v,{'Jnt_C_Hip':1.})
    v=np.flatnonzero((pc==5)&(P[:,2]>.10)&(np.abs(P[:,0])<.12));g.hang(D,v,{'Jnt_C_Hip':1.})
    zig=g.cut(228,1444,856,1491,key=(189,189,189),tol=40,soft=20)
    def draw(c):
        c.shade(np.clip(-c.fold[1],0,1)*.5+np.clip(np.abs(c.fold[0])-.1,0,1)*.4)
        for a in(-48,-16,16,48,132,164,196,228):   # stitched channels of his vest
            y=np.linspace(1.05,.60,30);c.groove(c.line(np.c_[a+6*np.sin((1.05-y)*7),y],1.3),1.1,tink)
        for i in range(3):   # the plaited band of his belt
            c.stamp(zig,[(-90+120*i,.655),(30+120*i,.655),(30+120*i,.612),(-90+120*i,.612)],mu=blue.mu,relief=1.3)
        for yv in(.660,.607,.560):b=c.line([(-120,yv),(300,yv)],5);c.put(b,indigo,up=1.2,ao=.5);c.ink(b,1.,tink)
    p=g.trousers('CD_143',1,1.07,.40,draw,fabric=teal,folds=.8,ease=lambda y,a,o:np.clip(o,.004,.03)*np.where(y<.62,.5,1.));p.c0=(128,28,0,255);g.tuck(p,1.0,.004)
    # his brown pleats and the dark blue cloth in their opening before, made anew: laid on the thighs in three layers of their own they came out as rags (critics, 2026-12-30). His lower fur lies on them
    a_.drop([0,3,7]);g.keepguide=True   # the lower fur too: there is no room for it before the saddle, pressed together it was a crumpled roll (2026-12-30)
    def pleated(c):
        o=c.poly([(-26,1.1),(-30,.55),(30,.55),(26,1.1)]);c.put(o,indigo,up=-.6,ao=.7,aomm=6)
        for s in(-1,1):b=c.line([(s*27,1.1),(s*31,.55)],7);c.put(b,tan,up=.8,ao=.5);c.ink(b,1.1,bink)
        for t in range(46,320,16):
            if t<316:c.groove(c.line([(t,1.0),(t+1.,.55)],1.8),1.2,bink)
    a_.mine(brown,H=.66,front=.06,back=.22,flare=.12,top=1.02,decos=[pleated],ppm=520)
    # knee guards: the plates and spikes of his shoulder
    P_=[(0,.440),(.030,.470),(.052,.520),(.060,.560),(.056,.600),(.030,.622),(0,.632)];kn=Polygon(P_+[(-x,y) for x,y in P_[-2:0:-1]])
    def dknee(c):
        o=c.outline;c.ink(c.shape(o.buffer(-.004)),1.3,gink);c.hgt+=gaussian_filter(c.shape(o.difference(o.buffer(-.006))),1.)*c.mm(1.4)
        for yv in(.585,.545,.505):x=np.linspace(-.058,.058,30);l=np.c_[x,yv-.030*(1-(x/.058)**2)+.012];c.groove(c.line(l,1.4),1.,gink);c.light(np.roll(c.line(l,2.2),int(c.mm(1.8)),0),.25)
    k=g.panel('knee',kn,dknee,at=2,lift=.004,thick=.006,dome=.012,fabric=gold,bone={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45},round_=.005);k.c0=(128,255,0,255)
    def dspike(c):c.ink(c.shape(c.outline.buffer(-.002)),1.,gink)
    for i,(yv,r) in enumerate(((.578,.024),(.520,.019))):
        t=np.linspace(0,2*np.pi,15)[:-1];s_=g.panel('spike%d'%i,Polygon(np.c_[r*np.cos(t),yv+r*np.sin(t)]),dspike,at=2,lift=.012,thick=.004,dome=.0,flare=lambda x,y,yv=yv,r=r:(.046 if r>.02 else .036)*(1-np.clip(np.hypot(x,y-yv)/r,0,1))**1.15,fabric=gold,step=.006,back=False,bone={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45},round_=.0);s_.c0=(128,235,0,255)
    # wraps from the knee into his own leg cloths
    def dwrap(c):
        yy=np.linspace(0,1,c.h)[:,None]
        for i,y0 in enumerate(np.linspace(.545,.33,9)):x=np.linspace(-120,300,60);s_=1 if i%2 else -1;l=np.c_[x,y0+s_*.012*np.sin(np.radians(x+20))-.006];c.groove(c.line(l,1.3),1.,wink);c.shade(gaussian_filter(np.roll(c.line(l,5),int(c.mm(4)),0),c.mm(3))*.5)
    h=g.trousers('CD_005x',0,.555,.300,dwrap,fabric=wrap,folds=0.,res=(800,420),ease=lambda y,a,o:np.full(len(y),.0075));h.name='wrap';h.c0=(128,45,0,255);g.inside(p,h,gap=.007);g.inside(h,D,[18,19],gap=.002)
    g.last=[*getattr(g,'last',[]),lambda:(a_.drop([13,41,103,125,126,127,128]))]   # the slats and the blue tassel before them
    a_.forward(y0=.99,k=.66,tilt=.50,out=.004)
