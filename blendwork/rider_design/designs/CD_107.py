"""CD_107: her own red skirt with the bone-coloured ornament, only shorter, over her own black shorts, stockings and bone greaves, the waist as on foot; of the four chains of bone plates the upper part stays"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Dress_Keep')[0];n=next(k for k in g.e.sh if 'PartsA__' in k and 'hadow' not in k);P=g.e.sh[n]['P0'];pc=a.pc(n);lo=[i for i in range(9,53) if (pc==i).any() and P[pc==i,1].min()<.80];a.drop(lo,n)
    a.evenleg([2])   # the game shows only the front of her left stocking in the slit; the rest of the picture is dark with the shadow of the long skirt
    red=g.fabric(150,300,700,650,size=80)
    a.mine(red,([0],dict(y0=1.03,low=('half',0.62))),([1],dict(y0=1.03,wide=.20,out=.012,low=('half',0.62))),sh=K,H=.72,front=.03)
    a.drop([2,3,4,5,6,7],K)   # the fringes of her sash's end
    a.follow([i for i in range(9,53) if (pc==i).any() and i not in lo and P[pc==i,1].max()<1.0],(K,0),sh=n,size=1.)
    a.asis([13,31,23],out=.012)   # the red sheath is stiff: its end was sewn to the skirt and torn
    a.rigid([24,25,30,*range(32,44)],size=.86,turn=-24,move=(0,0,.012),bone={'Jnt_C_Hip':.6,'Jnt_L_Leg1Twist':.4})   # the two ends of her sash whole, before the raised thigh: their fringes sank into the skirt
    a.forward(y0=.97,k=.36)   # the front whole over the lap
