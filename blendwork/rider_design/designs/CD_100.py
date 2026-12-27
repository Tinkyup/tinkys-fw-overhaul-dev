"""Cleobulus: navy riding breeches cut like her bodice, laced up the outside with her magenta ribbons; ivory leather knee plates with her lotus, feathers below them as on her sleeves, ivory greaves wound with ribbon;
her own belt, draped sash and pendants stay, with short draped petals in place of the train"""
from kit import *
from shapely.geometry import box
def build(g):
    e=g.e;D=g.shape
    navy=g.fabric(1260,1560,1600,1900,size=130);mag=g.fabric(130,1330,600,1700,size=90);ivory=g.fabric(860,690,1030,850,size=44);deep=mag.dyed(k=.62);pink=mag.dyed((226,128,232),mu=(0,90,255,255))
    nink=(22,22,44);mink=(92,30,92);iink=(112,86,60)
    g.crop(D,[1],1.0);pc=e.pieces(D);e.cover(D,np.flatnonzero((pc==1)&(e.sh[D]['P0'][:,1]<1.03)&(np.abs(e.sh[D]['P0'][:,0])>.06)));e.cover(D,np.flatnonzero(np.isin(pc,[0,44,45,60,61,74,75])));g.bare(.20,1.04)
    g.pommel(D,[20],.955,tilt=24);g.cape(D,21,.93,top=1.04);g.ready(D,[18,19,26,27]);q=e.sh[D];v=np.flatnonzero(np.isin(pc,[18,19]));z=q['P'][v,2];q['P'][v,2]=np.where(z<-.12,-.12+(z+.12)*.55,z);q['done'][v]=True   # the front panel lies on the pommel, the drape behind ends above the saddle
    loops=g.cut(1360,1958,1870,2022,key=navy.col,tol=38,soft=24)
    def ribbon(c,pts,mm=9,f=mag):m=c.line(pts,mm);c.put(m,f,up=1.3,ao=.6,aomm=3);c.ink(m,1.1,mink)
    def draw(c):
        c.shade(np.clip(-c.fold[1],0,1)*.4+np.clip(np.abs(c.fold[0])-.1,0,1)*.3)
        # seams of the bodice, carried on down the thigh
        for a0,a1 in((-25,8),(200,172)):
            y=np.linspace(1.,.50,30);t=(1-y)/.5;c.groove(c.line(np.c_[a0+(a1-a0)*np.sin(t*np.pi/2),y],1.1),.7,nink)
        for a0,a1 in((28,38),(150,142)):   # piped with her ribbon, a stone at every hand's width
            y=np.linspace(.945,.612,30);t=(1-y)/.5;L=np.c_[a0+(a1-a0)*np.sin(t*np.pi/2),y];m=c.line(L,4.5);c.put(m,mag,up=1.4,ao=.5,aomm=3);c.ink(m,1.,mink)
            for i in range(9,29,5):x,yy=L[i];m=c.poly([(x-4.4,yy),(x,yy+.0105),(x+4.4,yy),(x,yy-.0105)]);c.put(m,pink,up=1.8);c.ink(m,1.,mink)
        # the laced side: a darker inset, bound in ivory, her ribbons crossing over it
        w=lambda y:15+9*np.sin(np.clip((y-.56)/.36,0,1)*np.pi);y=np.linspace(.92,.618,40);L,R=np.c_[90-w(y),y],np.c_[90+w(y),y];ins=np.r_[L,R[::-1]];m=c.poly(ins);c.put(m,navy.dyed(k=.55),up=-1.);
        for q in(L,R):b=c.line(q,7);c.put(b,ivory,up=1.4,ao=.5,aomm=3);c.ink(b,1.1,iink)
        ys=np.linspace(.900,.628,7)
        for i in range(len(ys)-1):
            for s_ in(1,-1):ribbon(c,[(90-s_*(w(ys[i])+1),ys[i]),(90+s_*(w(ys[i+1])+1),ys[i+1])],8)
        for yv in ys:
            for s_ in(1,-1):m=c.dots([(90+s_*(w(yv)+1),yv)],3.4);c.put(m,pink,up=1.);c.ink(m,.9,mink)
        # her hem's border above the knee
        for i in range(3):c.stamp(loops,[(-90+120*i,.606),(30+120*i,.606),(30+120*i,.548),(-90+120*i,.548)],mu=mag.mu)
        for yv in(.608,.545):b=c.line([(-120,yv),(300,yv)],3);c.put(b,mag)
    p=g.trousers('CD_034',3,1.065,.45,draw,fabric=navy,folds=.35,ease=lambda y,a,o:np.clip(o,.004,.012));p.c0=(128,28,0,255);g.tuck(p,1.0,.002)
    # greaves
    def shaft(c):
        for a in(0,180):c.groove(c.line([(a,.52),(a,.20)],1.),.7,iink)
        for y0,y1 in((.470,.405),(.405,.340),(.340,.275),(.275,.215)):
            for s_ in(1,-1):
                x=np.linspace(-215,215,80);ribbon(c,np.c_[90+x,(y0+y1)/2+s_*(y1-y0)/2*np.cos(np.radians(x))],8)
        for yv,h in((.505,14),(.212,12)):m=c.line([(-120,yv),(300,yv)],h);c.put(m,ivory.dyed(k=1.06),up=1.8,ao=.5,aomm=3);c.ink(m,1.2,iink)
    q=g.trousers('CD_005x',0,.515,.195,shaft,fabric=ivory,folds=0.,ease=lambda y,a,o:np.full(len(y),.0085),res=(900,700));q.name='greave';q.c0=(128,60,0,255);g.inside(p,q,gap=.003);
    lotus=g.cut(606,786,848,936,key=(189,189,189),tol=24,soft=20,only=(ivory.col,55))
    def edge(c,mm=1.3,w=.004,col=iink):o=c.outline;m=c.shape(o.difference(o.buffer(-w,join_style=2)));c.hgt+=gaussian_filter(m,1.)*c.mm(1.2);c.ink(c.shape(o.buffer(-w,join_style=2)),mm,col)
    # knee: plates like those on her shoulders
    t=np.linspace(0,1,14);half=np.c_[.060*np.sin(np.pi*t)**.8*(1-.25*t),.640-.175*t];kn=np.r_[half,(half*[-1,1])[::-1][1:-1]]
    def dknee(c):
        edge(c);c.stamp(lotus,[(-.052,.603),(.052,.603),(.052,.531),(-.052,.531)],mu=ivory.mu,relief=1.6,k=1.08);d=Polygon([(0,.632),(.011,.614),(0,.596),(-.011,.614)]);m=c.shape(d);c.put(m,pink,up=1.5);c.ink(m,1.2,mink)
        for k in(.75,.5):c.groove(c.line(np.r_[half[6:-1]*[k,1]+[0,.012*(1-k)],[[0,.468+.02*(1-k)]]],.9),.5,iink);c.groove(c.line(np.r_[half[6:-1]*[-k,1]+[0,.012*(1-k)],[[0,.468+.02*(1-k)]]],.9),.5,iink)
    kq=g.panel('knee',Polygon(kn),dknee,at=2,lift=.007,thick=.005,dome=.008,flare=lambda x,y:.019*np.clip((.585-y)/.035,0,1)-.006*np.clip((y-.600)/.025,0,1),fabric=ivory,bone={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45});kq.c0=(128,160,0,255)
    # feathers of her sleeves, laid round the calf
    A=e.named('PartsA')[0];q=e.sh[A];pa=e.pieces(A);f0=np.unique(e.faces(A,0));S1,S2=e.X['Jnt_L_Arm1'],e.X['Jnt_L_Arm2'];ax=(S2-S1)/np.linalg.norm(S2-S1);left=[i for i in(2,3) if q['P0'][f0[pa[f0]==i],0].mean()>0][0]
    v=f0[pa[f0]==left];o=q['P0'][v];h=(o-S1)@ax;u=np.cross(ax,[0,0,1]);u/=np.linalg.norm(u);w=np.cross(ax,u);h0,h1=h.min(),h.max();c_=o-S1-np.outer(h,ax);rr=np.hypot(c_@u,c_@w);r0=np.percentile(rr[h<h0+.03],50);print('feather ring',h0,h1,r0,rr.max())
    def fea(P,sd):
        d=P-S1;hh=d@ax;k=d-np.outer(hh,ax);r=np.hypot(k@u,k@w);a=np.degrees(np.arctan2(k@u,k@w))%360;y=.528-(hh-h0)/(h1-h0)*.170;out=np.maximum(r-r0,0)*(.55-.35*np.cos(np.radians(a-270)).clip(0,1));return g.point(sd,y,a,skin(g.kind,y,a)+np.where(y>.5,.0105,.0105+.0045*np.clip((.5-y)/.02,0,1))+out*np.clip((.502-y)/.03,0,1))
    fe=g.own('PartsA',[left],fea,W=lambda P,sd:{'Jnt_%s_Leg2'%'LR'[sd<0]:np.ones(len(P))},sides=(1,-1),name='feather');fe.c0=(128,120,0,255)
    def fea2(P,sd):   # a second, longer row under the first
        d=P-S1;hh=d@ax;k=d-np.outer(hh,ax);r=np.hypot(k@u,k@w);a=(np.degrees(np.arctan2(k@u,k@w))+23)%360;y=.522-(hh-h0)/(h1-h0)*.215;out=np.maximum(r-r0,0)*.30;return g.point(sd,y,a,skin(g.kind,y,a)+.0098+out*np.clip((.502-y)/.03,0,1))
    fe=g.own('PartsA',[left],fea2,W=lambda P,sd:{'Jnt_%s_Leg2'%'LR'[sd<0]:np.ones(len(P))},sides=(1,-1),name='feather2');fe.c0=(128,105,0,255)
    def cuff(c):
        z=[(-120+15*i,.507 if i%2 else .533) for i in range(29)];c.groove(c.line(z,1.1),.6,iink)
        for a in range(-90,271,45):o=[(a-7,.520),(a,.529),(a+7,.520),(a,.511)];m=c.poly(o);c.put(m,pink,up=1.);c.ink(m,1.,mink)
        for yv in(.539,.501):m=c.line([(-120,yv),(300,yv)],4);c.put(m,ivory.dyed(k=1.08),up=1.4);c.ink(m,1.,iink)
    q=g.trousers('CD_005x',0,.545,.495,cuff,fabric=ivory,folds=0.,res=(900,100),ease=lambda y,a,o:.021-.012*np.clip((y-.532)/.013,0,1)-.003*np.clip((.503-y)/.008,0,1));q.name='cuff';g.bind(q,{'Jnt_S_Leg2':1.});q.c0=(128,90,0,255)
    # short petals of her train at the hips
    def petal(c):
        o=c.outline;x=np.linspace(-1,1,c.w)[None];c.shade(np.broadcast_to(.35*np.clip(np.sin(x*9+np.linspace(0,1.2,c.h)[:,None]),0,1)+.4*np.clip(1-np.linspace(0,1,c.h)[:,None]*3,0,1),(c.h,c.w)));c.hgt+=np.broadcast_to(np.sin(x*9+np.linspace(0,1.2,c.h)[:,None])*c.mm(2.2),(c.h,c.w)).astype(np.float32)
        z=o.buffer(-.012,join_style=1);m=c.shape(z.difference(z.buffer(-.008,join_style=1)));c.put(m,navy);c.ink(m,1.,nink)
    def pet(w,y0,y1,s=.35):t=np.linspace(0,1,16);a=np.c_[w*np.sqrt(1-t**2.2)*(1-s*t)+.002,y0+(y1-y0)*t];return Polygon(np.r_[a,(a*[-1,1])[::-1]])
    for i,(at,w,y1) in enumerate(((112,.085,.740),(72,.060,.770))):
        z=g.panel('petal%d'%i,pet(w,.985,y1),petal,at=at,lift=.006+.004*i,thick=.003,fabric=mag,belt=.94,tuck=.004*(1-min(i,1)));z.c0=(128,190+20*i,0,255);g.inside(p,z,gap=.002)
