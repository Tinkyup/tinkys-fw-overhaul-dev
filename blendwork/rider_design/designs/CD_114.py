"""CD_114: his own tunic with its gold borders as the game made it; only the pouches keep clear of the raised thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P_=(10,33,41,42,43,44,67,73,96,97,102,108,109,141,142,16,74,75,77,79,80,83,103,104,11,39,40,46,47,49,62,64,84,95,99,101,105)
    for i,m,*k in(([10,33,41,42,43,44,67,73,96,97,102,108,109,141,142],(-.012,.020,.046),.78),([16,74,75,77,79,80,83,103,104],(-.022,.02,0)),([11,39,40,46,47,49,62,64,84,95,99,101,105],(-.012,0,-.014))):a.rigid(i,move=m,size=(k or [1])[0])   # each pouch with its flap, cord, clasp and stones
    def clear():   # the tunic came through the red front panel
        q=g.e.sh[g.shape];P=q['P0'];v=np.flatnonzero((a.pc()==4)&(P[:,1]>.84)&(P[:,1]<1.0)&(np.abs(P[:,0])<.12)&(P[:,2]>.05));t=np.clip((1.0-P[v,1])/.04,0,1)*np.clip((P[v,1]-.84)/.04,0,1);q['P'][v,2]-=.014*t
        from scipy.spatial import cKDTree
        for i in(4,59):
            v=np.flatnonzero((a.pc()==i)&(P[:,1]>.84)&(np.abs(P[:,0])<.12)&(P[:,2]>.05));r=np.flatnonzero(a.pc()==5);j=r[cKDTree(P[r]).query(P[v])[1]];nm=[str(b) for b in q['bone']];W={}
            for c in range(q['W'].shape[1]):
                for k,(x,w) in enumerate(zip(q['I'][j,c],q['W'][j,c])):W.setdefault(nm[x],np.zeros(len(v)))[k]+=w
            g.e.weigh(g.shape,v,W)
    g.last=[clear]
    g.last=[*getattr(g,'last',[]),lambda:(a.drop([59,70]),a.bits(lambda P:P[:,2].min()>.08 and abs(P[:,0]).max()<.05 and .62<P[:,1].min() and P[:,1].max()<.93),a.asis([5]+[i for i in range(a.pc().max()+1) if i not in(4,8,22,54,55,52,59,70) and i not in P_ and (a.pc()==i).any() and g.e.sh[D]['P0'][a.pc()==i][:,1].min()>.90 and g.e.sh[D]['P0'][a.pc()==i][:,1].max()<1.07 and np.abs(g.e.sh[D]['P0'][a.pc()==i][:,0]).max()<.24],out=.010))]   # the long front tab ends before the saddle horn
