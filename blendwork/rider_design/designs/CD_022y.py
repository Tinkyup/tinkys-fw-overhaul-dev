"""CD_022y: her own rose skirt, only shorter, open before the centre strip as it was; the dark back panel with the gold cords, belt, hip plates and the strip with the bone scales lie over it; her own stockings below"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);D=g.shape;K=g.e.named('Keep')[0];rose=g.fabric(560,880,900,1060,size=110).dyed((226,92,108))
    a.legs([2]);a.drop([46,47]);0
    a.mine(rose,([0],dict(y0=1.03,low=.60,fold=True,relief=.6)),([20],dict(y0=1.03,out=.014,low=.60,fold=True)),H=.63,front=.06,back=.20,flare=.20)
    P=g.e.sh[D]['P0'];pc=a.pc();a.follow([i for i in range(56,pc.max()+1) if (pc==i).any() and P[pc==i,2].mean()<-.08 and .70<P[pc==i,1].mean()<.99],20);a.follow([53,55],0,size=.75)
    a.drop([i for i in range(20,pc.max()+1) if (pc==i).any() and i not in (53,55) and P[pc==i,2].mean()<-.08 and P[pc==i,1].mean()<=.70 and P[pc==i,1].mean()>.15 and np.ptp(P[pc==i],0).max()<.12 and abs(P[pc==i,0].mean())<.16])   # the plates of the lower half of the panel behind
    g.last=[*getattr(g,'last',[]),lambda:a.lap(range(12),sh=K,y0=.95,k=.33,tilt=.66,out=.022,at=.08,narrow=.05)]   # the scale apron whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.asis([2,*[i for i in range(20,130) if (pc==i).any() and P[pc==i,2].mean()>.0 and .55<P[pc==i,1].mean()<.93 and np.abs(P[pc==i,0]).max()<.22]],out=.002,y=.66)]   # her stockings and what sits on them as the game has them
    g.last=[*getattr(g,'last',[]),lambda:[a.asis(range(20),sh=n,y=.66) for n in g.e.sh if 'Body' in n and 'hadow' not in n]]   # the skin under her stockings too: moved out it came through them
