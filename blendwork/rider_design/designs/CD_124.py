"""CD_124: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);g.ownlegs=True;J=g.J;o=np.argsort(J[:,1])
    from scipy.spatial import cKDTree   # in the crease of the hip the skin came through the trousers beside their slits: under whole cloth it is left out, in the slits and a finger's breadth round them it stays
    def flat(P):e=np.where(P[:,0]>=0,1,-1);x=P[:,0]*e-np.interp(P[:,1],J[o,1],np.abs(J[o,0]));z=P[:,2]-np.interp(P[:,1],J[o,1],J[o,2]);return np.c_[np.arctan2(x,z)*.085,P[:,1],e]
    q=g.e.sh[g.shape];f=g.e.faces(g.shape,0);f=f[(a.pc()[f]==0).all(1)];u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];S=np.einsum('ij,fjk->fik',u,q['P0'][f]).reshape(-1,3);T=cKDTree(flat(S))
    for n,q in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:
            P=q['P0'];v=np.flatnonzero((P[:,1]>.50)&(P[:,1]<.98)&(np.abs(P[:,0])<.24)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));F=flat(P[v]);d=T.query(F)[0];b=d>.006;s_=np.array([1,.3,1]);k=cKDTree(F[b]*s_).query(F*s_)[0]>.016 if b.any() else np.ones(len(v),bool);print('  slits',b.sum(),'skin out',k.sum(),'of',len(v));g.e.cover(n,v[k])
