"""CD_129: plum breeches with his gold lozenge braid down the side and the white band of gold rings from his robe's hem at the knee; his own robe with its bands, tassels and the violet strip before, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(pc.max()+1) if (pc==i).any() and .06<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.20 and np.hypot(P[pc==i][:,0],P[pc==i][:,2]).max()>.19];t=[i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20] if len(t)<9 else sorted(set(t)|{i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20});g.crop(g.e.named('PartsA')[0],[0,1],.93);a.ready({D:[0,12]+t});a.drop(t);
    pl=g.fabric(660,820,820,980,size=100);gold=g.fabric(580,1190,900,1224,size=30);br=g.cut(132,90,234,1010);rg=g.cut(596,60,1158,146)
    side=lambda c:c.stamp(br,[(82,1.0),(100,1.0),(103,.60),(79,.60)])
    p=a.pants('regular' if not a.F else 'tight',pl,hem=.31 if not a.F else .27,decos=[side,a.frieze(rg,.585,.515,n=1,r=.080),a.ring(.590,5,gold),a.ring(.510,5,gold),a.field([(-125,.344),(305,.344),(305,.29),(-125,.29)],gold,up=2.),a.ring(.327,3,pl),a.seam(270)])
    a.mine(pl,([0],dict(y0=1.04,low=.66,fold=True)),H=.66,front=.11,back=.27)
    n_=g.e.named('PartsA')[0]
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([11,*range(23,33)],out=.006),a.asis([0,1],sh=n_,y=.94))]   # the medallions and the golden sash keep the game's own shape: pushed out place by place they were bent and looked torn
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([12],y0=0.98,k=0.38,tilt=0.42,out=0.028,narrow=.1),)]   # front panels whole over the lap
    a.forward(y0=.98,k=.36,out=.010)   # the front whole over the lap
    g.nounder=True   # the skirt cracked behind along the edge of the layer under it
