"""CD_126: his dark leather skirt with its silver line short and whole all round over the lilac flounce, the tabard's flames before and behind down to the ribbed red end; trousers of his paint-spattered lilac cloth with the dark red flames of his tabard at the side and a red bound hem, over his own dark boots"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,3,4]});a.drop([3])
    li=g.fabric(200,560,1100,700,size=240);red=g.fabric(1010,1290,1130,1330,size=40);fl=g.cut(1008,980,1122,1262,only=((66,36,48),70));bk=g.fabric(150,150,700,330,size=200);sil=g.fabric(760,1830,820,1880,size=30)
    p=a.pants('regular',li,hem=.60,decos=[a.ring(.677,24,red),a.ring(.690,3,sil),a.emblem(fl,60,.735,.115,r=.095),a.emblem(fl,180,.735,.115,r=.095),a.seam(270,ink=(60,52,84))],under=[5,6]);g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[5,6])&(g.e.sh[D]['P0'][:,1]>.607)));g.outside(p,D,[5,6],.56,.74)
    br=[7,*range(16,23),*range(31,38)];q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),br));c=np.array([.09,0,0]);d=q['P0'][v]-c;t=np.radians(48);q['P'][v]=np.c_[d[:,0]*np.cos(t)+d[:,2]*np.sin(t)+c[0]-.045,d[:,1]-.103,-d[:,0]*np.sin(t)+d[:,2]*np.cos(t)-.01];m_=q['P'][v].mean(0)+[0,.03,0];q['P'][v]=m_+(q['P'][v]-m_)*.80;g.hang(D,v,{'Jnt_L_Leg1Twist':np.ones(len(v))});b_=q['P'][v].min(0)*[0,1,0]+q['P'][v].mean(0)*[1,0,1];b_[1]+=.02;q['P'][v]=b_+(q['P'][v]-b_)*.74;q['done'][v]=True   # his brushes in their roll, strapped to the thigh
    pass   # the red band round the thigh is painted (decos): as a strap its ends hung down between the legs
    q=g.e.sh[D];nm=np.array([str(x) for x in q['bone']]);k=(q['W']*np.array(['__Ep_' in x or '__Bp_' in x for x in nm])[q['I']]).sum(1);v=np.flatnonzero((a.pc()==0)&(k>.02));lo=np.clip((1.0-q['P'][v,1])/.14,0,1)*.5*(q['P'][v,2]>-.05);l=np.clip(.5+q['P'][v,0]/.12,0,1)
    g.hang(D,v,{'Jnt_C_Hip':1-lo,'Jnt_L_Leg1Twist':lo*l,'Jnt_R_Leg1Twist':lo*(1-l)})   # the robe is a hand long below the belt now: hip and thighs carry it, its own cloth joints threw the corners about
    P=q['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.075)&(np.abs(P[:,0])<.42)));H=.775;lie=[12,14,15,23,26,28,30];g.loose=[*getattr(g,'loose',[]),('_Dress__Mat_Dress',12),*[('_Dress__Mat_Dress',i) for i in br]];g.hard=[(D,14),(D,15)];ink=(34,28,26);tf=g.cut(1000,1010,1130,1262);rd=g.fabric(1000,1285,1130,1330,size=40);pts=lambda o:[(-20,H+.050+o),(0,H+.050+o),(45,H+.095+o),(90,H+.095+o),(135,H+.095+o),(180,H+.050+o),(200,H+.050+o)]
    def skirt(c):
        z=pts(0);m=c.poly([(-20,1.2)]+z+[(200,1.2)]);c.put(m,bk,up=.8);c.ink(m,1.1,ink);c.put(c.line(pts(.030),3.),sil,up=.6);c.groove(c.line([(-20,H+.008),(200,H+.008)],1.1),.6,(60,52,84))
    a.skirt(li,H,top=1.10,front=.06,back=.13,flare=.17,lift=.003,on=[],over=lie,pleats=14,depth=.003,decos=[skirt])
    def panel(x0,lo):
        def d(c):
            a.emblem(tf,x0,lo+.105,.125,r=.17)(c)
            for s_ in(-1,1):m=c.line([(x0+s_*13.2,1.2),(x0+s_*13.2,lo-.02)],7);c.put(m,rd,up=.7);c.ink(m,1.,(40,14,18))
            m=c.poly([(x0-15,lo+.034),(x0+15,lo+.034),(x0+15,lo-.04),(x0-15,lo-.04)]);c.put(m,rd,up=.7);c.ink(m,1.1,(40,14,18))
            for x in np.arange(x0-13.4,x0+14,1.8):c.groove(c.line([(x,lo+.024),(x,lo-.03)],1.),.6,(40,14,18))
        return d
    k=dict(w=14.,top=1.10,point=-.012,lift=.012,flare=.18,on=[],over=lie);a.tab(li,None,0,.815,decos=[panel(0,.815)],**k);a.tab(li,None,180,.880,decos=[panel(180,.880)],**k)
    a.drop([19,20,22,33,37])   # the hindmost brush and its strap stood out behind the rolled-out case
    q=g.e.sh[D];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),[5,6])&(P[:,1]>.545));J=g.J;o=np.argsort(J[:,1]);e_=np.where(P[v,0]>=0,1,-1);cx=e_*np.abs(np.interp(P[v,1],J[o,1],J[o,0]));cz=np.interp(P[v,1],J[o,1],J[o,2]);d=np.hypot(P[v,0]-cx,P[v,2]-cz);t=1-.010*np.clip((P[v,1]-.545)/.03,0,1)/np.maximum(d,.02);P[v,0]=cx+(P[v,0]-cx)*t;P[v,2]=cz+(P[v,2]-cz)*t;q['done'][v]=True   # the stockings go under the bound hem
