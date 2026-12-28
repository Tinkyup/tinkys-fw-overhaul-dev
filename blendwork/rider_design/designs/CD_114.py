"""CD_114: the cape ends above the saddle (capelist.py); his own tunic and leather strips stay, laid one over the other in the lap as he wears them standing: strips, then the emblazoned belt, then the purses"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;X=g.e.sh[D]['P'];pc=a.pc()
    for ids,d in(([5],.010),([10,16,11],.022)):
        c={i:X[pc==i].mean(0)*[1,0,1] for i in ids}
        for i in ids:
            v=np.flatnonzero(pc==i);u=(X[v]*[1,0,1] if i==5 else np.repeat(c[i][None],len(v),0));u=u/np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-6);t=np.clip((1.03-X[v,1])/.05,0,1)[:,None] if i==5 else 1.;X[v]+=u*d*t;g.e.sh[D]['done'][v]=True
