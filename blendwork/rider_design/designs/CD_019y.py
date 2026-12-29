"""CD_019y: his own black wrap skirt, violet sash, hip plates and bone tassels as on foot, laid over the seated legs; close black breeches with a violet and midnight stripe, his own thigh straps, knee plates and boots over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape
    dk=g.fabric(800,1720,1240,1960,size=110);vi=g.fabric(1190,1312,1560,1334,size=22);nt=g.fabric(1355,1480,1450,1518,size=36)
    a.pants('tight',dk,hem=.50,decos=[a.stripe(90,15,nt,y1=.60,edge=(3,vi)),a.seam(270)],under=[21,31,24,34,37,43,50,73,78,99])
    P=g.e.sh[D]['P0'];pc=a.pc();t=[i for i in range(61,162) if (pc==i).any() and np.ptp(P[pc==i],axis=0).max()<.08 and P[pc==i,1].min()>.66 and P[pc==i,1].max()<1.03 and np.abs(P[pc==i,0]).max()<.25]   # the string of bone tassels
    a.mine(dk,([1,109],dict(y0=1.0,low=.68)),([6],dict(y0=1.0,low=.68,out=.010)),([5,12,27,108],dict(y0=1.02,low=.68,out=.018,lining=False)),H=.68,front=.11,back=.27)
    a.follow(t,6,size=1.);a.above(t,over=[1,5,6,12,27,108,109],gap=.004)
