"""CD_101: his own white robe with the tan triangles, the black pleated one with its folded gold edge and the plum sashes before and behind, only shorter, the waist as on foot; full cream trousers tucked into his grey stockings; the red arm scarf hangs less low"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;
    wh=g.fabric(640,1040,720,1260,size=90);tri=g.cut(28,1378,232,1446);gold=g.fabric(420,780,760,840,size=40);bl=g.fabric(1240,1200,1360,1500,size=90);gr=bl.dyed((74,72,78));pl=g.fabric(1630,700,1720,1100,size=60)
    a.pants('regular',wh,top=1.14,hem=.37,flare=.013,decos=[a.frieze(tri,.600,.540,n=4,r=.090),a.ring(.612,8,bl),a.ring(.528,8,bl),a.ring(.612,2.4,gold),a.ring(.528,2.4,gold),a.stripe(90,26,bl,y0=1.05,y1=.612,edge=(3.4,gold)),a.seam(270,ink=(150,140,130))])
    n=g.e.named('PartsA')[0];q=g.e.sh[n];y=q['P0'][:,1];q['P'][:,1]=np.where(y<1.12,1.12-(1.12-y)*.55,q['P'][:,1]);q['done'][:]=True   # the scarf's loops end above the knee
    # the robe made anew for the saddle (gathered up, white and black came out in rags): white with the tan triangles before, the black pleated one with its grey and gold edge falling open over it
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[2,3,4]));q['drop'][v]=9;q['done'][v]=True;g.loose=[*getattr(g,'loose',[]),(D,11),(D,19)]
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;wi=(170,164,156);ink=(12,11,10);grey=bl.dyed((74,72,78))
    ed=lambda y:16+30*np.clip((1.05-y)/(1.05-lo),0,1)**1.3
    def draw(c):
        ys=np.linspace(1.12,lo-.03,40);m=c.poly(np.r_[np.c_[np.full(40,-9.),ys],np.c_[ed(ys),ys][::-1]]);c.put(m,wh,ao=0)
        for x_ in (12,26):c.groove(c.line([(x_*.7,1.0),(x_,lo+.055)],1.4),.5,wi)
        for k in range(-1,3):c.stamp(tri,[(k*24.,lo+.052),(k*24.+24,lo+.052),(k*24.+24,lo+.016),(k*24.,lo+.016)],relief=.3)
        m=c.poly(np.r_[np.c_[ed(ys),ys],[(196,lo-.03),(196,1.12)]]);c.put(m,bl,up=1.8,ao=.6,aomm=7)
        for x_ in (40,54,68,82,97,112,128,144,160,174):c.groove(c.line([(x_*.86+8,1.04),(x_,lo+.034)],1.6),.9,ink)
        l=np.r_[np.c_[ed(ys)+3.2,ys][ys>lo+.012],[(190,lo+.012)]];b=c.line(l,17)*m;c.put(b,grey,up=.3);c.ink(c.line(l,1.6),1.2,(196,164,112));c.ink(m,1.4,ink)
    a.skirt(bl,H,f_,b_,on=[],top=1.10,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    a.drop([40,41])   # two small ends beside the clasp: crushed on the raised thigh
    g.last=[*getattr(g,"last",[]),lambda:a.lap([30],y0=.98,k=.08,tilt=.25,out=.034,narrow=0,back=True)]
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==30)&(P[:,1]<.975)))   # the saddle cut through the end of the sash behind in the blow
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([11,19],out=.014),a.lap([25],y0=1.0,k=0.36,tilt=0.42,out=0.032,narrow=.1),a.lap([20],y0=0.99,k=0.49,tilt=0.40,out=0.038,narrow=.1),)]   # front panels whole over the lap
