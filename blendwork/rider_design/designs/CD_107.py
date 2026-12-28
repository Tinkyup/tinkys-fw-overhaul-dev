"""CD_107: a short red pleated skirt with the bone-coloured ornament of the long one along its hem, over her own black shorts, stockings and bone greaves; of the four chains of bone plates the upper part stays"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Dress_Keep')[0];a.drop([0],K);n=next(k for k in g.e.sh if 'PartsA__' in k and 'hadow' not in k);P=g.e.sh[n]['P0'];pc=a.pc(n);a.drop([i for i in range(9,53) if (pc==i).any() and P[pc==i,1].min()<(.76 if P[pc==i,2].mean()>0 else .82)],n)
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[1,5,26,27,28,29]));X=q['P'];r=np.hypot(X[v,0],X[v,2]);t=1+.012/np.maximum(r,.03);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # her braided belts lie on the new skirt
    a.evenleg([2])   # the game shows only the front of her left stocking in the slit; the rest of the picture is dark with the shadow of the long skirt
    red=g.fabric(150,300,700,650,size=80);orn=g.cut(323,790,398,853,key=(122,29,32),tol=40,soft=30);H=.72
    a.skirt(red,H,top=1.085,front=.06,back=.13,pleats=30,depth=.0035,on=[],over=[],flare=.10,decos=[a.pleats(30,1.1,H-.01,(62,14,18)),*[a.emblem(orn,x,H+.030,.040,r=.21) for x in range(12,180,24)]])
    a.drop([1,2,3,4,5,6,7],K)   # the end of her sash hung through the pommel
    a.asis([13,31,23],out=.012)   # the red sheath is stiff: its end was sewn to the skirt and torn
    a.rigid([24,25,30,*range(32,44)],size=.86,turn=-24,move=(0,0,.012),bone={'Jnt_C_Hip':.6,'Jnt_L_Leg1Twist':.4})   # the two ends of her sash whole, before the raised thigh: their fringes sank into the skirt
