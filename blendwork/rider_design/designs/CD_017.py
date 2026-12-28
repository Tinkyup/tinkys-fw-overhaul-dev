"""CD_017: his own tunic and its blue panel; behind, where the raised back of the saddle came through, and in front at its horn they end higher"""
from atelier import *
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),(0,1))&(P[:,2]<-.04)&(P[:,1]<1.02))
    y=P[v,1];P[v,1]+=np.where(a.pc()[v]==0,.075*np.clip((1.0-y)/.12,0,1),.42*(1.02-y))*np.clip((-.04-P[v,2])/.08,0,1);   # the knot on the panel keeps its shape
    q['done'][v]=True
    p=a.pc();x=np.abs(P[:,0]);v=np.flatnonzero((p==1)&(P[:,2]>.08)&(x<.17)&(P[:,1]<1.0));P[v,1]+=.62*(1.0-P[v,1])*np.clip((.17-x[v])/.09,0,1);q['done'][v]=True   # in front it opens round the horn of the saddle
    v=np.flatnonzero(np.isin(p,(10,31))&(P[:,2]>.10)&(x<.055)&(P[:,1]<.94));P[v,1]+=.05*np.clip((.94-P[v,1])/.05,0,1);q['done'][v]=True
