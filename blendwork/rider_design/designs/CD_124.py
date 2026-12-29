"""CD_124: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);J=g.J;o=np.argsort(J[:,1])
    for n,q in g.e.sh.items():   # in the crease of the hip the skin came through the trousers beside their slits: it lies 12 mm deeper there, the trousers keep their size
        if 'Body' in n and 'hadow' not in n:
            P=q['P0'];X=q['P'];v=np.flatnonzero((P[:,1]>.56)&(P[:,1]<.98)&(np.abs(P[:,0])<.24)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));e=np.where(P[v,0]>=0,1,-1);cx=e*np.abs(np.interp(P[v,1],J[o,1],J[o,0]));cz=np.interp(P[v,1],J[o,1],J[o,2]);d=np.maximum(np.hypot(P[v,0]-cx,P[v,2]-cz),.03);t=1-.012/d;X[v,0]=cx+(X[v,0]-cx)*t;X[v,2]=cz+(X[v,2]-cz)*t;q['done'][v]=True
