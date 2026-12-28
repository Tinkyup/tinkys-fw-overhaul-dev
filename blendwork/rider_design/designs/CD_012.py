"""CD_012: a short skirt that goes from petrol into red, with her pink lozenges, the pale train above the saddle; blue riding shorts, night-blue boots with her red thorns"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(860,60,900,190,size=40).dyed((36,58,82));red=g.fabric(800,800,1000,900,size=70);line=red.dyed((196,58,84));ink=g.fabric(980,1020,1040,1080,size=40).dyed((30,28,46));night=blue.dyed((28,44,64))
    a.shorts(blue,decos=[a.ring(.786,4,line),a.seam(90),a.seam(270)])
    web=lambda c:[a.zig(4,y,y-.035,3.,line)(c) for y in(.45,.395,.34,.285)];a.boots(night,.47,[web],foot='Flow',cuff=(red,.030,[a.ring(.466,2.4,ink),a.ring(.444,2.4,ink)]))
    P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.0)));a.drop([12]);H=.735;pk=red.dyed((214,72,104))
    def spider(c):
        for x in(0,60,120,180):
            for h,mm in((.075,3.2),):
                m=c.line([(x,H+.115+h),(x+12,H+.10),(x,H+.012),(x-12,H+.10)],mm,True);c.put(m,pk,up=.6)
            for q in(-1,1):m=c.line([(x+30+q*3,1.1),(x+30+q*9,H+.12),(x+30+q*3,H+.02)],2.);c.put(m,pk,up=.4)
    S=[a.skirt(blue,H,front=.06,back=.13,top=1.06,on=[],flare=.12,lift=.004,decos=[a.grad(red,H+.17,H+.03),spider,a.ring(H+.006,5,red.dyed(k=.7))])]
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.0));q['P'][v,1]=np.interp(q['P0'][v,1],[.40,.60,1.0],[.77,.95,1.0]);q['done'][v]=True   # the long tail of the frame on the back stood in the saddle at rest: only its bare shaft is shorter, spokes and pale tip keep their size
    v=np.flatnonzero(a.pc()==2);nm=np.array([str(x) for x in q['bone']]);k=.4;W={'Jnt_C_Spine1':np.full(len(v),k)}   # so short a cape was thrown up by the high saddle of the ostrich: a good part of it moves with the back, the rest swings
    for c in range(q['W'].shape[1]):
        for b in np.unique(q['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(q['I'][v,c]==b,q['W'][v,c]*(1-k),0)
    p=q['P'][v];d,i=cKDTree(p).query(p,k=24);s=np.exp(-(d/.02)**2);s/=s.sum(1,keepdims=True)
    g.hang(D,v,{b:(np.broadcast_to(x,len(v))[i]*s).sum(1) for b,x in W.items()})   # neighbours move alike: at the new hem lie points from very different heights of the old cape
    a.drop([19]);P=q['P0'];v=np.flatnonzero(np.isin(a.pc(),[9,10,11])&(P[:,1]<.95));q['P'][v,1]=.95-(.95-P[v,1])*np.where(P[v,2]<0,.42,.50);q['done'][v]=True   # the plates of the hips with their points and claws, whole but shorter, clear of the saddle
    a.asis([7,8,11],out=.006,parts=S,gap=.004);a.asis([9,10],out=.014)   # the hip plates with ribbons and claws as the game made them
