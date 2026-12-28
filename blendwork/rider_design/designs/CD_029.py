"""CD_029: his kilt short and whole: the black panels with their orange tops over the shaggy dark fur, the studded leather apron before the saddle's horn, leather breeches to the thigh; leather shoes under his own cuffs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P0=q['P0'];p=a.pc()
    K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);q=g.e.sh[K];P=q['P'];o=a.pc(K);v=np.flatnonzero((o==0)&(P[:,1]<.94));P[v,1]=.94-.02*(.94-P[v,1]);q['done'][v]=True;g.hang(K,np.flatnonzero((o==0)&(P[:,1]<1.02)),{'Jnt_C_Hip':1.})
    y={k:P[o==k,1].mean() for k in np.unique(o)};a.drop([k for k in y if k and y[k]<.90],K)
    a.drop([0,13,14,95,129,181]);g.e.cover(D,np.flatnonzero((p==24)&(P0[:,1]<1.04)&(P0[:,2]<0)))
    lea=g.fabric(300,1290,520,1470,size=120);met=g.fabric(620,1490,750,1580,size=60);dk=(28,16,18);fur=g.fabric(700,1180,820,1320,size=70);blk=g.fabric(1370,660,1520,800,size=90);org=g.fabric(1370,520,1500,610,size=70);hide=g.fabric(100,1850,380,1990,size=110)
    a.pants('tight',hide,hem=.66,top=1.02,least=.004,most=.012,bare=(.70,.98),decos=[a.ring(.672,5,hide.dyed(k=1.4)),a.seam(90),a.seam(270)])
    H=.665;tooth=lambda x:H+.030*np.abs(((np.asarray(x)/13.)%1)*2-1)+.018*np.abs(((np.asarray(x)/31.+.3)%1)*2-1)+.05*np.exp(-(np.asarray(x)/32.)**2)+.20*np.exp(-((180-np.asarray(x))/50.)**2)
    def hair(c):
        r=np.random.RandomState(4)
        for x,yv in zip(r.uniform(-4,184,260),r.uniform(H,1.0,260)):c.groove(c.line([(x,yv),(x+r.uniform(-1.4,1.4),yv-.035)],1.1),.7,(20,14,10))
    S=[a.skirt(fur,tooth,top=1.0,flare=.10,lift=.003,level=True,on=[],decos=[hair])]
    kh=lambda x:H+.012+.045*np.clip((48-np.asarray(x))/22,0,1)+.20*np.exp(-((180-np.asarray(x))/46.)**2)
    def panel(c):
        x=np.arange(20,184,.5);t=.845-.045*(1-np.abs(((x-26)/22.%1)*2-1)**1.6);m=c.poly(np.r_[np.c_[x,t],[[184,1.2],[20,1.2]]]);c.put(m,org,up=.4);c.ink(c.line(np.c_[x,t],1.4),1.,(40,26,16))
        for z in range(26,184,22):c.groove(c.line([(z,1.1),(z,.6)],2.6),1.6,(16,14,12))
    S+=[a.skirt(blk,kh,top=1.0,name='kilt',span=(26.,180.),flare=.15,lift=.010,level=True,pleats=8,depth=.005,on=[],decos=[panel])]
    a.asis([16,24],out=.008,parts=S,gap=.007)
    st=[(x,y_) for y_,X in((.89,(-13,-4.5,4.5,13)),(.84,(-8.5,0,8.5)),(.79,(-4,4)),(.745,(0,))) for x in X]
    def rim(c):
        for x in(-17,17):c.groove(c.line([(x,1.1),(x*.9,.50)],2.),1.2,dk)
    a.tab(lea,None,0,.70,w=20.,top=1.05,point=.012,lift=.034,flare=.14,on=[],decos=[rim,a.studs(st,10.,met)])
    a.shoes('soft',g.fabric(60,1780,300,1840,size=80),top=.19)
    g.bare(.72,.985)
    a.drop([143,190])   # two ends of straps hung loose before his thigh
    a.drop([161])   # a strap end behind was pulled through the back of the saddle
    def flat(P):P[:,2]+=.052*np.exp(-(P[:,0]/.19)**4)*np.clip((P[:,1]-.74)/.04,0,1)*np.clip((1.01-P[:,1])/.07,0,1)*np.clip((-.08-P[:,2])/.05,0,1)
    def close():   # his back is flatter just above the seat: the saddle came through belt and kilt when he strikes
        for n,x in g.e.sh.items():
            if 'hadow' not in n:flat(x['P']);x['done'][:]=x['done']|((x['P0'][:,2]<-.08)&(x['P0'][:,1]>.74)&(x["P0"][:,1]<1.01)&(np.abs(x['P0'][:,0])<.3))
        for p in g.parts:
            for l in p.L:flat(l['P'])
    g.late.append(close)
