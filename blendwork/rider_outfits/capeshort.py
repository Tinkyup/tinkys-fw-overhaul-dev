"""A cape that ends above the saddle, whole: its hem, border, pattern, folds and lining all stay, only its length changes. Cut off, a cape lost its border and ended in a raw line with pointed corners
(owner, 2026-12-26: "THEY ALL LOOK SUPER ROUGH AROUND THE EDGES"). The space the cape hangs in is pressed together from below, smoothly, so nothing can crumple; at its new place the cloth has the
width and the joints of what hung there before."""
import numpy as np
from scipy.ndimage import gaussian_filter1d,gaussian_filter,minimum_filter1d
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
G=np.array([(a,b,5-a-b) for a in range(6) for b in range(6-a)])/5
N=72
def short(e,n,i,H,top=1.36,hem=.12,keep=.70,shape=.25,free=None,drop=0.,flat=1.,cut=False,even=False):
    """piece i of shape n ends at the height H; hem: so much of it above the edge is pressed least (to keep); shape: how much of the hem's own line stays; free: share of each vertex that is a sleeve; drop: so much lower at the sides, beside the saddle, and closer to the body there: inside the sleeves; flat: what is left of the depth of the folds, which else stand up in crumples where the cloth is pressed together; even: shortened alike in every direction, for a cloth whose edge runs up in a curve (by its own length in each direction the curve gets a tooth)"""
    q=e.sh[n];P=q['P0'];pc=e.pieces(n);v=np.flatnonzero(pc==i);f=e.faces(n,0);f=f[pc[f[:,0]]==i]
    if not len(f):return
    S=np.einsum('ij,fjk->fik',G,P[f]).reshape(-1,3);th=lambda p:np.arctan2(p[:,0],p[:,2]);b=((th(S)+np.pi)/(2*np.pi)*N).astype(int)%N;lo=np.full(N,9.);np.minimum.at(lo,b,S[:,1]);g=np.flatnonzero(lo<9);L0=lo[g].min();lo[g]=L0 if even else lo[g]
    if L0>H-.02:return
    T=min(top,np.percentile(S[:,1],97)-.03);T=max(T,H+.16);HB=H-drop*np.clip((2.75-np.abs((np.arange(N)+.5)/N*2*np.pi-np.pi))/.45,0,1)   # by direction
    x=np.r_[g-N,g,g+N];lo=np.interp(np.arange(-N,2*N),x,np.tile(lo[g],3));lo=np.minimum(np.minimum(gaussian_filter1d(lo,2.),gaussian_filter1d(minimum_filter1d(lo,5),1.)),T-.02)[N:2*N];end=np.where(lo<HB,HB+np.minimum((lo-L0)*shape,.10),lo);end=np.minimum(end,np.maximum(lo,HB+.10));end=np.maximum(end,HB)
    rk=keep>=1   # pleats: moved up whole, by nearly the same everywhere, or each of them bends where its neighbour goes another way
    if rk:lo=gaussian_filter1d(minimum_filter1d(lo,5,mode="wrap"),1.5,mode="wrap");end=np.where(lo<HB,HB,lo)
    # how wide it hangs, by direction and height
    ny=60;yb=lambda y:np.clip(y/1.8*ny,0,ny-1e-6);A=np.zeros((N,ny));C=A.copy();r=np.hypot(S[:,0],S[:,2]);o_=1.02-np.einsum('ij,fj->fi',G,free[f]).ravel() if free is not None and flat<1 else np.ones(len(S))   # the cape alone, not the sleeve that hangs beside it
    np.add.at(A,(b,yb(S[:,1]).astype(int)),r*o_);np.add.at(C,(b,yb(S[:,1]).astype(int)),o_);s=(3.,1.5);A=gaussian_filter(A,s,mode=('wrap','nearest'));C=gaussian_filter(C,s,mode=('wrap','nearest'));R=np.where(C>1e-4,A/np.maximum(C,1e-9),np.nan)
    for k in range(N):
        z=np.flatnonzero(np.isfinite(R[k]));R[k]=np.interp(np.arange(ny),z,R[k,z]) if len(z) else .2
    def at(t,y):
        a=(t+np.pi)/(2*np.pi)*N-.5;j=np.floor(a).astype(int);u=a-j;w=np.clip(yb(y)-.5,0,ny-1.001);k=w.astype(int);h=w-k;return ((R[j%N,k]*(1-h)+R[j%N,k+1]*h)*(1-u)+(R[(j+1)%N,k]*(1-h)+R[(j+1)%N,k+1]*h)*u)
    p=P[v];t=th(p);a=(t+np.pi)/(2*np.pi)*N-.5;j=np.floor(a).astype(int);u=a-j;l=lo[j%N]*(1-u)+lo[(j+1)%N]*u;h=end[j%N]*(1-u)+end[(j+1)%N]*u;m=np.minimum(hem,(T-l)*(.6 if rk else .3));d=np.minimum(m*keep,(T-h)*(.7 if rk else .45));y=p[:,1]
    if cut:m=d=np.maximum(T-h-.004,.01)   # nothing is pressed: the lower part moves up whole, what lay above it is gone behind the belt
    y1=np.where(y<l+m,h+(y-l)/np.maximum(m,1e-6)*d,h+d+(y-l-m)/np.maximum(T-l-m,1e-6)*(T-h-d))
    y1=np.where((y<T)&(l<h-.005),y1,y);y1=y1 if rk else np.maximum(y1,HB[j%N]-.004)
    if free is not None:y1=y+(y1-y)*(1-free[v])
    k=y1-y>1e-4;w=v[k];p,t,y,y1=p[k],t[k],y[k],y1[k];r0=np.hypot(p[:,0],p[:,2]);yy=np.maximum(y,(l+m)[k]) if rk else y;a0,a1=at(t,yy),at(t,np.maximum(y1,(h+d)[k]) if rk else y1);rr=r0*np.clip(a1/np.maximum(a0,1e-3),.5,1.2) if flat>=1 else a1+(r0-a0)*(1-(1-flat)*np.clip((T-y1)/.12,0,1)*np.clip((y1-y)/.10,0,1));rr*=1-(.20*np.clip((2.75-np.abs(t))/.45,0,1)*np.clip((T-y1)/.25,0,1) if drop else 0.);
    if cut:   # where the lower part begins, folds of both parts run out to one round line, or they meet in a step
        c=np.clip((y1-T+.050)/.045,0,1)*.8;rr=np.where(a1>1e-3,a1*(rr/np.maximum(a1,1e-3))**(1-c),rr);z=v[(P[v,1]>=T)&(P[v,1]<T+.03)&((free[v]<.05) if free is not None else True)];o_=np.setdiff1d(z,w);pz=P[o_];rz=np.hypot(pz[:,0],pz[:,2]);az=at(th(pz),pz[:,1]);c=np.clip((T+.03-pz[:,1])/.03,0,1)*.8;g_=np.where(az>1e-3,(np.maximum(az,1e-3)/np.maximum(rz,1e-3))**c,1);q['P'][o_]=pz*np.c_[g_,np.ones(len(g_)),g_];q['done'][o_]=True
    X=np.c_[np.sin(t)*rr,y1,np.cos(t)*rr];q['P'][w]=X
    if free is not None and flat<1:   # the web between cape and sleeve is drawn smooth: one side of it moves, the other does not
        pr=cKDTree(P).query_pairs(3e-4,output_type='ndarray');nu,ix=connected_components(csr_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(len(P),len(P))),directed=False);lv=np.intersect1d(v,f);lx=ix[lv];cn=np.maximum(np.bincount(lx,minlength=nu),1)
        F=ix[f];ed=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);ed=np.unique(np.r_[ed,ed[:,::-1]],axis=0);ed=ed[ed[:,0]!=ed[:,1]];A_=csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nu,nu));dg=np.maximum(np.asarray(A_.sum(1)).ravel(),1)
        mean=lambda x:np.bincount(lx,x[lv],nu)/cn   # cape and sleeve share points: both count, or the order of the points decided
        U=np.stack([mean(q['P'][:,c]) for c in range(3)],1);fu=mean(free);yu=np.where(np.bincount(lx,minlength=nu)>0,mean(P[:,1]),9.);rg=(fu>.03)&(fu<.97)&(yu<T)
        for _ in range(2):rg|=(A_@rg.astype(float)>0)&(yu<T)
        for _ in range(15):U[rg]=((A_@U)/dg[:,None])[rg]
        z=lv[rg[lx]&(np.abs(U[lx]-P[lv]).max(1)>1e-4)];q['P'][z]=U[ix[z]];w=np.union1d(w,z);X=q['P'][w]
    sl=np.zeros(len(P)) if free is None else free;K=cKDTree(np.c_[P[v],sl[v]*.3]);m_=min(28,len(v));xq=X.copy()
    if rk and len(w)==k.sum():xq[:,1]=np.maximum(xq[:,1],(h+d)[k])   # a pleat follows one place from top to bottom, it does not bend at each row
    dd,jj=K.query(np.c_[xq,sl[w]*.3],m_);g_=np.exp(-((dd-dd[:,:1])/.03)**2);g_/=g_.sum(1,keepdims=True);nb=len(q['bone']);M=np.zeros((len(w),nb))
    for c in range(m_):
        s_=v[jj[:,c]]
        for z in range(q['W'].shape[1]):np.add.at(M,(np.arange(len(w)),q['I'][s_,z]),q['W'][s_,z]*g_[:,c])
    c=min(4,q['W'].shape[1]);o=np.argsort(-M,1)[:,:c];W=np.take_along_axis(M,o,1);W/=W.sum(1,keepdims=True);q['newW']=q.get('newW',{});q['newW'][i]=(w,W,np.where(W>0,o,0));q['done'][w]=True
    print(e.m,'cape shorter, whole',n,i,'%.2f -> %.2f, from %.2f'%(L0,H,T),len(w))
def weights(e):
    """after all pieces are measured: the new weights"""
    for q in e.sh.values():
        for w,W,I in q.pop('newW',{}).values():q['W'][w]=0;q['I'][w]=0;q['W'][w[:,None],np.arange(W.shape[1])]=W;q['I'][w[:,None],np.arange(W.shape[1])]=I
