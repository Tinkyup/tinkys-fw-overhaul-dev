"""The new trousers stay under the cloth that is kept above them, in the riding poses (owner, 2026-12-25: critics must see the actual models; they saw the thigh come
through the shortened skirt). The cloth settles on the mount as in capesim.py; where a trouser vertex stands outside the skirt in one of the poses, it moves towards the
middle of its leg in the bind pose, with its neighbours."""
import os,pickle
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
CACHE=os.environ.get('FIT_CACHE','/tmp/w/fit/')
def poses(m):
    """matrices of the skin's slots in the riding poses, one stack per pose"""
    f=CACHE+m+'.npy'
    if os.path.exists(f):return np.load(f)
    from tview import plan,mounted,Body
    P=plan();arms=[a for (q,a) in P if q==m];a0='CD_279' if (m,'CD_279') in P or not arms else arms[0];o=[]
    for cn,fr in(('IdleLoop',[.1,.5,.9]),('AttackC',[.15,.3,.4,.5,.7]),('RunLoop',[.2,.7])):
        b=Body(m);b.prep();b.skin=lambda W:np.array(W)
        try:o+=[x[0][b.sl]@b.inv for x in mounted(b,m,P,a0,cn,fr)]
        except Exception as x:print(m,cn,repr(x)[:80])
    os.makedirs(CACHE,exist_ok=True);o=np.array(o);np.save(f,o);return o
def put(A,P,W,I):
    M=np.einsum('ij,ijkl->ikl',W,A[I]);return np.einsum('ikl,il->ik',M[:,:3,:3],P)+M[:,:3,3],M[:,:3,:3]
def cloth(e,A):
    """points on the outside of the cloth kept (full detail), posed: place, normal, for every pose"""
    out=[]
    for n,q in e.sh.items():
        if 'hold' not in q:continue
        f=e.faces(n,0);f=f[e.kept(n,0)&q['hold'][f].all(1)];f=f[(q['P'][f][:,:,1].min(1)<1.02)&(q['P'][f][:,:,1].max(1)>.5)];P=q['P'];n_=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);c=P[f].mean(1);l=np.linalg.norm(n_,axis=1)
        f=f[(n_[:,0]*c[:,0]+n_[:,2]*c[:,2]>.2*l*np.hypot(c[:,0],c[:,2]))&(l>1e-9)&(np.abs(c[:,0])<.45)];L=np.sqrt(np.maximum(l.max() if len(l) else 0,1e-9))
        k=5;b=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;b=b[b.sum(1)<1];b=np.c_[b,1-b.sum(1)];out.append((q,f,b))
    r=[]
    for a in A:
        S=[];N=[]
        for q,f,b in out:
            u,i=np.unique(f,return_inverse=True);i=i.reshape(-1,3)
            if not len(u):continue
            V,_=put(a,q['P'][u],q['W'][u],q['I'][u]);T=V[i];n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n_/=np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-9);S.append(np.einsum('ij,fjk->fik',b,T).reshape(-1,3));N.append(np.repeat(n_,len(b),0))
        r.append((cKDTree(np.concatenate(S)),np.concatenate(N)) if S else None)
    return r
def over(X,c,gap,reach=.07,side=.012):
    """how far the points X must go in to lie gap under the cloth c, and its normal there"""
    t,N=c;d,i=t.query(X,k=6,distance_upper_bound=reach);h=np.zeros(len(X));nn=np.zeros((len(X),3))
    for j in range(6):
        g=np.isfinite(d[:,j]);v=X[g]-t.data[i[g,j]];n=N[i[g,j]];s=(v*n).sum(1);tan=np.linalg.norm(v-s[:,None]*n,axis=1);x=np.where((tan<side)&(s>-gap),s+gap,0);w=np.flatnonzero(g);b=x>h[w];h[w[b]]=x[b];nn[w[b]]=n[b]
    return h,nn
def fit(e,sel={},gap=.005,least=.46,rounds=4,top=1.0,low=.46,slope=1.7):
    A=poses(e.m)
    if not len(A):return
    C=cloth(e,A);V=[(n,q,np.fromiter(q['newn'],int)) for n,q in e.sh.items() if q.get('newn') and 'hadow' not in n]
    V=[(n,q,v[~np.isin(v,np.fromiter(q.get('trim',[]),int))]) for n,q,v in V]
    if not V or all(c is None for c in C):return
    P=np.concatenate([q['P'][v] for _,q,v in V]);W=np.concatenate([q['W'][v] for _,q,v in V]);I=np.concatenate([q['I'][v] for _,q,v in V]);P0=P.copy();sd=np.where(P[:,0]>=0,1,-1)
    ctr=np.zeros_like(P)   # the middle of the leg at every height
    for s in(1,-1):
        k=np.flatnonzero(sd==s)
        if len(k)<8:continue
        ys=np.arange(P[k,1].min(),P[k,1].max()+.02,.02);z=[(P[k][np.abs(P[k,1]-y)<.03]) for y in ys];z=[(x.min(0)+x.max(0))/2 if len(x)>5 else np.full(3,np.nan) for x in z];z=np.array(z);g=~np.isnan(z[:,0])
        for a in(0,2):ctr[k,a]=np.interp(P[k,1],ys[g],z[g,a])
    ctr[:,1]=P[:,1];r0=np.linalg.norm(P-ctr,axis=1);ease=np.clip((P0[:,1]-low)/.08,0,1);t=cKDTree(P0);nb=t.query(P0,k=min(24,len(P0)),distance_upper_bound=.07);log=[]
    for it in range(rounds):
        need=np.zeros(len(P));u=(ctr-P)/np.maximum(np.linalg.norm(ctr-P,axis=1,keepdims=True),1e-6);bad=0
        for a,c in zip(A,C):
            if c is None:continue
            X,M=put(a,P,W,I);h,n=over(X,c,gap);w=np.einsum('ikl,il->ik',M,u);co=-(w*n).sum(1);bad=max(bad,int((h>gap+.002)[P0[:,1]>low].sum()));need=np.maximum(need,np.where(h>0,h/np.maximum(co,.45),0)*(co>-.2))
        log.append(bad)
        need*=ease;d,i=nb;ok=np.isfinite(d);j=np.where(ok,i,0);g=np.exp(-(np.where(ok,d,9)/.025)**2);same=(sd[j]==sd[:,None]);x=need[j]*g**.5*same;need=np.maximum((need[j]*g*same).sum(1)/(g*same).sum(1),.8*x.max(1))
        r=np.linalg.norm(P-ctr,axis=1);P=P+u*np.minimum(need,np.maximum(r-least*r0,0))[:,None]
    # a smooth leg: the share of its width that is left, on a net of heights and directions, rises slowly from the narrowest places
    R=np.linalg.norm(P-ctr,axis=1)/np.maximum(r0,1e-6);NY,NA=40,16
    for s in(1,-1):
        k=np.flatnonzero(sd==s)
        if len(k)<8:continue
        v=P0[k]-ctr[k];y0,y1=P0[k,1].min(),P0[k,1].max()+1e-6;fy=(P0[k,1]-y0)/(y1-y0)*(NY-1);fa=(np.degrees(np.arctan2(v[:,0]*s,v[:,2]))%360)/360*NA;G=np.ones((NY,NA));np.minimum.at(G,(fy.round().astype(int),fa.round().astype(int)%NA),R[k])
        dy=np.abs(np.subtract.outer(np.arange(NY),np.arange(NY)))*(y1-y0)/(NY-1);da=np.abs(np.subtract.outer(np.arange(NA),np.arange(NA)));da=np.minimum(da,NA-da)
        G=(G[None,:,:]+slope*dy[:,:,None]).min(1);G=(G[:,None,:]+.12*da[None]).min(2);G=gaussian_filter(G,(1,.8),mode=('nearest','wrap'))
        i,j=np.floor(fy).astype(int).clip(0,NY-2),np.floor(fa).astype(int);a,b=fy-i,fa-j;g=(G[i,j%NA]*(1-b)+G[i,(j+1)%NA]*b)*(1-a)+(G[i+1,j%NA]*(1-b)+G[i+1,(j+1)%NA]*b)*a;R[k]=np.minimum(g,1)
    P=ctr+(P0-ctr)*R[:,None]
    o=0
    for _,q,v in V:q['P'][v]=P[o:o+len(v)];o+=len(v)
    print(e.m,'trousers through the cloth, vertices per round',log,'most moved %.3f'%np.linalg.norm(P-P0,axis=1).max())
    lo=max(.42,np.percentile(P0[:,1],1)+.06)
    prof={}
    for s_ in(1,-1):
        k=np.flatnonzero(sd==s_)
        if len(k)>=8:prof[s_]=(cKDTree(P0[k]),ctr[k],r0[k])
    for n,q in e.sh.items():   # the leg or legwear inside them would show through now, and so would knee guards and boot tops that stand off a little; below the knee they stay, for the foot moves away from the hem
        if 'hadow' in n:continue
        y_=q['P0'][:,1];v=np.flatnonzero((e.on(n,r'Leg|Hip|Thigh|Knee')>.6)&(e.on(n,r'Leg')>.2)&(y_>lo)&(y_<.86))
        pc=e.lodpieces(n);P=q['P0'];mn=np.full((pc.max()+1,3),9.);mx=-mn;np.minimum.at(mn,pc,P);np.maximum.at(mx,pc,P);big=((mx-mn).max(1)>.12)|(mx[:,1]<.74)
        if n in sel:big&=np.bincount(pc,np.isin(np.arange(len(P)),sel[n]),minlength=pc.max()+1)==0   # the skirt itself may hang on the leg bones too; beads stay
        v=v[big[pc[v]]]
        if q.get('newn'):v=v[~np.isin(v,np.fromiter(q['newn'],int))]
        if 'Body' in n or 'Gradation' in n:v=np.union1d(v,np.flatnonzero((P[:,1]>.60)&(P[:,1]<.89)&(np.abs(P[:,0])<.2)&(np.abs(P[:,2])<.2)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')<.1)));f_=np.zeros(len(P),bool);f_[v[(P[v,1]>.60)&(P[v,1]<.89)]]=True   # the seat of the trousers is there now
        else:f_=np.zeros(len(P),bool)
        for s_,(t,c,r) in prof.items():
            w=v[q['P0'][v,0]*s_>=0]
            if not len(w):continue
            d,i=t.query(q['P0'][w]);rad=np.hypot(*(q['P0'][w]-c[i])[:,[0,2]].T);w=w[(rad<np.maximum(r[i],.05)+np.where(q['P0'][w,1]<.70,.03,.004))|f_[w]]
            if len(w):
                if 'hold' in q:q['hold'][w]=False
                e.hide(n,w)
