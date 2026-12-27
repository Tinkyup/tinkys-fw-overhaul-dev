"""CD_090y: the tunic ends on the thigh (capelist.py); riding shorts in its deep green with the orange braid of its hem; the gold frames at the hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;gr=g.fabric(1500,990,1610,1200,size=80);br=g.fabric(300,260,370,600,size=30)
    a.shorts(gr,decos=[a.ring(.786,4,br),a.seam(90),a.seam(270)])
    n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.drop(range(37,59))   # the tassels of the old hem lay about on the thighs
