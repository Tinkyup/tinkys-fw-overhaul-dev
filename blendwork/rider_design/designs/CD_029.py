"""CD_029: his own pleated kilt, shaggy fur, studded leather apron and strips behind, laid over the seated legs, the waist as on foot; leather breeches to the thigh; leather shoes under his own cuffs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);a.drop([130,131,*range(145,160),160,207,208])   # the thigh straps sat where the kilt lies now
    lea=g.fabric(300,1290,520,1470,size=120);met=g.fabric(620,1490,750,1580,size=60);dk=(28,16,18);fur=g.fabric(700,1180,820,1320,size=70);blk=g.fabric(1370,660,1520,800,size=90);org=g.fabric(1370,520,1500,610,size=70);hide=g.fabric(100,1850,380,1990,size=110)
    a.pants('tight',hide,hem=.66,top=1.02,least=.012,most=.018,bare=(.70,.98),decos=[a.ring(.672,5,hide.dyed(k=1.4)),a.seam(90),a.seam(270)])
    a.mine(blk,([0],dict(y0=.96,mid=.20,low=.60,lining=False)),([13,14],dict(y0=.955,low=.72,fold=True,out=.018,lining=False)),([143,161,181,190,95],dict(y0=.94,low=.66,wide=.20,out=.020,lining=False)),H=.66,front=.11,back=.27)
    P_=g.e.sh[D]['P0'];pc=a.pc();belt=[1]+[i for i in range(80,int(pc.max())+1) if (pc==i).any() and P_[pc==i,1].min()>.895 and P_[pc==i,1].max()<1.055 and np.abs(P_[pc==i,0]).max()<.33 and np.ptp(P_[pc==i],0).max()<.075];a.asis(belt+[89])   # the wide belt keeps the game's own shape, its studs and rings on it
    a.shoes('soft',g.fabric(60,1780,300,1840,size=80),top=.19)
    g.bare(.672,.985)
    def flat(P):P[:,2]+=.052*np.exp(-(P[:,0]/.19)**4)*np.clip((P[:,1]-.74)/.04,0,1)*np.clip((1.01-P[:,1])/.07,0,1)*np.clip((-.08-P[:,2])/.05,0,1)
    def close():   # his back is flatter just above the seat: the saddle came through belt and kilt when he strikes
        for n,x in g.e.sh.items():
            if 'hadow' not in n:flat(x['P']);x['done'][:]=x['done']|((x['P0'][:,2]<-.08)&(x['P0'][:,1]>.74)&(x["P0"][:,1]<1.01)&(np.abs(x['P0'][:,0])<.3))
        for p in g.parts:
            for l in p.L:flat(l['P'])
    g.late.append(close)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap(list(range(20)),sh=K,y0=0.97,k=0.50,tilt=0.40,out=0.026,at=.12,narrow=.1),)]   # front panels whole over the lap
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(g.e.sh[D]['P0'][:,1]>.955)))   # the kilt's top behind the belt: over the raised thigh it came out over the belt
    a.drop([41])   # the last link of the chain hung alone
    g.last.append(lambda:a.firm(.87,.93))
    def white():   # a fold of the kilt in front has no picture
        q=g.e.sh[D];X=q['P'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(X[:,2]>.165)&(np.abs(X[:,0])<.135)&(X[:,1]>.84)&(X[:,1]<.94)))
    g.last.append(white)
    g.nounder=True   # the leather plate behind was cut away under the ring
    P_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[0,46])&(P_[:,2]<-.05)&(np.abs(P_[:,0])<.13)&(P_[:,1]>.80)))   # the fur in the ring
    g.last.append(lambda:g.e.cover(D,np.flatnonzero((a.pc()==129)&(np.abs(g.e.sh[D]['P0'][:,0])<.09))))   # white between the thighs: the inside of the kilt
    Pz=g.e.sh[D]['P0'];ch=[i for i in [16,24,*range(47,78),*range(160,176)] if (a.pc()==i).any() and Pz[a.pc()==i,1].min()>.86]
    g.last.append(lambda:a.asis(ch))   # chain, ring and the studded plate behind as the game made them: the chain had come apart, a spike stood in the ring (critics, 2026-12-30)
