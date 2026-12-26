"""A cape that ends above the saddle, whole: its hem, border, pattern, folds and lining all stay, only its length changes. Cut off, a cape lost its border and ended in a raw line with pointed corners
(owner, 2026-12-26: "THEY ALL LOOK SUPER ROUGH AROUND THE EDGES"). The space the cape hangs in is pressed together from below, smoothly, so nothing can crumple; at its new place the cloth has the
width and the joints of what hung there before."""
import numpy as np
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from scipy.spatial import cKDTree
G=np.array([(a,b,5-a-b) for a in range(6) for b in range(6-a)])/5
N=72
def short(e,n,i,H,top=1.36,hem=.12,keep=.70,shape=.25,free=None,drop=0.):
    """piece i of shape n ends at the height H; hem: so much of it above the edge is pressed least (to keep); shape: how much of the hem's own line stays; free: share of each vertex that is a sleeve; drop: so much lower at the sides, beside the saddle, and closer to the body there: inside the sleeves"""
    q=e.sh[n];P=q['P0'];pc=e.pieces(n);v=np.flatnonzero(pc==i);f=e.faces(n,0);f=f[pc[f[:,0]]==i]
    if not len(f):return
    S=np.einsum('ij,fjk->fik',G,P[f]).reshape(-1,3);th=lambda p:np.arctan2(p[:,0],p[:,2]);b=((th(S)+np.pi)/(2*np.pi)*N).astype(int)%N;lo=np.full(N,9.);np.minimum.at(lo,b,S[:,1]);g=np.flatnonzero(lo<9);L0=lo[g].min()
    if L0>H-.02:return
    T=min(top,np.percentile(S[:,1],97)-.03);T=max(T,H+.16);HB=H-drop*np.clip((2.75-np.abs((np.arange(N)+.5)/N*2*np.pi-np.pi))/.45,0,1)   # by direction
    x=np.r_[g-N,g,g+N];lo=np.interp(np.arange(-N,2*N),x,np.tile(lo[g],3));lo=np.minimum(gaussian_filter1d(lo,2.),T-.02)[N:2*N];end=np.where(lo<HB,HB+np.minimum((lo-L0)*shape,.10),lo);end=np.minimum(end,np.maximum(lo,HB+.10));end=np.maximum(end,HB)
    # how wide it hangs, by direction and height
    ny=60;yb=lambda y:np.clip(y/1.8*ny,0,ny-1e-6);A=np.zeros((N,ny));C=A.copy();r=np.hypot(S[:,0],S[:,2]);np.add.at(A,(b,yb(S[:,1]).astype(int)),r);np.add.at(C,(b,yb(S[:,1]).astype(int)),1);s=(3.,1.5);A=gaussian_filter(A,s,mode=('wrap','nearest'));C=gaussian_filter(C,s,mode=('wrap','nearest'));R=np.where(C>1e-4,A/np.maximum(C,1e-9),np.nan)
    for k in range(N):
        z=np.flatnonzero(np.isfinite(R[k]));R[k]=np.interp(np.arange(ny),z,R[k,z]) if len(z) else .2
    def at(t,y):
        a=(t+np.pi)/(2*np.pi)*N-.5;j=np.floor(a).astype(int);u=a-j;w=np.clip(yb(y)-.5,0,ny-1.001);k=w.astype(int);h=w-k;return ((R[j%N,k]*(1-h)+R[j%N,k+1]*h)*(1-u)+(R[(j+1)%N,k]*(1-h)+R[(j+1)%N,k+1]*h)*u)
    p=P[v];t=th(p);a=(t+np.pi)/(2*np.pi)*N-.5;j=np.floor(a).astype(int);u=a-j;l=lo[j%N]*(1-u)+lo[(j+1)%N]*u;h=end[j%N]*(1-u)+end[(j+1)%N]*u;m=np.minimum(hem,(T-l)*.3);d=np.minimum(m*keep,(T-h)*.45);y=p[:,1];y1=np.where(y<l+m,h+(y-l)/np.maximum(m,1e-6)*d,h+d+(y-l-m)/np.maximum(T-l-m,1e-6)*(T-h-d))
    y1=np.where((y<T)&(l<h-.005),y1,y);y1=np.maximum(y1,HB[j%N]-.004)
    if free is not None:y1=y+(y1-y)*(1-free[v])
    k=y1-y>1e-4;w=v[k];p,t,y,y1=p[k],t[k],y[k],y1[k];rr=np.hypot(p[:,0],p[:,2])*np.clip(at(t,y1)/np.maximum(at(t,y),1e-3),.5,1.2);rr*=1-(.20*np.clip((2.75-np.abs(t))/.45,0,1)*np.clip((T-y1)/.25,0,1) if drop else 0.);X=np.c_[np.sin(t)*rr,y1,np.cos(t)*rr];q['P'][w]=X
    sl=np.zeros(len(P)) if free is None else free;K=cKDTree(np.c_[P[v],sl[v]*.3]);m_=min(28,len(v));dd,jj=K.query(np.c_[X,sl[w]*.3],m_);g_=np.exp(-((dd-dd[:,:1])/.03)**2);g_/=g_.sum(1,keepdims=True);nb=len(q['bone']);M=np.zeros((len(w),nb))
    for c in range(m_):
        s_=v[jj[:,c]]
        for z in range(q['W'].shape[1]):np.add.at(M,(np.arange(len(w)),q['I'][s_,z]),q['W'][s_,z]*g_[:,c])
    c=min(4,q['W'].shape[1]);o=np.argsort(-M,1)[:,:c];W=np.take_along_axis(M,o,1);W/=W.sum(1,keepdims=True);q['newW']=q.get('newW',{});q['newW'][i]=(w,W,np.where(W>0,o,0));q['done'][w]=True
    print(e.m,'cape shorter, whole',n,i,'%.2f -> %.2f, from %.2f'%(L0,H,T),len(w))
def weights(e):
    """after all pieces are measured: the new weights"""
    for q in e.sh.values():
        for w,W,I in q.pop('newW',{}).values():q['W'][w]=0;q['I'][w]=0;q['W'][w[:,None],np.arange(W.shape[1])]=W;q['I'][w[:,None],np.arange(W.shape[1])]=I
