"""Nuzzuo: teal hunting breeches quilted and laced like his vest, his woven shoulder strips with gold rings hung over the thigh, brown leather chaps with the zigzag of his belt, spiked gold knee guards from his shoulder armour,
cloth wraps and his own sandals below; his fur, belt, rings and tassel stay"""
from kit import *
def build(g):
    e=g.e;D=g.shape
    teal=g.fabric(860,1040,1020,1110,size=56);blue=g.fabric(1540,700,1640,880,size=64);indigo=g.fabric(1330,1290,1520,1390,size=60);brown=g.fabric(1870,1700,2020,1800,size=80);tan=g.fabric(60,1640,130,1720,size=40);gold=g.fabric(630,775,745,835,size=44);violet=g.fabric(1040,560,1190,700,size=22);sky=g.fabric(955,535,1025,570,size=24);wrap=g.fabric(1215,815,1400,868,size=30).dyed((226,217,212))
    tink=(12,38,50);gink=(84,60,36);bink=(52,34,30);wink=(132,118,116)
    pc=e.pieces(D);e.cover(D,np.flatnonzero(np.isin(pc,[3,7])));g.bare(.16,1.055)
    # the upper row of fur stays; the lower one, the ring and the tassel behind would lie in every saddle. The belt shows under it
    q=e.sh[D];P=q['P0']
    def close(P):   # as a whole: the tufts keep their relief, only the ground they stand on comes closer
        b=np.clip((1.12-P[:,1])/.10,0,1);b=b*b*(3-2*b);o=P.copy();k=np.flatnonzero(P[:,2]<-.06);T=cKDTree(P[k]*[1,1,.3]);n=[P[k][i,2].mean() for i in T.query_ball_point(P[k]*[1,1,.3],.035)];e_=np.minimum(np.array(n),-.12);o[k,2]+=(-e_-.12)*.80*b[k];return o
    for i_ in(1,5,36):v=np.flatnonzero(pc==i_);q['P'][v]=close(P[v]);q['done'][v]=True
    q['same']=np.flatnonzero(pc==1)
    v=np.flatnonzero(np.isin(pc,[5,36]));q['P'][v,2]+=.034*np.clip((P[v,1]-.955)/.02,0,1)*np.clip((-P[v,2]-.05)/.05,0,1)   # belt and waistband stay under the fur
    v=np.flatnonzero((pc==1)&(P[:,2]<-.02));y=q['P'][v,1];q['P'][v,1]=np.where(y<1.005,1.005-(1.005-y)*.45,y)   # no lock of fur hangs down behind the hip
    orn=[i for i in range(1,pc.max()+1) if P[pc==i][:,2].mean()<-.14 and P[pc==i][:,1].max()<1.0 and P[pc==i][:,1].min()>.68];e.cover(D,np.flatnonzero(np.isin(pc,[0]+orn)));v=np.flatnonzero(np.isin(pc,[1,36]));s_=.45*np.clip((P[v,1]-1.03)/.10,0,1);g.hang(D,v,{'Jnt_C_Hip':1-s_,'Jnt_C_Spine1':s_})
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
    # chaps on the outside of the thigh
    chap=Polygon([(-.085,1.0),(.085,1.0),(.098,.86),(.084,.73),(.050,.668),(0,.645),(-.050,.668),(-.084,.73),(-.098,.86)])
    def dchap(c):
        o=c.outline;r=o.difference(o.buffer(-.012));m=c.shape(r);c.put(m,brown.dyed(k=.72),up=1.);c.ink(m,1.1,bink)
        L=np.array(o.buffer(-.0062).exterior.coords);s_=LineString(L);n=int(s_.length/.011)
        for i in range(n):a,b=[np.array(s_.interpolate((i+t)/n,normalized=True).coords[0]) for t in(.15,.65)];c.tint(c.line([a,b],1.5)*.9,(205,178,140))
        z=[(-.066+.011*i,.700 if i%2 else .684) for i in range(13)]
        for dy in(0,.016):c.groove(c.line(np.array(z)+[0,dy],1.5),.7,bink)
    ch=g.panel('chap',chap,dchap,at=92,lift=.003,thick=.003,fabric=tan.dyed(k=.50));ch.c0=(128,60,0,255);g.inside(p,ch,gap=.002)
    # a pelt over the top of each thigh, of the same fur
    rs=np.random.RandomState(4);n_=8;x=np.linspace(-.112,.112,n_*2+1);hem=[]
    for i,xx in enumerate(x):hem.append((xx+(rs.uniform(-.003,.003) if 0<i<2*n_ else 0),(.905-.030*np.cos(xx/.112*1.3) if xx<-.05 else .882)+(rs.uniform(.008,.014) if i%2==0 else -rs.uniform(.010,.024))*(.62 if xx<-.05 else .45)))
    pelt=Polygon([(-.112,.962),(-.070,.968),(-.045,1.02),(.050,1.02),(.082,.990),(.112,.972)]+hem[::-1]);fur=g.cut(1070,1800,1630,1962)
    def dfur(c):
        c.stamp(fur,[(-.113,1.03),(.113,1.03),(.113,.865),(-.113,.865)],mu=brown.mu,relief=1.6)
        for k in range(34):   # tufts, drawn as on the row above
            a=rs.uniform(-.105,.105);yv=rs.uniform(.90,.985);w=rs.uniform(.005,.009);l=[(a-w,yv+rs.uniform(.004,.010)),(a+rs.uniform(-.002,.002),yv-.006),(a+w,yv+rs.uniform(.004,.010))];c.groove(c.line(l,.8),.5,(78,58,49))
        o=c.outline;c.ink(c.shape(o.buffer(-.0012)),1.,(66,48,40));c.shade(np.broadcast_to(np.clip(1-np.linspace(0,1,c.h)[:,None]*1.6,0,1)*.55,(c.h,c.w)))
    x=g.panel('pelt',pelt,dfur,at=66,lift=.024,thick=.007,fabric=brown,smooth_=1.2,flare=lambda x,y:-.004*np.clip((.93-y)/.04,0,1));x.c0=(128,85,0,255);g.inside(p,x,gap=.003)
    # a strap of his dark leather over the ends of the strips, with gold studs
    bd=Polygon([(-.066,.893),(.060,.893),(.066,.879),(.060,.865),(-.066,.865),(-.076,.879)])
    def dband(c):
        o=c.outline;c.ink(c.shape(o.buffer(-.0022)),1.1,(14,12,30));c.hgt+=gaussian_filter(c.shape(o.difference(o.buffer(-.004))),1.)*c.mm(1.)
        for x in(-.056,-.028,0,.028,.054):m=c.shape(Point(x,.879).buffer(.0062));c.put(m,gold,up=2.2);c.ink(m,1.,gink)
    x=g.panel('band',bd,dband,at=92,lift=.029,thick=.004,fabric=indigo,smooth_=1.2,flare=lambda x,y:-.0075*np.clip((np.abs(x+.005)-.050)/.018,0,1)+.002);x.c0=(128,170,0,255)
    # his woven strips: violet and sky cloth, zigzag, braid of straw, gold ring
    W1,W2=g.cut(1032,535,1088,862),g.cut(958,535,1026,745);straw=g.cut(874,537,942,579)
    def strip(w,y0,y1):
        def f(c):
            c.stamp(W1,[(-w,y0),(w,y0),(w,y1+.115),(-w,y1+.115)],mu=violet.mu);c.stamp(W2,[(-w,y1+.115),(w,y1+.115),(w,y1+.032),(-w,y1+.032)],mu=violet.mu);c.stamp(straw,[(-w,y1+.032),(w,y1+.032),(w,y1-.001),(-w,y1-.001)],mu=brown.mu)
            for yv in(y1+.115,y1+.032):c.groove(c.line([(-w,yv),(w,yv)],1.2),.6,(30,22,60))
            o=c.outline;m=c.shape(o.difference(o.buffer(-.0022)));c.shade(m*.8)
        return f
    ring=[i for i in range(pc.max()+1) if 0]
    for i,(at,y1) in enumerate(((60,.765),(92,.735),(124,.765))):
        w=.0185;q=g.panel('strip%d'%i,Polygon([(-w,.950),(w,.950),(w,y1),(-w,y1)]),strip(w,.950,y1),at=at,lift=.0130,thick=.0035,fabric=violet,smooth_=1.);g.inside(ch,q,gap=.0025);q.c0=(128,120+10*i,0,255)
        # the gold ring of his belt at its end
        o=e.sh[D]['P0'];v=np.flatnonzero(pc==29);v=np.intersect1d(v,e.faces(D,0));c0=(o[v].min(0)+o[v].max(0))/2
        U,S_,Vt=np.linalg.svd(o[v]-o[v].mean(0),full_matrices=False);n=Vt[2]*np.sign(Vt[2][2] or 1);up=np.array([0,1.,0])-n*n[1];up/=np.linalg.norm(up);x=np.cross(up,n);M=np.stack([x,up,n],1);h=np.ptp((o[v]-c0)@up)
        def mv(P,sd,at=at,y1=y1):
            q0,R=g.frame(sd,y1-.026,at,.013);d=(P-c0)@M*(.066/h);return q0+d@R.T
        r=g.own(D,[29],mv,W=lambda P,sd,at=at,y1=y1:{b:np.full(len(P),x[0]) for b,x in g.weights(g.point(np.array([sd]),np.array([y1-.02]),np.array([float(at)]),g.under(np.array([y1-.02]),np.array([float(at)])))).items()},sides=(1,-1),name='ring%d'%i);r.c0=(128,200,0,255)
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
