"""CD_029: his own fur and leather kilt; behind, where the raised back of the saddle came through, its strips end higher, and in front the apron lies over the pommel. Leather shoes under his own cuffs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P'];p=a.pc()
    v=np.flatnonzero(np.isin(p,(0,13,14,16,24,95,143,161,181,190))&(P[:,2]<-.06)&(P[:,1]<1.0)&(np.abs(P[:,0])<.30));b=np.clip((-.06-P[v,2])/.10,0,1)*np.clip((.30-np.abs(P[v,0]))/.10,0,1)
    P[v,1]+=.40*(1.0-P[v,1])*b;q['done'][v]=True
    K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);q=g.e.sh[K];P=q['P'];v=np.flatnonzero((P[:,1]<1.0)&(np.abs(P[:,0])<.25));P[v,2]+=.05*np.clip((1.0-P[v,1])/.08,0,1);q['done'][v]=True
    a.shoes('soft',g.fabric(60,1780,300,1840,size=80),top=.19)
