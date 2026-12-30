"""CD_126: his own lilac skirt and dark leather robe with its strips before and behind, only shorter, the waist as on foot; trousers of his paint-spattered lilac cloth with the dark red flames of his tabard at the side and a red bound hem, over his own dark boots"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,3,4]})
    li=g.fabric(200,560,1100,700,size=240);red=g.fabric(1010,1290,1130,1330,size=40);fl=g.cut(1008,980,1122,1262,only=((66,36,48),70));bk=g.fabric(150,150,700,330,size=200);sil=g.fabric(760,1830,820,1880,size=30)
    p=a.pants('regular',li,hem=.60,decos=[a.ring(.677,24,red),a.ring(.690,3,sil),a.emblem(fl,60,.735,.115,r=.095),a.emblem(fl,180,.735,.115,r=.095),a.seam(270,ink=(60,52,84))],under=[5,6]);g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[5,6])&(g.e.sh[D]['P0'][:,1]>.607)));g.outside(p,D,[5,6],.56,.74)
    br=[7,*range(16,23),*range(31,38)];q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),br));c=np.array([.09,0,0]);d=q['P0'][v]-c;t=np.radians(48);q['P'][v]=np.c_[d[:,0]*np.cos(t)+d[:,2]*np.sin(t)+c[0]-.045,d[:,1]-.103,-d[:,0]*np.sin(t)+d[:,2]*np.cos(t)-.01];m_=q['P'][v].mean(0)+[0,.03,0];q['P'][v]=m_+(q['P'][v]-m_)*.80;g.hang(D,v,{'Jnt_L_Leg1Twist':np.ones(len(v))});b_=q['P'][v].min(0)*[0,1,0]+q['P'][v].mean(0)*[1,0,1];b_[1]+=.02;q['P'][v]=b_+(q['P'][v]-b_)*.74;q['done'][v]=True   # his brushes in their roll, strapped to the thigh
    pass   # the red band round the thigh is painted (decos): as a strap its ends hung down between the legs
    F_=(g.e.sh[D]['P0'][:,2]>.03)&(g.e.sh[D]['P0'][:,1]<1.06)   # the front of the tunic: the long panel with the red emblem
    a.mine(li,([3],dict(y0=1.04,low=.66,fold=True,relief=.5)),([0],dict(y0=1.06,low=.66,fold=True,out=.022,where=~F_)),H=.67,front=.06,back=.27)
    a.drop([*range(16,23),*range(31,38)])   # the hindmost brush and its strap stood out behind the rolled-out case
    q=g.e.sh[D];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),[5,6])&(P[:,1]>.545));J=g.J;o=np.argsort(J[:,1]);e_=np.where(P[v,0]>=0,1,-1);cx=e_*np.abs(np.interp(P[v,1],J[o,1],J[o,0]));cz=np.interp(P[v,1],J[o,1],J[o,2]);d=np.hypot(P[v,0]-cx,P[v,2]-cz);t=1-.010*np.clip((P[v,1]-.545)/.03,0,1)/np.maximum(d,.02);P[v,0]=cx+(P[v,0]-cx)*t;P[v,2]=cz+(P[v,2]-cz)*t;q['done'][v]=True   # the stockings go under the bound hem
    g.last=[*getattr(g,'last',[]),lambda:a.lap([0],y0=1.0,k=.42,tilt=.46,out=.020,narrow=.05,mask=F_)]   # the front panel whole over the lap
    g.nounder=True   # it cut the layers to rags at the hip
