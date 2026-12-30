"""CD_012: her own skirt, only shorter, its two slits and the fade from petrol into red as on foot, the pale train above the saddle; blue riding shorts, night-blue boots with her red thorns"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(860,60,900,190,size=40).dyed((36,58,82));red=g.fabric(800,800,1000,900,size=70);line=red.dyed((196,58,84));ink=g.fabric(980,1020,1040,1080,size=40).dyed((30,28,46));night=blue.dyed((28,44,64))
    a.shorts(blue,decos=[a.ring(.786,4,line),a.seam(90),a.seam(270)])
    web=lambda c:[a.zig(4,y,y-.035,3.,line)(c) for y in(.45,.395,.34,.285)];a.boots(night,.47,[web],foot='Flow',cuff=(red,.030,[a.ring(.466,2.4,ink),a.ring(.444,2.4,ink)]))
    a.drop([12]);a.mine(blue,([0],dict(y0=1.05,low=.60,fold=True)),H=.63,front=.06,back=.20,flare=.20);S=[]
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.0));q['P'][v,1]=np.interp(q['P0'][v,1],[.40,.60,1.0],[.77,.95,1.0]);q['done'][v]=True   # the long tail of the frame on the back stood in the saddle at rest: only its bare shaft is shorter, spokes and pale tip keep their size
    v=np.flatnonzero(a.pc()==2);nm=np.array([str(x) for x in q['bone']]);k=.4;W={'Jnt_C_Spine1':np.full(len(v),k)}   # so short a cape was thrown up by the high saddle of the ostrich: a good part of it moves with the back, the rest swings
    for c in range(q['W'].shape[1]):
        for b in np.unique(q['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(q['I'][v,c]==b,q['W'][v,c]*(1-k),0)
    p=q['P'][v];d,i=cKDTree(p).query(p,k=24);s=np.exp(-(d/.02)**2);s/=s.sum(1,keepdims=True)
    g.hang(D,v,{b:(np.broadcast_to(x,len(v))[i]*s).sum(1) for b,x in W.items()})   # neighbours move alike: at the new hem lie points from very different heights of the old cape
    a.drop([19]);P=q['P0'];v=np.flatnonzero(np.isin(a.pc(),[9,10,11])&(P[:,1]<.95));q['P'][v,1]=.95-(.95-P[v,1])*np.where(P[v,2]<0,.42,.50);q['done'][v]=True   # the plates of the hips with their points and claws, whole but shorter, clear of the saddle
    a.follow([7,8],0,size=('lie',0.006));a.follow([9,10,11],0,size=('lie',0.003))   # the hip plates with ribbons and claws as the game made them

    v=np.flatnonzero(np.isin(a.pc(),[7,8,9,10,11])&(g.e.sh[D]['P0'][:,1]<.80));g.e.cover(D,v)   # the long claws stood stiffly out under the skirt
