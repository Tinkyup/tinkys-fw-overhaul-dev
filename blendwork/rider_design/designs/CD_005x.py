"""CD_005x: his own black and violet legs with their gold lines stay; the long coat tails and the sash end over the thighs, each with its curved gold hem"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5,also=[1,13]);D=g.shape;a.ready({D:[1,9,10,13]});a.legs([0]);[a.coat(i,.79,slim=.35) for i in(9,10,13)];q=g.e.sh[D];P=q['P'];y=P[:,1].copy()
    v=np.flatnonzero((a.pc()==1)&(y<.90)&(np.abs(P[:,0])<.14)&(P[:,2]>.04));h=np.maximum(y[v],.780);P[v,1]=h;P[v,2]=np.minimum(P[v,2],np.interp(h,[.75,.95],[.150,.170]));g.hang(D,v,{'Jnt_C_Hip':np.ones(len(v))});q['done'][v]=True
