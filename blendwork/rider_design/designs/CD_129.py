"""CD_129: plum breeches with his gold lozenge braid down the side and the white band of gold rings from his robe's hem at the knee; the robe as a short riding skirt, whole: plum panels with their gold border, ringed emblem and tassels over the white skirt with the gold rings, the violet strip with its chain before"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(pc.max()+1) if (pc==i).any() and .06<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.20 and np.hypot(P[pc==i][:,0],P[pc==i][:,2]).max()>.19];t=[i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20] if len(t)<9 else sorted(set(t)|{i for i in range(35,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.06 and P[pc==i][:,1].max()<.20});g.crop(g.e.named('PartsA')[0],[0,1],.93);a.ready({D:[0,12]+t});a.drop(t);
    pl=g.fabric(660,820,820,980,size=100);gold=g.fabric(580,1190,900,1224,size=30);br=g.cut(132,90,234,1010);rg=g.cut(596,60,1158,146)
    side=lambda c:c.stamp(br,[(82,1.0),(100,1.0),(103,.60),(79,.60)])
    p=a.pants('regular' if not a.F else 'tight',pl,hem=.31 if not a.F else .27,decos=[side,a.frieze(rg,.585,.515,n=1,r=.080),a.ring(.590,5,gold),a.ring(.510,5,gold),a.field([(-125,.344),(305,.344),(305,.29),(-125,.29)],gold,up=2.),a.ring(.327,3,pl),a.seam(270)])
    q=g.e.sh[D];P=q['P0'];pc=a.pc();uv=q['uv']%1;g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.075)&(np.abs(P[:,0])<.42)));a.drop([12])
    white=g.fabric(970,700,1060,1000,size=80).dyed((226,226,238));ring=g.cut(690,930,800,1160,key=(72,46,66),tol=34,soft=16);ch=g.cut(596,60,1158,146);vio=g.fabric(430,300,460,600,size=24);tab=g.cut(424,560,532,960,key=(62,46,116),tol=34,soft=16)
    disc=[i for i in range(9,pc.max()+1) if (pc==i).any() and P[pc==i,1].min()>1.0 and P[pc==i,1].max()<1.12 and np.hypot(P[pc==i,0],P[pc==i,2]).mean()<.24]
    g.hard=[(D,i) for i in disc];a.robe(pl,white,gold,ring,ch,.77,front=.0,over=disc,top=1.10,ink=(110,80,36))
    a.tab(vio,tab,0,.805,w=8.5,top=1.10,point=.020,lift=.030,r=.17,flare=.17,decos=[lambda c:[c.put(c.line([(x,1.2),(x,.825),(0,.807)],3.),gold,up=.6) for x in(-7.6,7.6)]])
