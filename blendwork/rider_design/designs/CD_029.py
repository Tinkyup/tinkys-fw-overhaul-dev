"""CD_029: his own pleated kilt, shaggy fur, studded leather apron and strips behind, laid over the seated legs, the waist as on foot; leather breeches to the thigh; leather shoes under his own cuffs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);a.drop([130,131,*range(145,160),207,208])   # the thigh straps sat where the kilt lies now
    lea=g.fabric(300,1290,520,1470,size=120);met=g.fabric(620,1490,750,1580,size=60);dk=(28,16,18);fur=g.fabric(700,1180,820,1320,size=70);blk=g.fabric(1370,660,1520,800,size=90);org=g.fabric(1370,520,1500,610,size=70);hide=g.fabric(100,1850,380,1990,size=110)
    a.pants('tight',hide,hem=.66,top=1.02,least=.004,most=.012,bare=(.70,.98),decos=[a.ring(.672,5,hide.dyed(k=1.4)),a.seam(90),a.seam(270)])
    a.mine(blk,([0],dict(y0=.98,low=.60,lining=False)),([13,14],dict(y0=1.0,low=.66,out=.012,lining=False)),([143,161,181,190,95],dict(y0=.94,low=.66,wide=.20,out=.020,lining=False)),(list(range(20)),dict(sh=K,y0=.94,wide=.20,sew=.10,out=.028,lining=False)),H=.66,front=.02,back=.18)
    a.shoes('soft',g.fabric(60,1780,300,1840,size=80),top=.19)
    g.bare(.72,.985)
    def flat(P):P[:,2]+=.052*np.exp(-(P[:,0]/.19)**4)*np.clip((P[:,1]-.74)/.04,0,1)*np.clip((1.01-P[:,1])/.07,0,1)*np.clip((-.08-P[:,2])/.05,0,1)
    def close():   # his back is flatter just above the seat: the saddle came through belt and kilt when he strikes
        for n,x in g.e.sh.items():
            if 'hadow' not in n:flat(x['P']);x['done'][:]=x['done']|((x['P0'][:,2]<-.08)&(x['P0'][:,1]>.74)&(x["P0"][:,1]<1.01)&(np.abs(x['P0'][:,0])<.3))
        for p in g.parts:
            for l in p.L:flat(l['P'])
    g.late.append(close)
