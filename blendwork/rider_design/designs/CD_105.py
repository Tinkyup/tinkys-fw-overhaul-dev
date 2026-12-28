"""CD_105: her violet gown short, fitted at the hip as before, with its gold border of drops and lozenges above a fluted hem and the black frill under it, open over the right thigh between black ruffles; coin belt, coral ruffle and sash ends lie on it; plum riding shorts with a coral edge, her own shoes and gold anklets"""
from atelier import *
def gild(c):
    """of a border only the gold: what is more red than blue"""
    p=np.asarray(c,np.float32);k=np.clip((p[...,0]-p[...,2]+26)/22,0,1)[...,None];p[...,:3]=np.array([236,212,164],np.float32)*np.clip(p[...,:3].mean(2)/200,.86,1.05)[...,None];o=(p*k).view(type(c));o.nm=c.nm*k;return o
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();H=.735
    vi=g.fabric(80,420,560,700,size=110);pl=g.fabric(1600,1400,1950,1900,size=110);cor=g.fabric(1130,800,1300,860,size=40);bk=g.fabric(20,1420,480,1480,size=40);fr=gild(g.cut(1100,18,1480,132));ln=(38,24,50)
    a.shorts(pl,decos=[a.ring(.786,4,cor),a.seam(90),a.seam(270)])
    g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.035)))
    a.drop([16]);lie=[i for i in range(36,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.05]
    q=g.e.sh[D];X=q['P'];g.bare(.80,1.045)
    for i in lie:
        v=np.flatnonzero(pc==i);t=1+.021/np.hypot(*X[v][:,[0,2]].mean(0));X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the belt lies on the skirt
    dec=[a.frieze(fr,H+.098,H+.016,r=.21),a.pleats(26,H+.05,H-.01,(74,52,130))]
    e=lambda x:lambda c:(lambda m:(c.put(m,bk,up=1.),c.ink(m,1.,ln)))(c.line([(x,H-.04),(x,1.2)],9))
    k=dict(top=1.075,on=[],over=[],front=.05,back=.125,ppm=1200)
    for f,h,lift,fl,d,n in((bk,H-.022,.002,.17,[a.pleats(40,H+.06,H-.03,(60,44,66))],'frill'),(vi,H,.006,.15,dec,'skirt')):
        q=[e(28)] if n=='skirt' else [];r=[e(62)] if n=='skirt' else []
        t={**k,'top':.92} if n=='frill' else k
        a.skirt(f,h,side=(1,),span=(0,183),name=n+' left',lift=lift,flare=fl,pleats=26,depth=.004,decos=d,**t)
        a.skirt(f,h,side=(-1,),span=(0,28),name=n+' front',lift=lift,flare=fl,pleats=26,depth=.004,decos=d+q,**t);a.skirt(f,h,side=(-1,),span=(62,183),name=n+' back',lift=lift,flare=fl,pleats=26,depth=.004,decos=d+r,**t)
    for i in lie:
        v=np.flatnonzero(pc==i);a.drape(D,v,mid=g.e.sh[D]['P'][v].mean(0))
    a.rigid([0,1],g.e.named('Keep')[0],turn=-24,size=.80,move=(0,0,.006),bone={'Jnt_C_Hip':.6,'Jnt_C_Spine1':.4})   # the two ends of the bow fall stiffly over the lap: bent by the thighs they broke into shards
    a.drop(range(2,10),g.e.named('Keep')[0])   # the beads that ended the cords of the bow hung alone
