"""CD_094: his purple kilt whole and short, with the torn black hem of the one below it, under belt, chains and dagger, over his own armoured trousers"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});a.legs([12,6,7,30,31,10,11]);a.drop([0]);P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<1.03)))
    pu=g.fabric(960,1060,1300,1200,size=60).dyed((70,48,118));bk=g.fabric(60,400,240,900,size=70);f=lambda x:.008*np.sin(np.radians(x*7))+.006*np.sin(np.radians(x*13+40));top=dict(top=1.10,on=[('Dress',12)],over=[4,5])
    b=lambda H,x:H+.07*np.exp(-(x/32.)**2)+.13*np.exp(-((180-x)/48.)**2)+f(x)
    a.skirt(bk,lambda x:b(.765,x)+.010*np.abs(np.sin(np.radians(x*17))),front=0,back=0,name='skirt under',flare=.10,**top)
    a.skirt(pu,lambda x:b(.83,x),front=0,back=0,name='skirt',flare=.12,lift=.012,pleats=14,depth=.004,decos=[a.pleats(14,1.1,.84,(38,24,72))],**top)
    q=g.e.sh[D];pc=a.pc();nm=np.array([str(b) for b in q['bone']])
    def share(i):
        v=pc==i;W={}
        for c in range(q['W'].shape[1]):
            for b in np.unique(q['I'][v,c]):W[nm[b]]=W.get(nm[b],0)+float(np.where(q['I'][v,c]==b,q['W'][v,c],0).mean())
        return W
    pl=share(55)
    for i,k in((54,1.),(56,1.),(52,.75),(58,.75),(50,.45),(60,.45),(71,.2),(72,.2)):   # the chains hang from the plate behind: near it they go with it
        o=share(i);a.charm([i],bone={b:k*pl.get(b,0)+(1-k)*o.get(b,0) for b in {*pl,*o}})
    a.charm([i for i in range(50,79) if i not in(50,52,54,56,58,60,71,72)])   # every link of the chains behind keeps its shape
