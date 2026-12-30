"""CD_108: his own cream skirt, the violet tabard with its golden flower and the pelt with its golden tail, only shorter, the waist as on foot; cream trousers with the violet border and the gold cords of his cape at the knee, in his own strapped boots"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();s=[i for i in range(pc.max()+1) if (pc==i).any() and .59<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.66];a.ready({D:[1]+s});a.drop([1]+s);
    cr=g.fabric(760,1640,900,1900,size=120);vi=g.fabric(1380,1500,1600,1900,size=110);cord=g.cut(1700,1925,2020,2015,key=(62,52,74),tol=44,soft=20);gold=g.fabric(900,1280,1000,1330,size=40)
    def loops(c):
        n=5
        for i in range(-1,n+1):
            x=-90+72*i;m=c.line([(x-26,.60),(x-20,.655),(x-6,.685),(x-10,.735)],3.6);k=c.line([(x+26,.60),(x+20,.655),(x+6,.685),(x+10,.735)],3.6)
            for z in(m,k):c.put(z,gold,up=1.2,ao=.4,aomm=3);c.ink(z,1.,dark(gold))
            for s in(-10,10):t=np.linspace(0,2*np.pi,20);z=c.line(np.c_[x+s+4.5*np.cos(t),.742+.0068*np.sin(t)],3.,True);c.put(z,gold,up=1.2);c.ink(z,1.,dark(gold))
    p=a.pants('regular',cr,hem=.425,decos=[a.field([(-125,.775),(305,.775),(305,.595),(-125,.595)],vi,edge=(3.4,gold)),loops,a.seam(270,ink=(130,122,110))],under=[8,9,12,13])
    g.outside(p,D,[12,13],.40,.52)
    F=[n for n in g.e.sh if n.endswith('Mat_Far') and 'hadow' not in n and 'Dress' in n][0]
    Q0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((pc==0)&(np.abs(Q0[:,0])<np.where(Q0[:,1]>.80,.160,.105))&(Q0[:,2]>.0)&(Q0[:,1]<1.10)))   # the tunic behind the apron: nobody sees it, and in the lap it bulged through
    P0_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P0_[:,1]<1.05)&(g.e.on(D,'Arm|Hand')<.2)));H,f_,b_,w_=a.short(.66,.08,.15,.14);lo=H   # the tunic cut short had a torn edge beside the apron (critics, 2026-12-30): made new
    def draw(c):
        k=c.line([(-9,lo+.012),(196,lo+.012)],2);c.put(k,gold,up=.4);c.ink(k,.8,dark(gold))
        for t in(14,34,54,74,94,114,134,156):c.groove(c.line([(t,1.08),(t+1.5,lo+.02)],1.7),.7,(150,142,130))
    a.skirt(cr,H,f_,b_,on=[],top=1.10,flare=w_,lift=.003,ppm=560,decos=[draw]);g.untangle=True
    def apron():   # the dark apron with its gold ornament, whole, about half as long, forward over the lap as one piece with the hip: laid on the tunic it crumpled into a shelf
        q=g.e.sh[D];v=np.flatnonzero(a.pc()==4);X=q['P0'][v].astype(float);d=(1.0-X[:,1]).clip(0);X[:,1]+=.48*d;X[:,0]*=1-.08*np.clip(d/.45,0,1);X[:,2]+=.30*.52*d+.036*np.clip(d/.06,0,1)-.012*np.clip((d-.12)/.16,0,1);q['P'][v]=X;t=np.clip(d/.05,0,1);g.e.weigh(D,v,{'Jnt_C_Hip':np.ones(len(v))});q['done'][v]=True
        w=np.flatnonzero(np.isin(a.pc(),[6])&(q['P0'][:,2]>.05)&(q['P0'][:,1]<1.02));q['P'][w,2]+=.045*np.clip((1.02-q['P0'][w,1])/.04,0,1);q['done'][w]=True   # the golden points of the belt lie over it, as on foot
    g.last=[*getattr(g,'last',[]),apron]
    Pf=g.e.sh[F]['P0'];g.e.cover(F,np.flatnonzero((a.pc(F)==0)&(Pf[:,2]<0)&(Pf[:,1]<np.interp(np.abs(Pf[:,0]),[.10,.19],[.955,.79]))))   # only the upper rows of its feathers, in their own shape: pressed together to the length there is room for it became a crumpled band that stood off the hips
    g.last=[*getattr(g,'last',[]),lambda:a.lap([0],sh=F,y0=1.03,k=.55,tilt=.04,out=.024,narrow=.1,back=True)]   # the feathered tail whole behind
    g.last=[*getattr(g,'last',[]),lambda:a.lap([],y0=1.03,k=0.055,tilt=.04,out=.028,narrow=0,back=True,on=[([i],.7) for i in [138,139,140,141,142,143,144,146]])]   # its scales on it
    def flat():   # the tail lies closer: the high back of the Ornius saddle came through it
        q=g.e.sh[F];v=np.flatnonzero((a.pc(F)==0)&(q['P0'][:,2]<0)&(q['P0'][:,1]<1.06)&(q['P0'][:,1]>.3));X=q['P'];y=X[v,1];b=np.linspace(y.min(),y.max(),12);z=np.array([np.percentile(X[v,2][np.abs(y-t)<.035],92) for t in b]);f=lambda Y,Z:np.interp(Y,b,z)+(Z-np.interp(Y,b,z))*0.4;X[v,2]=np.where(X[v,2]<np.interp(y,b,z),f(y,X[v,2]),X[v,2])
        z_=X[v,2];X[v,2]=np.where(z_<-.155,-.155+(z_+.155)*.34,z_);q['done'][v]=True   # flat on the back: in the gallop the high back of the saddle came through it
        r=g.e.sh[D];Y=r['P']
        for i in [138,139,140,141,142,143,144,146]:
            w=np.flatnonzero(a.pc()==i)
            if len(w):c=Y[w].mean(0);Y[w,2]+=f(c[1],c[2])-c[2]-.006;c[1]<1.01 and g.e.cover(D,w)
    g.last=[*getattr(g,'last',[]),flat]
    def middle():   # in the gallop the back of the saddle came through the middle of the feathers: there they end above it, for good (a cover alone was laid open again)
        q=g.e.sh[F];p=q['P0'];w=np.flatnonzero((a.pc(F)==0)&(p[:,2]<0)&(p[:,1]>.3)&(p[:,1]<np.interp(np.abs(p[:,0]),[.08,.17],[.965,.80])));q['drop'][w]=9;q['done'][w]=True
    g.last=[*g.last,middle]
    g.ironed={}   # one line from the belt over the lap
    g.last=[*g.last,lambda:g.e.cover(D,np.flatnonzero((a.pc()==7)&(g.e.sh[D]['P0'][:,1]<1.09)))]   # the lower points of the golden plate sank into the apron
    def clasp():   # the golden plate and its scales lie before the apron
        q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[6,7,39,41,42,44])&(q['P0'][:,2]>.05)&(q['P0'][:,1]<1.2));q['P'][v,2]+=.020*np.clip((1.2-q['P0'][v,1])/.06,0,1);q['done'][v]=True
    g.last.append(clasp)
