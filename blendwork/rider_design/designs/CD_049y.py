"""CD_049y: her own full lavender trousers and boots stay; the green tails and the apron end over the saddle with their embroidered corners"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,7,18]});a.legs([1]);a.tier(18,None,.785,k=.37,on=[1],hip=True);a.tier(0,[(80,505,740,1440),(80,1060,360,1475),(0,570,30,1315)],.835,k=.37,on=[1,18],gap=.004,hip=True);a.tier(7,None,.80,k=.37,on=[1],hip=True);a.tier(0,[(610,835,1230,1425),(605,1430,1220,2025),(1250,1260,1290,2040)],.80,k=.37,on=[1,7],gap=.005)
    X=g.e.sh[D]['P'];v=np.flatnonzero((a.pc()==7)&(X[:,2]<0)&(X[:,1]<.93));t=1-.014*np.clip((np.abs(X[v,0])-.045)/.03,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t   # the orange inner cloth stays inside the green tails at their corners
    a.charm([25,26,27],group=True,move=(0,0,.026))   # the bow before, whole
    def tip():   # the orange cloth behind narrows to a point: its square corners stood out over the green tails when they part
        q=g.e.sh[D];X=q['P'];v=np.flatnonzero((a.pc()==7)&(X[:,2]<0)&(X[:,1]<.97));t=np.clip((.97-X[v,1])/.13,0,1);x=np.abs(X[v,0]);X[v,1]+=.022*t*np.clip(x/.12,0,1.2);X[v,0]*=1-.20*t;q['done'][v]=True
    g.late.append(tip)
