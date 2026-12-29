"""CD_133: his own trousers; the apron ends before the saddle's front edge, the cape above it with all its tails and ties (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    for i,lo,new,top,rigid in((11,.73,.815,1.0,0),(44,.81,.87,1.0,0)):   # rigid: the metal point at the end keeps its size
        v=np.flatnonzero((pc==i)&(P[:,1]<top));y=P[v,1];lo=lo or y.min();s=lo+rigid;q['P'][v,1]=np.where(y<s,y+new-lo,np.interp(y,[s,top],[new+rigid,top]));q['done'][v]=True
    top=P[pc==41,1].min();be=[i for i in range(60,150) if (pc==i).any() and np.ptp(P[pc==i],0).max()<.045 and P[pc==i,2].mean()<-.02 and top-.16<P[pc==i,1].mean()<top]   # the string of beads behind hangs in a flatter bow above the saddle, every bead whole
    for i in be:v=np.flatnonzero(pc==i);q['P'][v,1]+=(top-P[v,1].mean())*.6;h=float(np.clip((-P[v,2].mean()+.02)/.14,0,1));nm=[str(b) for b in q['bone']];W={nm[b]:h*0+(1-h)*np.where(q['I'][v]==b,q['W'][v],0).sum(1) for b in np.unique(q['I'][v][q['W'][v]>0])};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+h;m_={k:np.full(len(v),float(np.mean(x))) for k,x in W.items()};g.hang(D,v,m_);q['done'][v]=True
    print('BEADS',len(be),top)
    def calm():   # the lowest joint of the cape's middle lies below its shorter end: turning on its own it folded two of the tails to spikes
        for sh,q in g.e.sh.items():
            nm=[str(x) for x in q['bone']]
            if 'Jnt_C_ClothCD1__Mt_11' in nm and 'Jnt_C_ClothCD1__Mt_10' in nm:
                i,j=nm.index('Jnt_C_ClothCD1__Mt_11'),nm.index('Jnt_C_ClothCD1__Mt_10');v=np.flatnonzero(((q['I']==i)&(q['W']>0)).any(1));W={}
                if not len(v):continue
                for c in range(q['W'].shape[1]):
                    for b in np.unique(q['I'][v,c]):k=nm[j if b==i else b];W[k]=W.get(k,0)+np.where(q['I'][v,c]==b,q['W'][v,c],0)
                g.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4})
    g.late.append(calm)
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([1],.004,skin=False,band=(.72,.80))]   # specks of skin beside the opening
