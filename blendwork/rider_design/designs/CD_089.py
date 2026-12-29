"""CD_089: its own trousers; the cape ends above the saddle (capelist.py), the long ends of the red sash under its knot are left out: they lay over the pommel and stood in the air"""
from atelier import *
def build(g):
    a=A(g);a.drop([15,18,19,80,81,82,83,86,87,111,112,113,114,115])
    a.charm([i for i in [*range(134,136),137,138,139,*range(141,153),*range(205,215)]])   # the gold coins of the hip cloth keep their shape
    for n,q in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=q['P0'];X=q['P'];v=np.flatnonzero((P[:,1]>.93)&(P[:,1]<1.20)&(np.abs(P[:,0])<.22)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.014*np.clip((1.20-P[v,1])/.06,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the belly came through the red sash
    q=g.e.sh[g.shape];u=q['uv']*2048;v=np.flatnonzero((a.pc()==5)&(u[:,0]>1275)&(u[:,0]<1600)&(u[:,1]>1215)&(u[:,1]<1592));q['uv']=q['uv'].copy();q['uv'][v,0]=(2546-u[v,0])/2048;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),v).astype(int)   # a lighter square on the sheet, under the fur on foot, lay open on the raised thigh: this half takes the other half's place
    P=q['P0'];X=q['P'];v=np.flatnonzero((a.pc()==5)&(P[:,1]>.86)&(P[:,2]<.06));t=1-.016*np.clip((P[v,1]-.86)/.05,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the seat came through the hip cloth
    a.rise([0,5,7],.12)   # fur and hip cloth lie on the back of the saddle
