"""CD_x07: her own gown of feathers, only shorter, the waist as on foot, open before her own shorts; the golden shells, leaves and chains lie over it, the two dark tails behind end above the saddle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];pc=a.pc();O=edit(g.m).sh[D]['P0'];X=q['P']
    v=np.flatnonzero(np.isin(pc,[23,24]));o=O[v];X[v,1]=1.0-(1.0-o[:,1])*.33;X[v,0]=o[:,0]*.80;X[v,2]=-.105+(o[:,2]+.09)*.16;q['done'][v]=True
    for n,b in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=b['P0'];Y=b['P'];w=np.flatnonzero((P[:,1]>.90)&(P[:,1]<1.075)&(np.abs(P[:,0])<.22)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.014*np.clip((1.075-P[w,1])/.03,0,1)/np.maximum(np.hypot(Y[w,0],Y[w,2]),.05);Y[w,0]*=t;Y[w,2]*=t;b['done'][w]=True   # the hip came through the cloth under the ruffle
    for i in [i for i in range(33,pc.max()+1) if (pc==i).any() and O[pc==i,2].max()<-.45]:   # the drops at their points go with them, whole
        w=np.flatnonzero(pc==i);c=O[pc==34 if O[w,0].mean()<0 else pc==35].mean(0);g.e.cover(D,w);X[w]=np.array([c[0]*.80,1.0-(1.0-c[1])*.33-.012,-.105+(c[2]+.09)*.16])+(O[w]-c)*.62;q['done'][w]=True;g.loose=[*getattr(g,'loose',[]),(D,i)];g.e.weigh(D,w,{'Jnt_C_Hip':np.ones(len(w))})
    a.asis([2,19]);tl=g.fabric(470,1880,540,1900,size=14).dyed((58,166,156));sm=[i for i in range(33,pc.max()+1) if (pc==i).any() and O[pc==i,1].max()<.94 and O[pc==i,1].min()>.55 and i!=36 and O[pc==i,2].max()>-.45]
    lo=[i for i in sm if O[pc==i,1].min()<.725]+[11,12,17,18,68,69,74,75];a.drop(lo);sm=[i for i in sm if i not in lo]   # the lower of the two chains with its leaves would lie past the hem
    a.mine(tl,([0],dict(y0=.98,low=.44,relief=.2)),([6],dict(y0=.98,low=.69,out=.008,lining=False)),([9,10],dict(y0=1.0,low=.69,out=.014,relief=.9,lining=False)),([2,20],dict(y0=.93,low=.70,wide=.20,out=.022,lining=False)),H=.69,front=.02,back=.14)
    a.follow([13,14,15,16],0,size='ride');a.follow(sm,0,size=1.)
