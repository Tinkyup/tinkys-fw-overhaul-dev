"""CD_036y: the cape ends above the saddle (capelist.py); the dagger is a size smaller, so that its guard stays out of the shorter cape and its tip out of the wing of an Ornius; everything else is its own"""
from atelier import *
def build(g):
    a=A(g);q=g.e.sh[g.shape];P=q['P'];v=np.flatnonzero(np.isin(a.pc(),(6,69,70,71,72,73,81,82)));c=np.array([.165,.965,-.03]);P[v]=c+(P[v]-c)*.72;P[v]+=np.array([0,-.015,0]);q['done'][v]=True
