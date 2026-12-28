"""CD_133: his own trousers; the apron ends before the saddle's front edge, the cape above it with all its tails and ties (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    for i,lo,new,top,rigid in((11,.73,.815,1.0,0),(44,.81,.87,1.0,0)):   # rigid: the metal point at the end keeps its size
        v=np.flatnonzero((pc==i)&(P[:,1]<top));y=P[v,1];lo=lo or y.min();s=lo+rigid;q['P'][v,1]=np.where(y<s,y+new-lo,np.interp(y,[s,top],[new+rigid,top]));q['done'][v]=True
