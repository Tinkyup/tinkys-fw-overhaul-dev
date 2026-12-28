"""CD_017: his own tunic and its blue panel; only behind, where the raised back of the saddle came through, they end higher"""
from atelier import *
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),(0,1))&(P[:,2]<-.04)&(P[:,1]<1.02))
    y=P[v,1];P[v,1]+=np.where(a.pc()[v]==0,.075*np.clip((1.0-y)/.12,0,1),.42*(1.02-y))*np.clip((-.04-P[v,2])/.08,0,1);   # the knot on the panel keeps its shape
    q['done'][v]=True
