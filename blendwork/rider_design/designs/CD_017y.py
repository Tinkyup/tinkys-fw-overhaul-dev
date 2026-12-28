"""CD_017y: the cape ends above the saddle with its whole golden border (capelist.py), the orange strap on it as much shorter; everything else is its own"""
from atelier import *
def build(g):
    a=A(g);n=next(k for k in g.e.sh if '_Acc_' in k and 'hadow' not in k);q=g.e.sh[n];v=np.flatnonzero(a.pc(n)==11);P=q['P'];P[v,1]+=.14*np.clip((1.42-P[v,1])/.55,0,1);q['done'][v]=True
    a.drop([6,17,18,25,26])   # the red ribbons beside the dagger lay on the thigh like two boards, the two ends of the sash with their golden clasps bent over it
