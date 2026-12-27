"""CD_129: plum breeches with his gold lozenge braid down the side and the white band of gold rings from his robe's hem at the knee; the robe ends over the thighs with its gold corners and tassels"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(pc.max()+1) if (pc==i).any() and .06<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.20 and np.hypot(P[pc==i][:,0],P[pc==i][:,2]).max()>.19];t=[i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20] if len(t)<9 else sorted(set(t)|{i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20});g.crop(g.e.named('PartsA')[0],[0,1],.93);a.ready({D:[0,12]+t});a.drop(t);a.coat(0,.80,slim=.38);a.tier(12,None,.785,k=.42,on=[0],hip=True)
    pl=g.fabric(660,820,820,980,size=100);gold=g.fabric(580,1190,900,1224,size=30);br=g.cut(132,90,234,1010);rg=g.cut(596,60,1158,146)
    side=lambda c:c.stamp(br,[(82,1.0),(100,1.0),(103,.60),(79,.60)])
    p=a.pants('regular' if not a.F else 'tight',pl,hem=.31 if not a.F else .27,decos=[side,a.frieze(rg,.585,.515,n=1,r=.080),a.ring(.590,5,gold),a.ring(.510,5,gold),a.ring(.335 if not a.F else .295,8,gold),a.seam(270)]);g.inside(p,a.tube('cuff',gold,p.hem+.024,p.hem-.004,[a.ring(p.hem+.010,3,pl)],out=.013),gap=.006,wide=3)
