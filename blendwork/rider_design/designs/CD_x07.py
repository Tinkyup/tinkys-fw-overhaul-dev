"""CD_x07: her own gown of feathers, only shorter, the waist as on foot, open before her own shorts; the golden shells, leaves and chains lie over it, the two dark tails behind end above the saddle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];pc=a.pc();O=edit(g.m).sh[D]['P0'];X=q['P']
    v=np.flatnonzero(np.isin(pc,[23,24]));o=O[v];X[v,1]=1.0-(1.0-o[:,1])*.33;X[v,0]=o[:,0]*.80;X[v,2]=-.105+(o[:,2]+.09)*.16;q['done'][v]=True
    for n,b in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=b['P0'];Y=b['P'];w=np.flatnonzero((P[:,1]>.90)&(P[:,1]<1.075)&(np.abs(P[:,0])<.22)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.014*np.clip((1.075-P[w,1])/.03,0,1)/np.maximum(np.hypot(Y[w,0],Y[w,2]),.05);Y[w,0]*=t;Y[w,2]*=t;b['done'][w]=True   # the hip came through the cloth under the ruffle
    for i in [i for i in range(33,pc.max()+1) if (pc==i).any() and O[pc==i,2].max()<-.45]:   # the drops at their points go with them, whole
        w=np.flatnonzero(pc==i);c=O[pc==34 if O[w,0].mean()<0 else pc==35].mean(0);g.e.cover(D,w);X[w]=np.array([c[0]*.80,1.0-(1.0-c[1])*.33-.012,-.105+(c[2]+.09)*.16])+(O[w]-c)*.62;q['done'][w]=True;g.loose=[*getattr(g,'loose',[]),(D,i)];g.e.weigh(D,w,{'Jnt_C_Hip':np.ones(len(w))})
    tl=g.fabric(470,1880,540,1900,size=14).dyed((58,166,156));a.drop([*range(11,19),*[i for i in range(50,pc.max()+1) if (pc==i).any() and O[pc==i,1].max()<.94 and O[pc==i,1].min()>.55 and O[pc==i,2].max()>-.45]])   # the chains with their leaves would lie past the hem and in the saddle
    g.e.cover(D,np.flatnonzero((pc==5)&(O[:,2]<=.10)))   # its gold cord hung there by itself
    def behind():   # the ruffle of the belt falls behind as on foot, close to the hips and ending above the saddle; it stood out as a balloon with its point crushed at the side (critics, 2026-12-30)
        q=g.e.sh[D];X=q['P'];v=np.flatnonzero((a.pc()==2)&(O[:,2]<=.09));o=O[v];t=np.clip((.09-o[:,2])/.10,0,1);t=t*t*(3-2*t);y=np.where(o[:,1]<1.0,1.0-.085*(1-np.exp(-(1.0-o[:,1])/.085)),o[:,1]);r=np.hypot(o[:,0],o[:,2]+.02);k=1-.17*np.clip((1.0-o[:,1])/.1,0,1)
        Z=np.c_[o[:,0]*k,y,(o[:,2]+.02)*k-.02];X[v]=X[v]*(1-t[:,None])+Z*t[:,None];q['done'][v]=True;g.e.weigh(D,v[t>.5],{'Jnt_C_Hip':np.ones((t>.5).sum())})
    a.drop([23,24,*[i for i in range(33,pc.max()+1) if (pc==i).any() and O[pc==i,2].max()<-.45]])   # the two tails have no room between ruffle and saddle
    a.mine(tl,([0],dict(y0=.98,low=.44,relief=.2)),H=.69,front=.02,back=.14)
    g.last=[*getattr(g,'last',[]),lambda:a.asis([2,5,9,10,19,20,26,36,38,40,43,45,46],out=.004),lambda:a.lap([6],y0=.94,k=.8,out=.010,narrow=0),lambda:a.lap([2],y0=.97,k=.45,out=.018,narrow=0,mask=(O[:,2]>.09)),behind]   # shells, leaves and ruffles of the belt as the game made them
