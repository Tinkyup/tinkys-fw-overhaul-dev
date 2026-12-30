"""CD_129: plum breeches with his gold lozenge braid down the side and the white band of gold rings from his robe's hem at the knee; his own robe with its bands, tassels and the violet strip before, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(pc.max()+1) if (pc==i).any() and .06<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.20 and np.hypot(P[pc==i][:,0],P[pc==i][:,2]).max()>.19];t=[i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20] if len(t)<9 else sorted(set(t)|{i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20});g.crop(g.e.named('PartsA')[0],[0,1],.93);a.ready({D:[0,12]+t});a.drop(t);
    pl=g.fabric(660,820,820,980,size=100);gold=g.fabric(580,1190,900,1224,size=30);br=g.cut(132,90,234,1010);rg=g.cut(596,60,1158,146)
    side=lambda c:c.stamp(br,[(82,1.0),(100,1.0),(103,.60),(79,.60)])
    p=a.pants('regular' if not a.F else 'tight',pl,hem=.31 if not a.F else .27,decos=[side,a.frieze(rg,.585,.515,n=1,r=.080),a.ring(.590,5,gold),a.ring(.510,5,gold),a.field([(-125,.344),(305,.344),(305,.29),(-125,.29)],gold,up=2.),a.ring(.327,3,pl),a.seam(270)])
    P0_=g.e.sh[D]['P0'];on_=g.e.on(D,'Arm|Hand|Elbow|Finger')<.2;g.e.cover(D,np.flatnonzero((pc==0)&(P0_[:,1]<1.075)&on_&(np.hypot(P0_[:,0],P0_[:,2])<.34)));g.e.cover(D,np.flatnonzero((pc==12)&(P0_[:,1]<1.06)));H,f_,b_,w_=a.short(.68,.07,.13,.12);lo=H   # robe and tabard cut short broke into pieces over the lap (critics, 2026-12-30): made new, plum over a white front with the golden borders, the violet tabard on it
    wt=g.fabric(1700,300,1900,500,size=60).dyed((232,230,238)) if 0 else pl.dyed((228,226,236));vi=pl.dyed((74,52,140))
    def draw(c):
        m=c.poly([(-30,1.12),(30,1.12),(44,lo-.03),(-44,lo-.03)]);c.put(m,wt,up=-.3,ao=.5,aomm=5)
        for l,mm in(([(30,1.12),(44,lo-.03)],17),([(-9,lo+.014),(196,lo+.014)],15)):k=c.line(l,mm);c.put(k,gold,up=.9,ao=.4,aomm=3);c.ink(k,1.1,dark(gold))
        for t in(62,84,108,132,156):c.groove(c.line([(t,1.04),(t+1.5,lo+.03)],1.6),.7,dark(pl,.55))
    a.skirt(pl,H,f_,b_,on=[],top=1.09,flare=w_,lift=.004,ppm=560,decos=[draw]);g.untangle=True
    def tabard(c):
        for w,y,f in((13.,.835,gold),(10.6,.850,vi)):m=c.poly([(-w,1.12),(w,1.12),(w,y+.030),(0,y),(-w,y+.030)]);c.put(m,f,up=.6);c.ink(m,1.,dark(gold))
        for s_ in(1,-1):k=c.line([(s_*5,1.12),(s_*5,.965),(0,.940)],4);c.put(k,gold,up=.5);c.ink(k,.8,dark(gold))
        t=np.linspace(0,2*np.pi,25);k=c.line(np.c_[4.4*np.cos(t),.900+.0145*np.sin(t)],4.5);c.put(k,gold,up=.6);c.ink(k,.9,dark(gold))
    a.gown(vi,top=1.09,hem=lambda x:.838+.0023*np.asarray(x,float),folds=(),out=.99,lift=.012,span=(0.,13.2),droop=.4,decos=[tabard],name='skirt3')
    n_=g.e.named('PartsA')[0]
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([11,*range(23,33)],out=.006),a.asis([0,1],sh=n_,y=.94))]   # the medallions and the golden sash keep the game's own shape: pushed out place by place they were bent and looked torn
    g.nounder=True   # the skirt cracked behind along the edge of the layer under it
