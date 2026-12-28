"""CD_029y: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<.86)&(P[:,2]<-.09)&(np.abs(P[:,0])<.17)))   # the strips in the middle behind went through the saddle: only their ends came out of it
    a.above([3],gap=.008,low=.70)
    a.drop([54,59]);a.above([46,47,48,49,*range(119,123),*range(125,129)],over=[3],gap=.010)   # the plates on the thighs came through the hip armour; its buckled straps lie on it
    a.tube('hips',g.fabric(700,1500,900,1650,size=80).dyed((40,30,28)),1.16,.80,out=.004,over=False)   # dark cloth under the plates: skin showed between them
    g.bare(.80,1.06)
    for n,q in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=q['P0'];X=q['P'];v=np.flatnonzero((P[:,1]>.86)&(P[:,1]<1.18)&(np.abs(P[:,0])<.36)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.028*np.clip((1.18-P[v,1])/.06,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the flank came through where the hip armour is pinched by the raised thigh
    a.stiffen([3],.45)
