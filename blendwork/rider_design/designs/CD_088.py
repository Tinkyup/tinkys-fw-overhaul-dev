"""CD_088: his own tunic with its corded hem; only behind, where the raised back of the saddle came through, it ends higher"""
from atelier import *
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(((a.pc()==5)|(a.pc()==0)&(P[:,2]<-.03)&((q['W']*((q['I']>=4)&(q['I']<=11))).sum(1)>.3))&(P[:,1]<1.0));   # the skirt with the panel on it
    P[v,1]+=.42*(1.0-P[v,1])*np.clip((-.03-P[v,2])/.08,0,1);q['done'][v]=True
