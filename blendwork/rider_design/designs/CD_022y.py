"""CD_022y: her own rose skirt, only shorter, open before the centre strip as it was; the dark back panel with the gold cords, belt, hip plates and the strip with the bone scales lie over it; her own stockings below"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[0];rose=g.fabric(560,880,900,1060,size=110).dyed((226,92,108))
    a.legs([2]);a.drop([46,47]);a.drop([3,4,5,8,9],K)
    a.mine(rose,([0],dict(y0=.97,low=.60,fold=True,relief=.6)),([20],dict(y0=.97,out=.014,low=.60,fold=True)),H=.63,front=.06,back=.20,flare=.20);a.trim([0],.808,front=True,sh=K)
    P=g.e.sh[D]['P0'];pc=a.pc();a.follow([i for i in range(56,pc.max()+1) if (pc==i).any() and P[pc==i,2].mean()<-.08 and .70<P[pc==i,1].mean()<.99],20);a.follow([53,55],0,size=.75)
    a.drop([i for i in range(20,pc.max()+1) if (pc==i).any() and i not in (53,55) and P[pc==i,2].mean()<-.08 and P[pc==i,1].mean()<=.70 and P[pc==i,1].mean()>.15 and np.ptp(P[pc==i],0).max()<.12 and abs(P[pc==i,0].mean())<.16])   # the plates of the lower half of the panel behind
