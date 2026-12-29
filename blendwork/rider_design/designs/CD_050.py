"""CD_050: her own blue gown with its pleats, coral band and the white frills before, only shorter, joined at the coral belt as on foot; corset and golden cage as they were; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc();bl=g.fabric(1000,1660,1200,1900,size=110);gold=g.fabric(1810,1100,1970,1160,size=40)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero(pc==19);q['P'][v,1]=np.interp(P[v,1],[P[v,1].min(),.96],[.87,.975]);q['P'][v,2]=P[v,2]*.86;q['done'][v]=True   # the golden point behind ends above the saddle
    g.loose=[('_Dress__Mat_Dress',4),('_Dress__Mat_Dress',5),('_Dress__Mat_Dress',19)]   # the golden cage is metal: it keeps its shape and its own joints
    lo=P[pc==1,1].min();a.mine(bl,([1],dict(y0=.98,sew=.03,relief=.7)),([3,21],dict(y0=.98,low=.64,fold=True,wide=.20,out=.012,lining=False)),H=.62,front=.06,back=.21,flare=.22)
    a.drop([57,58,59,63,64,65,*[i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<.35 and np.ptp(P[pc==i],0).max()<.07 and abs(P[pc==i,0].mean())<.24 and P[pc==i,2].mean()>.15]]);a.follow([i for i in range(pc.max()+1) if (pc==i).any() and i not in(1,3,21,4,5,19) and P[pc==i,1].max()<.90 and P[pc==i,1].min()>.10 and np.hypot(*P[pc==i][:,[0,2]].mean(0))>.17],1,size=.7)
    a.asis([2,23])   # the white lacing behind in one piece
