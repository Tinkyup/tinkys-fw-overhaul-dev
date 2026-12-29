"""CD_017y: the cape ends above the saddle with its whole golden border (capelist.py), the orange strap on it as much shorter; everything else is its own, the tunic falls over the thigh"""
from atelier import *
def cloth(a,i):
    """where on the sheet the piece i has its plain cloth"""
    q=a.g.e.sh[a.D];u=q['uv'][a.pc()==i];b=a.g.pic['BC'].shape;c=np.median(u,0)*[b[1],b[0]];return [int(x) for x in(c[0]-60,c[1]-60,c[0]+60,c[1]+60)]
def build(g):
    a=A(g);n=next(k for k in g.e.sh if '_Acc_' in k and 'hadow' not in k);q=g.e.sh[n];v=np.flatnonzero(a.pc(n)==11);P=q['P'];P[v,1]+=.14*np.clip((1.42-P[v,1])/.55,0,1);q['done'][v]=True
    a.drop([6,17,18,25,26])   # the red ribbons beside the dagger lay on the thigh like two boards, the two ends of the sash with their golden clasps bent over it
    a.mine(g.fabric(*cloth(a,2),size=60),([2],dict(y0=1.05,low=.80,relief=.6)),([23],dict(y0=1.06,low=.86,out=.010,wide=.20,lining=False)),([11],dict(y0=1.06,low=.86,out=.012,wide=.20,lining=False)),H=.715,front=.055,back=.19)   # his tunic lay on nothing: its front corner stood out over the thigh
