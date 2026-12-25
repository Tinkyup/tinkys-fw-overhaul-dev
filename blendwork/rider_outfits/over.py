"""Pieces laid over the riding trousers (owner, 2026-12-25: "very top heavy", "a lot of them doesn't have a clear distinction where the torso connects the legs"): a band round
the hips that hides where the cloth ends and the trousers begin, straps and coat skirts that lie on the thighs and move with them. They are made, like the trousers,
of vertices and faces that went, and take their pictures from the outfit's own texture.

over(e, sel, items) after ride(); an item is a dict:
 leg     1 the unit's left, -1 the right, 0 both (mirrored)
 u       (from, to) round the leg: 0 inside, .25 front, .5 outside, .75 back; above the crotch 0 is the front and 1 the back of the body
 y       (upper edge, lower edge) as heights; either may be [(share 0..1 along it, height), ...]; or edge: a number of points at the lower edge and their depth
 pic     the picture: (x0,y0,x1,y1) of the texture or its (top left, top right, bottom left) corner
 hem     (width in m, picture): a border along the lower edge, or several from below up; side: the same for the edge at u[0], side1 for the one at u[1]; head: along the upper edge
 off     how far it stands off at the upper and at the lower edge; narrow: how much narrower it is at the upper edge (0..1); turns: the picture repeats, every other time mirrored
 small   ornaments up to this size go where the piece swallows half of them (chains: larger)
 press   False: the cloth under it stays as it is
 flat    the picture keeps its form where the lower edge is pointed
 seam    (above, below): a waistband along the line where the cloth ends, instead of y (which then only serves to count); it lies on what is under it; reach: what stands farther off than that is left out; lid: how far its edges go in
 wave    (folds, depth): folds that grow towards the lower edge"""
from rideredit import *
from scipy.ndimage import gaussian_filter1d,maximum_filter
ROWS=np.arange(0,1.1001,.01)
BARY=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6
def surface(e,sel,top=1.02,slope=.34):
    """{side: outside of trousers and cloth on ROWS x 73 places round}; below top it widens no faster than slope, so that a piece laid over starts at the waist and not on a ledge"""
    ys,N,cutat=e.grid;c=(N.shape[1]-1);o={};it_=int(round(top*100))
    for sd in(1,-1):
        G=np.stack([np.stack([np.interp(ROWS,ys,N[:,j,i]) for j in range(c+1)],1) for i in range(3)],-1);G=np.stack([np.stack([np.interp(np.linspace(0,1,73),np.arange(c+1)/c,G[r,:,i]) for r in range(len(ROWS))]) for i in range(3)],-1)
        i0=int(np.ceil(cutat*100))   # above the cut the trousers narrow to a lid under the cloth: from there on their outline goes straight up
        own=np.hypot(G[...,0],G[...,2]-(G[:,:1,2]+G[:,-1:,2])/2);G[i0+1:,:,0]=G[i0,:,0];G[i0+1:,:,2]=G[i0,:,2];B=G.copy();Q=[]
        for n,v in sel.items():
            q=e.sh[n];pc=e.pieces(n);big=np.array([np.ptp(q['P0'][pc==i,0])>.16 if (pc==i).any() else False for i in range(pc.max()+1)]);on=np.isin(pc,pc[v])&big[pc];on[np.fromiter(q.get('newn',{}),int)]=False;f=e.faces(n,0)[e.kept(n,0)];f=f[on[f].all(1)]
            P=np.einsum('ij,fjk->fik',BARY,q['P'][f]).reshape(-1,3);Q.append(P[(P[:,1]>cutat-.005)&(P[:,1]<1.12)&(P[:,0]*sd>-.02)])
        Q=np.concatenate(Q) if Q else np.zeros((0,3))
        cap=None
        for r in range(len(ROWS)-1,-1,-1):
            y=ROWS[r]
            if y<cutat-.03:continue
            z0=(G[r,0,2]+G[r,-1,2])/2;b=np.hypot(G[r,:,0],G[r,:,2]-z0);k=np.abs(Q[:,1]-max(y,cutat+.005))<.009
            if k.sum()>8:
                a=np.degrees(np.arctan2(np.abs(Q[k,0]),Q[k,2]-z0));d=np.hypot(Q[k,0],Q[k,2]-z0);A=np.arange(0,181,10.);R=np.array([np.percentile(d[np.abs(a-x)<10],92) if (np.abs(a-x)<10).sum()>2 else np.nan for x in A])
                if np.isnan(R).all():continue
                g=~np.isnan(R);R=gaussian_filter1d(np.interp(A,A[g],R[g]),.8,mode='nearest');an=np.degrees(np.arctan2(G[r,:,0],G[r,:,2]-z0));w=float(smooth(np.array([y]),cutat-.03,cutat)[0]);lo=np.minimum(own[r],b);b1=np.clip(np.interp(an,A,R),lo,b+.055)
                if r==it_:
                    R=np.array([np.percentile(d[np.abs(a-x)<14],50) if (np.abs(a-x)<14).sum()>2 else np.nan for x in A]);g=~np.isnan(R);cap=gaussian_filter1d(np.interp(A,A[g],R[g]),1.2,mode='nearest')-.007
                elif r<it_ and cap is not None:b1=np.maximum(np.minimum(b1,np.interp(an,A,cap)+slope*(top-y)),lo)
                f=(b*(1-w)+b1*w)/np.maximum(b,1e-3);G[r,:,0]*=f;G[r,:,2]=z0+(G[r,:,2]-z0)*f
            G[r,:,1]=y
        H=gaussian_filter1d(G,1.,axis=0,mode='nearest');k_=smooth(ROWS,.80,.88)[:,None,None];G=H*(1-k_)+gaussian_filter1d(G,2.5,axis=0,mode='nearest')*k_;z0=(G[:,:1,2]+G[:,-1:,2])/2
        f=np.maximum(np.minimum(own,np.hypot(B[...,0],B[...,2]-z0))/np.maximum(np.hypot(G[...,0],G[...,2]-z0),1e-3),1)*(ROWS[:,None]>cutat-.02)+(ROWS[:,None]<=cutat-.02);G[...,0]*=f;G[...,2]=z0+(G[...,2]-z0)*f;G[...,1]=ROWS[:,None]   # never inside the trousers
        def normals():
            M=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0));M/=np.maximum(np.linalg.norm(M,axis=2,keepdims=True),1e-9);M=M*(1 if M[60,36,0]>0 else -1)
            for k_ in(0,1):M=gaussian_filter1d(M,1.5,axis=k_,mode='nearest')
            return M/np.maximum(np.linalg.norm(M,axis=2,keepdims=True),1e-9)
        i=int(np.ceil(cutat*100))+1;U_=np.arange(73)/72;x_=np.clip(np.hypot(G[i,:,0]-B[i,:,0],G[i,:,2]-B[i,:,2]),0,.055)*smooth(U_,.02,.16)*smooth(U_,1.,.9);M=normals();M[...,1]=0   # what hangs from wide hips does not fall in on the thighs at once
        G+=M*(x_[None]*np.where(ROWS<cutat+.005,smooth(ROWS,cutat-.30,cutat),0)[:,None])[...,None];M=normals()
        o[sd]=(G,M,np.dstack([own,(B[...,2]*0+(B[:,:1,2]+B[:,-1:,2])/2)]))   # and the trousers alone: how far out they come and the middle they are measured from
    return o
def look(G,y,u):
    i=np.clip(y*100,0,len(ROWS)-1.001);j=np.clip(u,0,1)*71.999;a=i.astype(int);b=j.astype(int);p=(i-a)[...,None];q=(j-b)[...,None];return G[a,b]*(1-p)*(1-q)+G[a+1,b]*p*(1-q)+G[a,b+1]*(1-p)*q+G[a+1,b+1]*p*q
def girth(e,S,y0,y1,reach,past=()):
    """{side: radius of what lies outermost between two heights, for 73 places round}: the trim ring lies on it and does not span the hollow of the lap like a string. past: (shape, pieces)
    that hang free outside and do not count, a hip cage for one"""
    Q=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Mant' in n:continue
        f=np.concatenate([e.faces(n,0)[e.kept(n,0)],np.array(q.get('add',{}).get(0,[]),int).reshape(-1,3)]);y=q['P'][f][...,1];g=np.ones(len(f),bool)
        for m,k in past:g&=~np.isin(e.pieces(n)[f[:,0]],k) if n in e.named(m) else True
        f=f[g&(y.min(1)<y1)&(y.max(1)>y0)];Q.append(np.einsum('ij,fjk->fik',BARY,q['P'][f]).reshape(-1,3))
    Q=np.concatenate(Q);Q=Q[(Q[:,1]>y0)&(Q[:,1]<y1)];o={}
    for sd,(G,_,T) in S.items():
        r=int(round(e.grid[2]*100));z0=T[r,0,1];an=np.arctan2(G[r,:,0],G[r,:,2]-z0);g=np.hypot(G[r,:,0],G[r,:,2]-z0);k=Q[:,0]*sd>-.004;a=np.arctan2(np.abs(Q[k,0]),Q[k,2]-z0);d=np.hypot(Q[k,0],Q[k,2]-z0);R=np.full(73,np.nan)
        for j in range(73):
            w=d[(np.abs(a-an[j])<.05)&(d<g[j]+reach)&(d>.03)]   # what stands farther off is a bag, a tail or a cape
            if len(w):R[j]=np.percentile(w,97)
        c=~np.isnan(R);R=np.interp(np.arange(73),np.arange(73)[c],R[c]);R=np.pad(R,8,mode='reflect');o[sd]=gaussian_filter1d(np.maximum(maximum_filter(R,3),gaussian_filter1d(R,2.)),1.5)[8:-8],an,z0
    return o
def press(e,sel,S,items):
    """the cloth above that is wider than a piece laid over it goes in under the piece"""
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        pc=e.pieces(n);X_=q['P0'];big=np.array([(np.ptp(X_[pc==i,0])>.2 and np.ptp(X_[pc==i,2])>.12) if (pc==i).any() else False for i in range(pc.max()+1)]);v=np.setdiff1d(np.flatnonzero(big[pc]&(q['P'][:,1]<1.12)&(q['P'][:,1]>.8)&(np.abs(q['P'][:,0])<.32)),np.fromiter(q.get('newn',{}),int));P=q['P'][v]   # only what goes round the body, no buckles
        sm=[i for i in range(pc.max()+1) if 3<(pc==i).sum() and not big[i] and np.ptp(X_[pc==i],axis=0).max()<max(x.get('small',.05) for x in items) and 'Mant' not in n];bur=np.zeros(len(X_));vs=np.flatnonzero(np.isin(pc,sm)&(q['P'][:,1]<1.12)&(q['P'][:,1]>.8));P=q['P'][v];n0=len(v);v=np.r_[v,vs];P=q['P'][v]
        if not len(v):continue
        for it,sd in expand(items):
            if it.get('press') is False:continue
            G=S[sd][0];_,top,bot=blocks(it,1);c=np.arange(73)/72;m=(P[:,0]*sd>-.004)&(P[:,1]<max(p[1] for p in top)+.004)&(P[:,1]>e.grid[2]-.09);i=np.flatnonzero(m)
            if not len(i):continue
            r=np.clip(np.round(P[i,1]*100).astype(int),0,len(ROWS)-1);z0=(G[r,0,2]+G[r,-1,2])/2;a=np.arctan2(np.abs(P[i,0]),P[i,2]-z0);d=np.hypot(P[i,0],P[i,2]-z0);A=np.arctan2(G[...,0]*0+np.abs(G[...,0]),G[...,2]-((G[:,:1,2]+G[:,-1:,2])/2));D_=np.hypot(G[...,0],G[...,2]-((G[:,:1,2]+G[:,-1:,2])/2))
            R=np.zeros(len(i));u=np.zeros(len(i));t_=i>=n0
            for x in np.unique(r):k=r==x;o=np.argsort(A[x]);R[k]=np.interp(a[k],A[x][o],D_[x][o]);u[k]=np.interp(a[k],A[x][o],c[o])
            s=(u-it['u'][0])/(it['u'][1]-it['u'][0]);on=(s>-.01)&(s<1.01)&(P[i,1]<np.interp(s,*zip(*top))+.004)&(P[i,1]>np.interp(s,*zip(*bot)))&(d>R+.001)
            in_=(s>0)&(s<1)&(P[i,1]<np.interp(s,*zip(*top)))&(P[i,1]>np.interp(s,*zip(*bot)))&(d<R+it.get('off',(.008,.012))[0]);bur[v[i[t_&in_]]]=1;on&=~t_   # beads and studs are not moved
            g=np.where(on,(R+.001)/np.maximum(d,1e-3),1);P[i,0]*=g;P[i,2]=z0+(P[i,2]-z0)*g
        for i in sm:   # those that the piece half swallows go
            if bur[pc==i].mean()>.3:e.hide(n,np.flatnonzero(pc==i))
        v,P=v[:n0],P[:n0]
        for i in np.unique(pc[v]):   # a tail or a fur that stands far off stays as it is
            k=pc[v]==i
            if np.percentile(np.linalg.norm(P[k]-q['P'][v][k],axis=1),95)>.05 and not(n in sel and i in pc[sel[n]]):P[k]=q['P'][v][k]
        q['P'][v]=P
def corners(T):T=((T[0],T[1]),(T[2],T[1]),(T[0],T[3])) if np.ndim(T[0])==0 else T;return np.array(T,float)
def blocks(it,k):
    """[(along s, along t: places 0..1 of the grid lines, picture)] of an item; k: how coarse"""
    n=it.get('turns',1);ed=lambda y:y if np.ndim(y) else [(0,y),(1,y)];top,bot=ed(it['y'][0]),ed(it['y'][1]);H=np.mean([p[1] for p in top])-np.mean([p[1] for p in bot]);W=(it['u'][1]-it['u'][0])*.75;L=[]
    s0=it['side'][0]/W if 'side' in it else 0;s1=1-(it['side1'][0]/W if 'side1' in it else 0);hm=it.get('hem',());hm=[hm] if hm and not isinstance(hm[0],tuple) else list(hm);h=1-sum(x[0] for x in hm)/H;t0=it['head'][0]/H if 'head' in it else 0
    kn=[p[0] for p in list(top)+list(bot)]
    def lines(a,b,step,extra=()):
        m=max(1,int(np.ceil((b-a)/step-1e-6)));x=np.linspace(a,b,m+1);x=np.union1d(x,[c for c in extra if a<c<b]);return x[np.r_[True,np.diff(x)>1e-4]]
    fs=.035*k/W;ft=.045*k/H
    if it.get('wave'):fs=min(fs,1/(it['wave'][0]*4)) if k<2 else fs
    b=1.
    for w,pc in hm:L.append((lines(0,1,fs,kn),lines(b-w/H,b,ft),pc,1));b-=w/H
    if 'head' in it:L.append((lines(0,1,fs,kn),lines(0,t0,ft),it['head'][1],1))
    if 'side' in it:L.append((lines(0,s0,fs,kn),lines(t0,h,ft),it['side'][1],1))
    if 'side1' in it:L.append((lines(s1,1,fs,kn),lines(t0,h,ft),it['side1'][1],1))
    for i in range(n):a,b=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;L.append((lines(a,b,fs,kn),lines(t0,h,ft),it['pic'],-1 if i%2 else 1))
    return L,top,bot
def make(e,S,it,sd,k):
    """-> places, normals, texture places, faces"""
    G,M,T=S[sd];lin=corners(it['pic']);lin=lin[0]+.5*(lin[1]-lin[0])+.5*(lin[2]-lin[0]);L,top,bot=blocks(it,k);P=[];N=[];UV=[];F=[];o=0;off=it.get('off',(.008,.012));nr=it.get('narrow',0.);u0,u1=it['u'];side_=lambda s:1-np.abs(2*s-1)
    def at(s,t,d=0.):
        a=np.interp(s,*zip(*top));b=np.interp(s,*zip(*bot));y=a+(b-a)*t;c=(u0+u1)/2;u=c+(u0+(u1-u0)*s-c)*(1-nr*(1-t));r=off[0]+(off[1]-off[0])*t-d
        if it.get('wave'):r=r+it['wave'][1]*t*(1+np.cos(2*np.pi*it['wave'][0]*s))/2
        m=look(M,y,u);m=m/np.maximum(np.linalg.norm(m,axis=-1,keepdims=True),1e-9);p=look(G,y,u)+m*r[...,None]
        if 'seam' in it:   # a band that lies on what is under its upper and under its lower half
            (R0,an,z0),(R1,_,_)=[g_[sd] for g_ in it['girth']];x=np.arange(73)/72;A=np.interp(u,x,an);R=np.interp(u,x,R0)*(1-t)+np.interp(u,x,R1)*t+r;m=np.stack([np.sin(A),0*A,np.cos(A)],-1);p=np.stack([np.maximum(R*np.sin(A),0),y,z0+R*np.cos(A)],-1);return p,m
        w=look(T,y,u);g=np.maximum((w[...,0]+.012*smooth(y,.80,.90)+.002-d)/np.maximum(np.hypot(p[...,0],p[...,2]-w[...,1]),1e-3),1);p[...,0]*=g;p[...,2]=w[...,1]+(p[...,2]-w[...,1])*g   # a piece that starts under the cloth stays outside of the trousers
        p[...,0]=np.maximum(p[...,0],0) if u0<=.001 or u1>=.999 else p[...,0];return p,m
    for s,t,pic,fl in L:
        T_,S_=np.meshgrid(t,s,indexing='ij');p,m=at(S_,T_);e_=1e-3
        ps,pt=at(np.clip(S_+e_,0,1),T_)[0]-at(np.clip(S_-e_,0,1),T_)[0],at(S_,np.clip(T_+e_,0,1))[0]-at(S_,np.clip(T_-e_,0,1))[0];n=np.cross(ps,pt);n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12);n*=np.where((n*m).sum(-1,keepdims=True)<0,-1,1)
        C=corners(pic);f=(S_-s[0])/(s[-1]-s[0]);f=1-f if fl<0 else f;g=(T_-t[0])/(t[-1]-t[0])
        if it.get('flat'):g=g*(np.interp(S_,*zip(*top))-np.interp(S_,*zip(*bot)))/max(max(p_[1] for p_ in top)-min(p_[1] for p_ in bot),1e-3)   # the picture is not stretched along with a pointed edge
        uv=C[0]+f[...,None]*(C[1]-C[0])+g[...,None]*(C[2]-C[0]);a,b=S_.shape
        ix=np.arange(a*b).reshape(a,b)+o;o+=a*b;P.append(p.reshape(-1,3));N.append(n.reshape(-1,3));UV.append(uv.reshape(-1,2))
        def quad(A,B):   # two lines of points
            for i in range(len(A)-1):F.append((A[i],B[i],B[i+1]));F.append((A[i],B[i+1],A[i+1]))
        for i in range(a-1):quad(ix[i],ix[i+1])
        if k<4:   # the edges turn in, so that the piece has a thickness and nothing shows behind it
            for on,l,s_,t_ in((t[-1]>=1-1e-6,ix[-1],S_[-1],T_[-1]),(t[0]<=1e-6,ix[0],S_[0],T_[0]),(s[0]<=1e-6 and u0>.001,ix[:,0],S_[:,0],T_[:,0]),(s[-1]>=1-1e-6 and u1<.999,ix[:,-1],S_[:,-1],T_[:,-1])):
                if not on:continue
                q,m_=at(s_,t_,np.minimum(off[0]+(off[1]-off[0])*t_+.004,.02)+(it['wave'][1]*t_ if it.get('wave') else 0)+(it.get('lid',.045)*(1-.45*t_) if 'seam' in it else 0));
                e0=uv.reshape(-1,2)[l-ix[0,0]]
                if k<2 and pic is not it['pic']:P.append(p.reshape(-1,3)[l-ix[0,0]]);N.append(n.reshape(-1,3)[l-ix[0,0]]);l=np.arange(len(l))+o;o+=len(l);UV.append(np.broadcast_to(lin,(len(l),2)));e0=UV[-1]   # a border has the cloth as its lining
                elif k<4 and pic is it['pic']:e0=np.broadcast_to(lin,(len(l),2))
                j=np.arange(len(l))+o;o+=len(l);P.append(q);N.append(m_);UV.append(e0);quad(l,j)
    P,N,UV,F=np.concatenate(P),np.concatenate(N),np.concatenate(UV),np.array(F);P[:,0]*=sd;N[:,0]*=sd;fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);b=(fn*N[F].sum(1)).sum(1)<0
    F[b]=F[b][:,::-1];return P,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),UV,F
def expand(items):return [(it,sd) for it in items for sd in((1,-1) if not it.get('leg') else (it['leg'],))]
COARSE=(1,1.4,2.2,4,6)
def need(items):
    """(vertices, faces) for every detail level"""
    o=[];ix=np.zeros((len(ROWS),73,3));ix[...,1]=ROWS[:,None];ix[...,0]=np.linspace(0,1,73);m=np.zeros_like(ix);m[...,2]=1;t=np.zeros((len(ROWS),73,2));items=[dict(it,girth=[{i:(np.full(73,.1),np.linspace(0,np.pi,73),0.) for i in(1,-1)}]*2) if 'seam' in it else it for it in items]
    for k in COARSE:x=[make(None,{1:(ix,m,t),-1:(ix,m,t)},it,sd,k) for it,sd in expand(items)];o.append((sum(len(a[0]) for a in x)+4,sum(len(a[3]) for a in x)+4))
    return o
def over(e,sel,items,knee=.07):
    c_=e.grid[2];items=[dict(it,y=(c_+it['seam'][0],c_-it['seam'][1])) if 'seam' in it else it for it in items]
    top=max(p[1] for it in items for p in blocks(it,1)[1]);S=e.outside=surface(e,sel,min(top,1.05));press(e,sel,S,items);mat=e.skin.mat;own=e.own;X=e.X;don=[m for m in e.sh if m.endswith('__'+mat) and 'hadow' not in m and '_i0' in e.S[m][0] and e.S[m][0]['_i0'][0]!=0x302 and e.S[m][0].get('_w0',(0,))[0] in(0x519,0x518,0x517)]
    for l in range(max(len(e.S[m][2]) for m in don)):
        for it,sd in expand(sorted(items,key=lambda x:'seam' in x)):
            if 'seam' in it and 'girth' not in it:y1,y0=it['y'];h=(y0+y1)/2;it['girth']=[girth(e,S,a_,b_,it.get('reach',.022),it.get('past',())) for a_,b_ in((h,y1),(y0,h))]
            P,N,UV,F=make(e,S,it,sd,COARSE[min(l,4)]);best=None
            for n in don:
                L=e.S[n][2];q=e.sh[n]
                if l>=len(L):continue
                f=e.faces(n,l);k=e.kept(n,l);add=np.array(q.get('add',{}).get(l,[]),int).reshape(-1,3);end=L[l+1][2] if l+1<len(L) else e.S[n][1];us=np.zeros(e.S[n][1],bool);us[f[k]]=True;us[add]=True;us[np.fromiter(q.get('newn',{}),int)]=True;fr=np.arange(L[l][2],end);fr=fr[~us[fr]];room=int((~k).sum())-len(add)
                if len(fr)>=len(P) and room>=len(F) and (best is None or room>best[2]):best=(n,fr,room)
            if best is None:print(e.m,'level',l,'no room for a piece laid over',len(P),len(F));continue
            n,fr,_=best;q=e.sh[n];w=fr[:len(P)];q['P'][w]=P;q['uv'][w]=np.clip(UV,0,1);q.setdefault('newn',{}).update(zip(w.tolist(),N));A_=q.setdefault('add',{});A_[l]=[tuple(x) for x in w[F]]+list(A_.get(l,[]));q.setdefault('newsrc',{}).update({int(x):int(own.get(n,w[0])) for x in w});q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),w).astype(int);q['drop'][w]=9;q['done'][w]=True
            y=P[:,1];hi=smooth(y,.80,.95);dn=smooth(y,X['Jnt_L_Leg2'][1]+knee,X['Jnt_L_Leg2'][1]-knee);E1='L' if sd>0 else 'R';leg=lambda E_:next(j for j in('Jnt_%s_Leg1Twist'%E_,'Jnt_%s_Hip'%E_,'Jnt_%s_Leg1'%E_) if j in e.pal);nm=leg(E1);W={'Jnt_C_Hip':hi,nm:(1-hi)*(1-dn)}
            if 'Jnt_%s_Leg2'%E1 in e.pal:W['Jnt_%s_Leg2'%E1]=(1-hi)*dn
            c=np.abs(P[:,0])<.004;W[leg('LR'[sd>0])]=.5*c*W[nm];W[nm]=W[nm]*(1-.5*c);e.weigh(n,w,W)
