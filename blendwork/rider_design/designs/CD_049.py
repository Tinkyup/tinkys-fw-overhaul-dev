"""CD_049: her mulberry skirt short and whole all round, with the rose border and its scallops, over it the dark kilt behind with its cream bands, and the cream apron before in its brown frame with the emblem; belts, bags and bow are her own, her own laced sandals below; mulberry riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();H=.725
    mu=g.fabric(420,640,1000,710,size=100);pl=g.fabric(1250,1560,1400,1640,size=70);cr=g.fabric(560,1500,680,1720,size=70);fr=g.fabric(480,1400,700,1750,size=60).dyed((166,142,112));pk=g.cut(140,8,2040,100);em=a.lines(530,1838,694,1962,tol=26);dk=(60,36,44)
    bl=lambda P:.990+.032*np.cos(np.arctan2(P[:,0],P[:,2])-1.31)   # the middle of the leather belt, which hangs aslant
    a.shorts(mu,decos=[a.ring(.786,4,pl),a.seam(90),a.seam(270)]);g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<bl(P)+np.where(P[:,2]>0,.006,-.012))&(np.abs(P[:,0])<.33)))
    X=g.e.sh[D]['P'];v=np.flatnonzero(np.isin(pc,[7,19,22,41,53,54]));t=1+.024/np.maximum(np.hypot(P[v,0],P[v,2]),.04);X[v,0]*=t;X[v,2]*=t;g.e.sh[D]['done'][v]=True   # the belt lies on the skirt
    a.drop([27,28])   # the long ends of the bow went through the saddle
    lie=[7,19,22,41,53,54]
    S=[a.skirt(mu,H,top=1.08,front=.05,back=.13,flare=.17,lift=.003,on=[],over=lie,pleats=18,depth=.004,decos=[a.pleats(18,1.0,H+.04,(74,34,48)),a.frieze(pk,H+.034,H-.004,r=.21)])]
    def kilt(c):
        q=lambda o:[(20,1.05+o),(60,.93+o),(110,H+.115+o),(150,H+.150+o),(200,H+.150+o)]
        for o in(.018,.036):m=c.line(q(o),4);c.put(m,fr.dyed(k=1.25),up=.6);c.ink(m,.9,dk)
    S+=[a.skirt(pl,lambda x:np.interp(x,[50,60,110,150,180],[.96,.93,H+.105,H+.140,H+.140]),top=1.08,name='skirt over',span=(50.,180.),flare=.18,lift=.014,on=[],over=lie,decos=[kilt])]
    def apron(c):
        lo=H+.075;z=[(-20.5,1.2),(-20.5,lo+.035),(-17,lo+.018),(-10,lo+.013),(10,lo+.013),(17,lo+.018),(20.5,lo+.035),(20.5,1.2)];m=c.line(z,9);c.put(m,fr,up=.7);c.ink(m,1.1,(110,88,66));a.emblem(em,0,lo+.058,.050,r=.17)(c)
    F=a.skirt(cr,lambda x:H+.075+.022*np.clip((np.abs(x)-14)/9,0,1)**2,top=1.08,name='skirt front',span=(0.,23.),flare=.18,lift=.016,on=[],over=lie,level=True,decos=[apron])
    for p in g.parts:   # above the belt the skirts go in under her cream waistcloth
        if p.name.startswith('skirt'):
            for x in {id(l):l for l in p.L}.values():
                Q=x['P'];t=1-.035*np.clip((Q[:,1]-bl(Q)-.002)/.012,0,1)/np.maximum(np.hypot(Q[:,0],Q[:,2]),.05);Q[:,0]*=t;Q[:,2]*=t
    lie+=[4,57,58];a.asis([0],y=1.035);a.asis(lie,out=.012,parts=[*S,F],gap=.004,step=.002)   # belts, buckle, bow and bags in the game's own shape
