"""CD_109: his own slate robe over the brown one, with its bindings and the corded flaps before and behind, only shorter, under the belt and shirt as on foot; trousers of the dark brown under-robe gathered into dark ribbed boots, a gold cord with its ring down the side"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1]});a.drop([1]);H=.74;ink=(20,24,32)
    sl=g.fabric(1500,1450,1620,1650,size=110);dk=g.fabric(1160,900,1300,1100,size=110);nv=g.fabric(860,1830,1400,1880,size=60);gold=g.fabric(100,430,440,470,size=50);gn=g.fabric(1000,1760,1060,1800,size=20) if 0 else nv
    def cord(c):
        x=90;m=c.line([(x,1.0),(x,.60)],4.2);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[x+5*np.cos(t),.592+.0085*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('straight',dk,hem=.238,flare=.006,decos=[cord,a.field([(-125,.46),(305,.46),(305,.20),(-125,.20)],nv),a.pleats(30,.455,.25,ink),a.seam(270)])
    a.mine(sl,([0],dict(sh=K,y0=.96,relief=.6,low=.62,fold=True)),([3,4],dict(y0=.96,low=.62,fold=True,out=.010,relief=.6)),H=.64,front=.11,back=.27)
    q=g.e.sh[D];P=q['P0'];pc=a.pc();v=np.flatnonzero((np.isin(pc,[16,39])&(P[:,1]<1.03)&(P[:,2]>.0)));k=.38*np.clip((1.03-P[v,1])/.06,0,1)*np.clip(P[v,2]/.12,0,1)   # belt and front point sink a good part of the way onto the lap: on the hip alone they stood off it like a shelf
    X=q['P'][v].copy();m=pc[v]==39;X[m]=X[m].mean(0);k[m]=.1
    W={b:w*k for b,w in g.cloth(X).items()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+1-k;g.hang(D,v,W)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([18,20,22],y0=.96,k=.44,tilt=.50,out=.030,narrow=.05),lambda:a.lap([17,19,21,23],y0=.96,k=.30,tilt=.60,out=.034,narrow=.05,back=True)]   # the front panel whole over the lap
    g.nounder=True   # it cut the two skirts to shreds where they cross behind
