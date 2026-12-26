"""One recipe for every rider version: the whole lower cloth of an outfit (skirt, over-skirt, apron, what is sewn on it) is wrapped round both legs in
one go. Every vertex keeps its place in the stack of layers, its place round the leg and its place along the cloth. Layers that lie on each other
get the same bone weights, cloth that lies wholly under other cloth goes, and every slit and the inside seams are sewn shut with faces of their own
(owner, 2026-12-24: "smyrnos pants has a crack").

pick(e) finds the lower cloth of a rideredit.Edit, ride(e, sel, ...) shapes it. Long skirts become wide riding trousers, short ones riding culottes."""
from rideredit import *
from skin import Skin,mesh as skin_mesh
from numba import njit
from scipy.ndimage import binary_closing,binary_erosion,gaussian_filter1d,maximum_filter
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
SK=r'Skirt|Apron|ClothCD\d?_?_(Sk|Ap|Af|Ta)|_C_Hip|Leg1Twist|_[LR]_Hip'
LEG=r'Leg[12]|Knee|Foot|Toe|_[CLR]_Hip'
def pick(e,pat=SK,more='',top=.97,own=.5,parts=None,skip=None,low=0.,on=None):
    """{shape: vertices} of the lower cloth: weights on the bones that match pat (or more), below the height top. Pieces that hang on the legs themselves
    (boots, trousers) stay out. parts {shape: pieces to take whole}, skip {shape: pieces left out}; the shapes by a part of their name"""
    o={}
    for n,q in e.sh.items():
        if re.search('hadow|Body|Gradation|Mant',n):continue
        P=q['P0'];pc=e.pieces(n);m=(e.on(n,pat+('|'+more if more else ''))>.5)&(P[:,1]<top)&(P[:,1]>low);K=np.bincount(pc);leg=np.bincount(pc,e.on(n,r'Leg|Knee|Foot|Toe')>.5);m&=~np.isin(pc,np.flatnonzero(leg>own*K))
        for s,ks in (parts or {}).items():
            if n in e.named(s):m|=np.isin(pc,ks)&(P[:,1]<top)
        for s,ks in (skip or {}).items():
            if n in e.named(s):m&=False if ks is None else ~np.isin(pc,ks)
        if m.any():o[n]=np.flatnonzero(m)
    if on:   # flowers and the like that lie on the cloth, whatever bone they hang on: (shape, highest place)
        from scipy.spatial import cKDTree
        C=np.concatenate([e.sh[n]['P0'][v] for n,v in o.items()]);tr=cKDTree(C)
        for n in e.sh:
            if on[0] in n and 'hadow' not in n:
                q=e.sh[n];pc=e.pieces(n);P=q['P0'];d=tr.query(P)[0];K=np.bincount(pc);w=np.flatnonzero((np.bincount(pc,d>.035)<.2*K)&(K>0));e_=[k for k in w if np.ptp(P[pc==k],axis=0).max()<.2 and P[pc==k,1].max()<on[1]]
                m=np.isin(pc,e_);o[n]=np.union1d(o.get(n,np.zeros(0,int)),np.flatnonzero(m)).astype(int)
    return o
def trim(e,n,k,h,pat=None):
    """the pieces k (None: all) of the shapes with n in their name end at the height h, with a straight edge; pat: only what hangs on these bones"""
    for m in e.sh:
        if m in e.named(n):
            q=e.sh[m];v=q['P0'][:,1]<h
            if k is not None:v&=np.isin(e.pieces(m),k)
            if pat:v&=e.on(m,pat)>.3
            f=np.concatenate(lods(e,m));g=v[f].all(1);q['drop'][np.setdiff1d(f[g],f[~g])]=9;q.setdefault('Pc',q['P0'].copy())[v,1]=h;q['P'][v,1]=h;q['done'][v]=True
def lods(e,n):
    """[faces of each detail level]: they have vertices of their own"""
    return [np.frombuffer(bytes(e.d[o:o+2*c]),'<u2').reshape(-1,3).astype(np.int64)+f for o,c,f in e.S[n][2]]
@njit(cache=True)
def layers_(Y,A,D,F,G,C,sy,sa,y0,step,tol):
    ny,nx,K=G.shape
    for t in range(len(F)):
        a,b,c=F[t];l=max(abs(Y[a]-Y[b]),abs(Y[a]-Y[c]),abs(Y[b]-Y[c]),abs(A[a]-A[b])*.004,abs(A[a]-A[c])*.004,abs(A[b]-A[c])*.004);n=min(60,int(l/step)+1)
        for i in range(n+1):
            for j in range(n+1-i):
                u=i/n;v=j/n;w=1-u-v;yy=int((Y[a]*u+Y[b]*v+Y[c]*w-y0)/sy);aa=int((A[a]*u+A[b]*v+A[c]*w)/sa)
                if yy<0 or yy>=ny or aa<0 or aa>=nx:continue
                d=D[a]*u+D[b]*v+D[c]*w;m=C[yy,aa];k=0
                while k<m and abs(G[yy,aa,k]-d)>tol:k+=1
                if k==m and m<K:G[yy,aa,m]=d;C[yy,aa]=m+1
@njit(cache=True)
def over_(G,C,dv,yi,ai,tol):
    """cloth surfaces further out than each vertex: the most in its cell and the cells round it, the least there and a little further down"""
    ny,nx,K=G.shape;o=np.zeros(len(dv));lo=np.zeros(len(dv))
    for q in range(len(dv)):
        best=0;least=99
        for dy in(-3,-2,-1,0,1):
            for da in(-1,0,1):
                y=yi[q]+dy;a=ai[q]+da
                if y<0 or y>=ny or a<0 or a>=nx:continue
                n=0
                for k in range(C[y,a]):
                    if G[y,a,k]<dv[q]-2.*tol:n+=1
                if n>best and dy>-2:best=n
                if n<least:least=n
        o[q]=best;lo[q]=least
    return o,lo
def bins(y,x,v,ny,nx,Y,X):
    G=np.full((ny,nx),np.nan);i=np.clip(((y-Y[0])/(Y[1]-Y[0])*ny).astype(int),0,ny-1);j=np.clip(((x-X[0])/(X[1]-X[0])*nx).astype(int),0,nx-1);o=np.argsort(v);G[i[o],j[o]]=v[o];return G
def fillnan(G,axis):
    G=np.moveaxis(G.copy(),axis,-1);n=np.arange(G.shape[-1])
    for i in np.ndindex(G.shape[:-1]):
        r=G[i];k=~np.isnan(r)
        if k.any():r[~k]=np.interp(n[~k],n[k],r[k])
    return np.moveaxis(G,-1,axis)
def bil(G,fy,fx):
    i=np.clip(fy.astype(int),0,G.shape[0]-2);j=np.clip(fx.astype(int),0,G.shape[1]-2);s,t=np.clip(fy-i,0,1),np.clip(fx-j,0,1);return G[i,j]*(1-s)*(1-t)+G[i+1,j]*s*(1-t)+G[i,j+1]*(1-s)*t+G[i+1,j+1]*s*t
def comps(R,n,pp):
    """the chains the edges R form: [their vertices]; pp: places of the vertices"""
    if not len(R):return []
    c=connected_components(sp.coo_matrix((np.ones(len(R)),(pp[R[:,0]],pp[R[:,1]])),shape=(n,n)))[1][pp];v=np.unique(R);return [v[c[v]==i] for i in np.unique(c[v])]
def shape(v,u,flare,pleat):
    """how much wider the leg is at the height v (0 hem..1 top): towards the hem, all but on its inside, and in folds"""
    w=np.sin(np.pi*u)**2;return (np.interp(v,*flare)*(.15+.85*w) if flare else 0)+(pleat[1]*np.clip(1-v/pleat[2],0,1)**.8*np.cos(2*np.pi*pleat[0]*u)*np.minimum(1,w*4) if pleat else 0)
def ride(e,sel,hem=None,ymap=None,radius=None,wide=0.,cut=None,depth=.12,thick=.012,gap=.009,layers=3,crotch=(.84,.97),flat=([.55,.80],[.45,.74]),zc=None,split=.93,hide=True,keepleg=False,top=.97,knee=.07,lining=.006,under=True,lift=(),ease=12,lay=.009,tint=None,orn=.13,ornscale=.85,level=True,snap=.045,cuts=(),sew=True,close=12,seamlen=.12,slits=True,fine=True,narrow=.25,strip=.45,lin=0.,plain=None,gusset=0.,bands=(),thin=True,utop=-.035,fit=30,sk=None,flare=None,pleat=None,dip=None,put=(),taper=.13,pieces_=True,shin=0.):
    """hem: new height of the lowest cloth (or ymap: heights old -> new); cut: cloth below this height (old) is taken off with a straight edge; wide: added to the radius;
    gap: distance between layers, depth, thick: how much of the folds stays; ease: rounds of evening out the folds; close: slits wider than this (degrees) are closed;
    flare: (places 0 hem..1 top, how much wider), pleat: (folds round the leg, depth, how far up 0..1), put: ((shape, piece, side 1 or -1, height, place round the leg 0..1: .25 front, .5 outside)) for ornaments;
    taper: over this height above the cut the cloth draws in until it lies on the trousers, so that there is no step;
    dip: (angles 0..180, how much higher the hem is there);
    sew: the seams and slits get faces of their own; hide: legs under the cloth are taken out; shin: but none of the leg below this height"""
    X_=np.stack([e.X['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]);sel=dict(sel);O_n=[]
    for n,k,h in cuts:trim(e,n,k,h)
    if orn:   # beads, flowers, coins: small pieces keep their shape and go with the cloth under them
        for n in list(sel):
            c=e.lodpieces(n);v=sel[n];P_=e.sh[n]['P0'];o=np.argsort(c[v]);v=v[o];b=np.flatnonzero(np.r_[True,np.diff(c[v])>0,True])
            G=[v[i:j] for i,j in zip(b[:-1],b[1:])];sm=[g for g in G if np.ptp(P_[g],axis=0).max()<orn and np.ptp(P_[g],axis=0).max()>.004]
            if sm and (len(sm)<len(G) or len(sel)>1):O_n+=[(n,g) for g in sm];sel[n]=np.setdiff1d(v,np.concatenate(sm))
    ids=[(n,v) for n,v in sel.items() if len(v)];P=np.concatenate([e.sh[n].get('Pc',e.sh[n]['P0'])[v] for n,v in ids]);sh=np.concatenate([np.full(len(v),i) for i,(n,v) in enumerate(ids)]);Pv=np.concatenate([v for n,v in ids]);cutv=np.zeros(len(P),bool)
    NL=5;FL=[];s0=0   # faces per detail level, in the numbers of the joined list
    for n,v in ids:
        ix=np.full(len(e.sh[n]['P0']),-1);ix[v]=np.arange(len(v))+s0;s0+=len(v);FL.append([(lambda g:g[(g>=0).all(1)&(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2])])(ix[f]) for f in lods(e,n)])
    FL=[np.concatenate([f[l] for f in FL if l<len(f)] or [np.zeros((0,3),int)]) for l in range(NL)];FA=np.concatenate(FL)
    if cut:cutv=P[:,1]<cut;P[cutv,1]=cut
    x,y,z=P.T;y0=np.percentile(y,.3);hem=y0 if hem is None else hem;ymap=ymap or ([y0,top],[hem,top]);side=np.where(x>=0,1,-1);h=np.arange(y0,top+.05,.05)
    if zc is None:   # the axis of the skirt: middle between its front and its back
        c=[]
        for a in h:
            k=np.abs(y-a)<.05;c.append((np.percentile(z[k],2)+np.percentile(z[k],98))/2 if k.sum()>8 else np.nan)
        zc=np.interp(y,h,gaussian_filter1d(fillnan(np.array([c]),1)[0],1.5,mode='nearest'))
    else:zc=np.interp(y,*zc) if isinstance(zc,tuple) else np.full(len(y),zc)
    r=np.hypot(x,z-zc);ang=np.degrees(np.arctan2(np.abs(x),z-zc));yl=y.copy()
    if level:   # the hem runs at one height all round
        for sd in(1,-1):
            k=side==sd;b=(ang/6).astype(int).clip(0,29);L_=np.full(30,np.nan)
            for i in range(30):
                m=k&(np.abs(b-i)<=1)
                if m.any() and y[m].min()<y0+.2*(top-y0)+.05:L_[i]=max(y[m].min(),y0)
            if np.isnan(L_).all():continue
            L_=gaussian_filter1d(fillnan(L_[None],1)[0],1,mode='nearest');l_=np.interp(ang[k]/6-.5,np.arange(30),L_);h_=np.maximum(l_+.02,y0+.45*(top-y0));yl[k]=np.where(y[k]<h_,y0+(y[k]-l_)*(h_-y0)/(h_-l_),y[k])
    y1=np.where(yl>ymap[0][-1],yl,np.interp(yl,*ymap));cross=(side[FA]==1).any(1)&(side[FA]==-1).any(1)
    t0=smooth(y1,crotch[1],crotch[0]);O_,U_={},{};RG={};d=np.zeros(len(P));u=np.zeros(len(P));kk=np.zeros(len(P));kl=np.zeros(len(P));NY=max(4,int((top-y0)/.04));ny=int((top-y0)/.02)+2;yi=((y-y0)/.02).astype(int).clip(0,ny-1);ai=(ang/4).astype(int).clip(0,45)
    bd=np.zeros(len(P),bool);bd[FA[cross]]=True
    for sd in(1,-1):
        k=np.flatnonzero(side==sd)
        if not len(k):continue
        G=bins(y[k],ang[k],r[k],NY,18,(y0,top),(0,180.01));G=fillnan(fillnan(G,1),0);G=maximum_filter(G,(1,3),mode='nearest');G=gaussian_filter1d(gaussian_filter1d(G,1,axis=0,mode='nearest'),1,axis=1,mode='nearest')
        RG[sd]=G;d[k]=np.clip(bil(G,(y[k]-y0)/(top-y0)*NY-.5,ang[k]/10-.5)-r[k],-.012,None);O=np.zeros((ny,46),bool)
        for l,F in enumerate(FL):
            f=F[(side[F]==sd).any(1)]
            if not len(f):continue
            G=np.zeros((ny,46,24),'f4');C=np.zeros((ny,46),np.int64);a_=np.where(side==sd,ang,-ang);a_=np.where(a_<-90,360+a_,a_);layers_(y,a_,d,f,G,C,.02,4.,y0,.008,.0015)
            q=np.intersect1d(k,f);kk[q],kl[q]=over_(G,C,d[q],yi[q],ai[q],.0015)
            if l==0:   # where there is cloth, in heights that run level with the hem
                fo=f[~((side[f]==1).any(1)&(side[f]==-1).any(1)&(t0[f]>split).any(1))];G=np.zeros((ny,46,24),'f4');C=np.zeros((ny,46),np.int64);layers_(yl,a_,d,fo,G,C,.02,4.,y0,.008,.0015);O=C>0
                for i in range(min(ny-1,8),0,-1):O[i-1]|=O[i]&(O[:i].sum(0)==0)
        # how much cloth there is up to each angle: slits count for nothing, so their edges meet
        W=np.zeros((ny,46))
        for i,o in enumerate(O):
            c=o.copy();j=0
            while j<46:   # narrow gaps are only folds or tears
                if o[j]:j+=1;continue
                m=j
                while m<46 and not o[m]:m+=1
                if (m-j)*4<=close and j>0 and m<46:c[j:m]=True
                j=m
            W[i]=c if c.sum()>5 else np.nan
        W=np.maximum(gaussian_filter1d(fillnan(W,0),1.2,axis=0,mode='nearest'),.02);W[:,45]=1e-6;U=np.concatenate([np.zeros((ny,1)),np.cumsum(W,1)],1);U/=U[:,-1:];O_[sd]=O;U_[sd]=U;u[k]=bil(U,(yl[k]-y0)/.02-.5,ang[k]/4)
    e.dbg=(O_,U_);u=u.clip(0,1);D=None
    nn=np.concatenate([(lambda N:N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12))(sum(vnormals(e.sh[n]['P0'],f) for f in lods(e,n)))[v] for n,v in ids]);In=(nn[:,0]*x+nn[:,2]*(z-zc))/np.maximum(r,1e-6)<-.25   # the inside of a cloth lies a little deeper
    from scipy.spatial import cKDTree
    fr=np.flatnonzero(~In)   # a lining right behind its cloth
    if len(fr) and In.any():dd,j=cKDTree(P[fr]).query(P[In],k=6);j=fr[j];kk[In]=np.maximum(kk[In],((dd<.012)&((nn[j]*nn[In][:,None]).sum(2)<-.4)).any(1))
    D=np.minimum(kk,layers)*gap+np.clip(d*depth,-.004,thick)+In*(0 if lay else lining)*(kk==0)
    t=smooth(y1,crotch[1],crotch[0]);gone=np.zeros(len(P),bool)
    # folds that double back are eased out: place round the leg and depth, evened over the mesh
    w_=np.unique(np.c_[P.round(5),sh,side,In],axis=0,return_inverse=True)[1].ravel();m_=w_.max()+1;cnt=np.bincount(w_);f=w_[FA[~cross]];pair=lambda f:np.concatenate([f[:,:2],f[:,1:],f[:,::2]]);g=pair(f);M=sp.csr_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,0]])),shape=(m_,m_));Pw=np.zeros((m_,3));Pw[w_]=P;M.sum_duplicates();c_=M.tocoo();M=sp.csr_matrix((1/np.maximum(np.linalg.norm(Pw[c_.row]-Pw[c_.col],axis=1),.002 if fine else 9),(c_.row,c_.col)),shape=(m_,m_));dg=np.asarray(M.sum(1)).ravel()
    E_=[];Rim=[]
    def back(F):   # faces of a lining or of the narrow strip that joins it to the cloth: the cloth ends where they begin
        n3=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o3=np.stack([P[F,0].mean(1),P[F,2].mean(1)-zc[F].mean(1)],1);q_=(n3[:,0]*o3[:,0]+n3[:,2]*o3[:,1])/np.maximum(np.linalg.norm(n3,axis=1)*np.linalg.norm(o3,axis=1),1e-12);I_=(In&(kk>0))[F].sum(1);return (I_==3)|(I_>0)&(q_<strip) if lay else np.zeros(len(F),bool)
    p_=np.unique(np.c_[P.round(5),sh,side],axis=0,return_inverse=True)[1].ravel();pp=np.zeros(m_,int);pp[w_]=p_   # the place, whichever way the cloth faces there
    for F in FL:
        c_=(side[F]==1).any(1)&(side[F]==-1).any(1)|back(F);g=np.sort(pair(w_[F[~c_]]),1);h_=np.sort(pp[g],1);g=g[h_[:,0]!=h_[:,1]];h_=h_[h_[:,0]!=h_[:,1]];_,i_,c=np.unique(h_@np.array([m_,1]),return_inverse=True,return_counts=True) if len(g) else (0,np.zeros(0,int),np.zeros(0));Rim.append(np.unique(g[c[i_.ravel()]==1],axis=0))
    b_=np.concatenate(Rim);lw_=1/np.maximum(np.linalg.norm(Pw[b_[:,0]]-Pw[b_[:,1]],axis=1),.002);Bm=sp.csr_matrix((np.r_[lw_,lw_],(np.r_[b_[:,0],b_[:,1]],np.r_[b_[:,1],b_[:,0]])),shape=(m_,m_));bn=np.asarray(Bm.sum(1)).ravel();rim=bn>0;fix=np.bincount(w_,bd)>0
    if snap:y1=np.where(rim[w_]&(y1<hem+snap),hem,y1);y1=np.maximum(y1,hem)
    def even(v,hold):
        V=np.bincount(w_,v)/cnt
        for _ in range(ease):
            Y=np.where(rim,(Bm@V)/np.maximum(bn,1e-9),(M@V)/np.maximum(dg,1e-9));V=np.where((dg>0)&~hold,V*.4+Y*.6,V)
        return V[w_]
    u=even(u,fix).clip(0,1);D=even(D,np.zeros(m_,bool))
    for n,k,h in lift:   # (shape, pieces, how much further out they lie)
        for i,(m,v) in enumerate(ids):
            if m in e.named(n):w=np.isin(e.pieces(m)[v],k);D[np.flatnonzero(sh==i)[w]]-=h
    # sewing: the edges on both sides of a slit or of the inside seam are brought together, height by height
    radius=radius or ([.17,.30,.50,.70,.86],[.130,.128,.124,.117,.112]);rad=np.interp(y1,*radius)+wide;e.radius=(radius[0],np.array(radius[1])+wide);zips=[];uw=np.bincount(w_,u)/cnt;Dw=np.bincount(w_,D)/cnt;yw=np.bincount(w_,y1)/cnt;sw=np.bincount(w_,side)/cnt;tw=np.bincount(w_,t)/cnt;rw=np.bincount(w_,rad)/cnt;hw=np.bincount(w_,sh)/cnt;ko=np.bincount(w_,kk)/cnt;aw=np.bincount(w_,ang)/cnt;ywo=np.bincount(w_,yl)/cnt;cl=[(lambda f:connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(m_,m_)))[1])(w_[F[~((side[F]==1).any(1)&(side[F]==-1).any(1))]]) for F in FL];rep=np.zeros(m_,int);rep[w_]=np.arange(len(P));nu,nD=uw.copy(),Dw.copy()
    u0_=u.copy();ch0=[]
    if sew:
        for l,R in enumerate(Rim):
            if not len(R):continue
            a,b=R.T;up=(np.abs(yw[a]-yw[b])>.6*np.minimum(np.abs(uw[a]-uw[b]),1)*2*np.pi*rw[a])&(tw[a]>.35)&(tw[b]>.35);R=R[up]
            if not len(R):continue
            f=w_[FL[l][~back(FL[l])]];f=f[~((sw[f]>0).any(1)&(sw[f]<0).any(1))];g=pair(f);k_=np.sort(g,1)@[m_,1];o_=np.argsort(k_);third=np.r_[f[:,2],f[:,0],f[:,1]][o_];z_=third[np.searchsorted(k_[o_],np.sort(R,1)@[m_,1]).clip(0,len(k_)-1)];a,b=R.T;dy=yw[b]-yw[a];es=uw[z_]-uw[a]-(uw[b]-uw[a])*np.divide(yw[z_]-yw[a],dy,out=np.full(len(a),.5),where=np.abs(dy)>1e-6);ch=[];es=np.sign(es)*np.minimum(np.abs(es),.05)
            for _ in range(3):   # one stray face does not turn an edge round
                nv=np.bincount(R.ravel(),es.repeat(2),m_)/np.maximum(np.bincount(R.ravel(),minlength=m_),1);es=.4*es+.6*nv[R].mean(1)
            es=np.where(es>=0,1,-1);ch=[]   # on which side of each edge its cloth lies
            for i,sg_ in [(i,sg_) for sg_ in(1,-1) for i in comps(R[es==sg_],m_,pp)]:
                v=i[np.argsort(yw[i])]
                oc=np.flatnonzero(cl[l]==cl[l][v[0]])
                if np.median([np.ptp(uw[oc[np.abs(yw[oc]-h_)<.03]]) for h_ in yw[v] if (np.abs(yw[oc]-h_)<.03).any()] or [0])<narrow:continue   # a narrow strip has nothing to close
                if yw[v[-1]]-yw[v[0]]<seamlen and not (min(uw[v].mean(),1-uw[v].mean())<.04 and yw[v[-1]]-yw[v[0]]>.05):continue
                b=(yw[v]*250).round();o=np.lexsort((sg_*uw[v],b));bb=b[o];hd=np.r_[0,np.flatnonzero(np.diff(bb))+1];e0=(sg_*uw[v])[o][hd][np.cumsum(np.r_[0,np.diff(bb)>0])];v=v[o][(sg_*uw[v])[o]-e0<.012];v=v[np.argsort(yw[v])]   # at each height only the very edge
                ch.append((v,sg_,sw[v[0]],hw[v[0]]))
            if l==0:ch0=ch
            for i,A in enumerate(ch):   # cloth of A lies at larger places (it begins here), that of B ends here
                if A[1]<0:continue
                best=None
                for j,Bc in enumerate(ch):
                    if Bc[1]>0 or Bc[2]*A[2]<0:continue
                    lo,hi=max(yw[A[0][0]],yw[Bc[0][0]]),min(yw[A[0][-1]],yw[Bc[0][-1]])
                    if hi-lo<.04:continue
                    s=np.linspace(lo,hi,12);ga=(np.interp(s,yw[A[0]],uw[A[0]])-np.interp(s,yw[Bc[0]],uw[Bc[0]])+.5)%1-.5;gd=np.abs(np.interp(s,yw[A[0]],Dw[A[0]])-np.interp(s,yw[Bc[0]],Dw[Bc[0]])).mean();q=np.abs(ga).mean()+gd*4+(A[3]!=Bc[3])*.02
                    om=O_[int(A[2])] if int(A[2]) in O_ else None;s0_=np.interp(s,yw[A[0]],ywo[A[0]]);aa,ab=np.interp(s,yw[A[0]],aw[A[0]]),np.interp(s,yw[Bc[0]],aw[Bc[0]]);open_=0. if om is None else np.mean([1. if a_-b_<16 else 1-om[int(np.clip((y_-y0)/.02,0,om.shape[0]-1)),int(b_/4)+2:max(int(a_/4)-1,int(b_/4)+3)].mean() for a_,b_,y_ in zip(aa,ab,s0_)])
                    if not slits and not (np.median(uw[A[0]])<.2 and np.median(uw[Bc[0]])>.8):continue
                    if hi-lo<.2 and np.abs(ga).mean()>.03:continue   # a short stray edge
                    if om is not None and (np.median(uw[A[0]])<.2)&(np.median(uw[Bc[0]])>.8):   # an over-skirt open in front of other cloth stays open
                        rw_=np.clip((s0_-y0)/.02,0,om.shape[0]-1).astype(int);cv=[om[k_,:int(a_/4)-1].mean() for k_,a_ in zip(rw_,aa) if a_>14]+[om[k_,int(b_/4)+2:45].mean() for k_,b_ in zip(rw_,ab) if b_<166]
                        if len(cv)>3 and np.mean(cv)>.4:continue
                    if (np.abs(ga).mean()<.09 or (open_>.7 and np.median(aa-ab)>8 and np.abs(ga).mean()<.35)) and q<(.14 if open_<.7 else .4) and (best is None or q/(hi-lo)**.5<best[0]):best=(q/(hi-lo)**.5,j,lo,hi)
                if best is None:continue
                _,j,lo,hi=best;Bv=ch[j][0];zips.append((l,A[0],Bv,lo,hi));inner=(np.median(uw[A[0]])<.15)&(np.median(uw[Bv])>.85)
                aA,aB=[np.interp(yw,yw[V],gaussian_filter1d(aw[V],1.5,mode='nearest')) for V in(A[0],Bv)];near=np.isin(cl[l],np.unique(cl[l][np.r_[A[0],Bv]]))&(sw*A[2]>0)&(yw>lo-.03)&(yw<hi+.06)&(yw<=max(yw[A[0][-1]],yw[Bv[-1]])+.06)
                for V,O_,e_ in((A[0],Bv,0.),(Bv,A[0],1.)):
                    s=V[(yw[V]>=lo-.03)&(yw[V]<=hi+.03)];oth=np.interp(yw[s],yw[O_],uw[O_]);nu[s]=e_ if inner else (uw[s]+oth)/2;nD[s]=(Dw[s]+np.interp(yw[s],yw[O_],Dw[O_]))/2
                    if not inner and V is A[0]:nu[s]-=.012;nD[s]+=.004   # one edge lies under the other
                    # the cloth next to the edge goes along, less and less
                    o_=np.argsort(yw[s]);s=s[o_];g=near&(((aw>=(aA+aB)/2) if not inner else (uw<.5))==(V is A[0]));g[s]=False;g=np.flatnonzero(g);dist=np.abs(uw[g]-np.interp(yw[g],yw[s],uw[s]));far=max(.22,2.2*np.abs(nu[s]-uw[s]).max(initial=0));fa=np.clip(1-dist/far,0,1)*np.clip((hi+.06-yw[g])/.06,0,1)
                    nu[g]+=fa*np.interp(yw[g],yw[s],nu[s]-uw[s]);nD[g]+=np.clip(1-dist/.08,0,1)*np.interp(yw[g],yw[s],nD[s]-Dw[s])
        nu=nu.clip(0,1)
        u=np.where(np.abs(nu[w_]-uw[w_])>0,nu[w_],u);D=np.where(np.abs(nD[w_]-Dw[w_])>0,nD[w_],D)
    lo=y1.min();gone=np.zeros(len(y1),bool);hold=np.zeros(len(y1),bool)
    if plain and sk and pieces_ and not isinstance(plain[0],tuple):   # belts, pouches, knots and tails: they stay whole or go whole, none of them is cut through
        for i,(n,v) in enumerate(ids):
            j=np.flatnonzero(sh==i);pc=e.pieces(n)[v];Q=e.sh[n]['P0'][v]
            for k in np.unique(pc):
                w=pc==k;x=np.ptp(Q[w],axis=0);b=y1[j[w]]<plain[0]
                if not b.any() or b.all() or not (max(x[0],x[2])<.2 or x[1]<.17):continue
                if b.mean()>.35:gone[j[w]]=True;y1[j[w]]=np.maximum(y1[j[w]],plain[0])
                else:hold[j[w]]=True
    if plain:   # below plain[0] (on the side plain[1], 0: both; of the pieces plain[2], or where plain[2](e,shape) is true) only the plain trousers are left; the cloth ends there with a straight edge
        for pl in (plain if isinstance(plain[0],tuple) else (plain,)):
            m=(y1<pl[0])&((t>.3)|(y1<crotch[0]-.05)|(pl[0]>.92))&((side==pl[1])|(pl[1]==0))
            if len(pl)>2:m&=np.concatenate([pl[2](e,n)[v] if callable(pl[2]) else np.isin(e.pieces(n)[v],pl[2]) for n,v in ids])
            m&=~hold;y1=np.where(m,pl[0],y1);gone|=m
    if gusset:   # the inside of the legs is a strip of the plain trousers, which ends in a point at the crotch; the cloth ends beside it with a straight edge
        g_=gusset*smooth(y1,crotch[0]+.02,crotch[0]-.12);m=(t>.6)&(g_>.004)&((u<g_)|(u>1-g_));u=np.where(m,np.where(u<.5,g_,1-g_),u);gone|=m
    for sd,ua_,ub_,h_ in bands:   # the same for a strip somewhere else round the leg, up to the height h_ (an old slit)
        m=(t>.6)&((side==sd)|(sd==0))&(u>ua_)&(u<ub_)&(y1<h_);u=np.where(m,np.where(u<(ua_+ub_)/2,ua_,ub_),u);gone|=m
    vf=lambda y_:np.clip((y_-lo)/(crotch[1]+utop-lo),0,1);a=2*np.pi*u;R=rad-D+shape(vf(y1),u,flare,pleat);cx,cz=[np.interp(y1,X_[:,1],X_[:,i]) for i in(0,2)];c=-np.cos(a);fl=np.interp(y1,*flat);nx=cx+R*np.where(c<0,c*fl,c);nz=cz+R*np.sin(a)
    W=P*(1-t[:,None])+np.stack([side*np.maximum(nx,.002),y1,nz],1)*t[:,None];W[:,1]=y1
    gn={l:[] for l in range(9)};up=smooth(y1,.80,.95);dn=smooth(y1,X_[1,1]+knee,X_[1,1]-knee) if lo<X_[1,1]-.05 else np.zeros(len(y1));s0=0
    for n,v in ids:
        g=slice(s0,s0+len(v));q=e.sh[n];q['P'][v]=W[g];k=side[g];w={'Jnt_C_Hip':up[g]}
        for sd,E1 in((1,'L'),(-1,'R')):
            nm=next(j for j in('Jnt_%s_Leg1Twist'%E1,'Jnt_%s_Leg1'%E1,'Jnt_%s_Hip'%E1) if j in e.pal);w[nm]=(k==sd)*(1-up[g])*(1-dn[g])
            if 'Jnt_%s_Leg2'%E1 in e.pal:w['Jnt_%s_Leg2'%E1]=(k==sd)*(1-up[g])*dn[g]
        m=y1[g]<crotch[1];e.weigh(n,v[m],{a_:b_[m] for a_,b_ in w.items()});q['drop'][v]=np.where(q['drop'][v]==9,9,np.where(t[g]>split,k,0));q['done'][v]=True
        for l,f in enumerate(lods(e,n)):
            c_=np.full(len(q['P0']),-1);c_[v]=np.arange(len(v))+s0;f=c_[f];ok=(f>=0).all(1);f=np.where(ok[:,None],f,0);x=np.zeros(len(f),bool)
            if cut:x|=cutv[f].all(1)   # below the cut
            x|=gone[f].all(1)|((np.abs(side[f].sum(1))<3)&(y1[f]<crotch[0]-.05).all(1))   # and nothing hangs from one leg to the other
            if under:x|=((kl>0)&(t>.3))[f].all(1)   # wholly under other cloth
            if lay:   # the lining, and the narrow strips between it and the cloth
                b_=(In&(kk>0)&(t>lin))[f].sum(1);w3=W[f];n3=np.cross(w3[:,1]-w3[:,0],w3[:,2]-w3[:,0]);n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12;o3=w3.mean(1);o3=np.stack([o3[:,0]-np.sign(o3[:,0])*np.interp(o3[:,1],X_[:,1],X_[:,0]),0*o3[:,0],o3[:,2]-np.interp(o3[:,1],X_[:,1],X_[:,2])],1);o3/=np.linalg.norm(o3,axis=1,keepdims=True)+1e-9
                x|=(b_==3)|((b_>0)&((n3*o3).sum(1)<strip+.05))
            e.lose(n,l,x&ok);gn[l].append(f[ok&~x])
        s0+=len(v)
    if O_n:
        ok=np.flatnonzero((kk==0)&~In);tr=cKDTree(np.c_[P[ok],side[ok]*.3]);oz=np.argsort(y);zs=(y[oz],zc[oz])
        pcs={n:e.pieces(n) for n in {n for n,_ in O_n}}
        for n,g in O_n:
            q=e.sh[n];c=q['P0'][g].mean(0);sd=1 if c[0]>=0 else -1;j=ok[tr.query(np.r_[c,sd*.3])[1]]
            at_=next((x for x in put if n in e.named(x[0]) and pcs[n][g[0]]==x[1]),None)
            if not at_ and (gone[j] or (abs(c[0])<.02 and t[j]>.5) or any(len(pl)<3 and pl[1] in(0,sd) and y1[j]+c[1]-y[j]<pl[0] and t[j]>.3 for pl in((plain if isinstance(plain[0],tuple) else (plain,)) if plain else ()))):e.hide(n,g);continue   # nothing hangs from the plain trousers
            z0=np.interp(c[1],*zs);rc=np.hypot(c[0],c[2]-z0);ag=np.degrees(np.arctan2(abs(c[0]),c[2]-z0));q1=lambda G,b_,c_:float(bil(G,np.array([b_]),np.array([c_]))[0]);yy=float(max(y1[j]+c[1]-y[j],hem+.02));t_=float(smooth(np.array([yy]),crotch[1],crotch[0])[0])
            uu=q1(U_[sd],(yl[j]+c[1]-y[j]-y0)/.02-.5,ag/4) if sd in U_ else .5;out_=np.clip(rc-q1(RG[sd],(c[1]-y0)/(top-y0)*NY-.5,ag/10-.5),0,.015) if sd in RG else 0;sd,yy,uu=at_[2:] if at_ else (sd,yy,uu);t_=1. if at_ else t_;R_=np.interp(yy,*e.radius)+.004+out_+(.012 if at_ else 0)+shape(vf(yy),uu,flare,pleat);a_=2*np.pi*uu;cx,cz=[np.interp(yy,X_[:,1],X_[:,i]) for i in(0,2)];cc=-np.cos(a_);cc*=np.interp(yy,*flat) if cc<0 else 1
            G_=np.array([sd*(cx+R_*cc),yy,cz+R_*np.sin(a_)]);out0=np.degrees(np.arctan2(c[2]-z0,c[0]));out1=np.degrees(np.arctan2(np.sin(a_),sd*cc));r_=np.radians(((out1-out0+180)%360-180)*t_);sc=1-(1-ornscale)*t_;p=(q['P0'][g]-c)*sc;C_=(c+[0,yy-c[1],0])*(1-t_)+G_*t_
            q['P'][g]=C_+np.stack([p[:,0]*np.cos(r_)-p[:,2]*np.sin(r_),p[:,1],p[:,0]*np.sin(r_)+p[:,2]*np.cos(r_)],1);hi=float(smooth(np.array([yy]),.80,.95)[0]);lw=float(smooth(np.array([yy]),X_[1,1]+knee,X_[1,1]-knee)[0]) if lo<X_[1,1]-.05 else 0;E1='L' if sd>0 else 'R';nm=next(j_ for j_ in('Jnt_%s_Leg1Twist'%E1,'Jnt_%s_Leg1'%E1,'Jnt_%s_Hip'%E1) if j_ in e.pal);one=np.ones(len(g))
            w={'Jnt_C_Hip':one*hi,nm:one*(1-hi)*(1-lw)}
            if 'Jnt_%s_Leg2'%E1 in e.pal:w['Jnt_%s_Leg2'%E1]=one*(1-hi)*lw
            if yy<crotch[1]:e.weigh(n,g,w)
            else:q['P'][g]=q['P0'][g]
    if hide:
        """legs under the cloth go, where the cloth covers them all round and a hand's breadth further down"""
        def cell(p,sd):
            cx,cz=[np.interp(p[:,1],X_[:,1],X_[:,i]) for i in(0,2)];return np.clip((p[:,1]*40).astype(int),0,59),((np.degrees(np.arctan2(p[:,2]-cz,p[:,0]*sd-cx))+180)/20).astype(int)%18
        O=np.zeros((2,60,18),bool);F=FL[0];fs=F[~((side[F]==1).any(1)&(side[F]==-1).any(1)&(t[F]>split).any(1))];c_=np.stack(np.meshgrid(*[np.arange(9)/8]*2),-1).reshape(-1,2);c_=c_[c_.sum(1)<=1];c_=np.c_[c_,1-c_.sum(1)];S_=np.einsum('ij,fjk->fik',c_,W[fs]).reshape(-1,3)
        for i,sd in enumerate((1,-1)):p=S_[S_[:,0]*sd>-.01];a_,b_=cell(p,sd);O[i,a_,b_]=True
        O|=np.roll(O,1,2)&np.roll(O,-1,2);O[:,33:]=True
        if lay:O[:,max(0,int(np.ceil((max(lo,hem)+.01)*40))):]=True
        low=O.copy()
        for k in(() if lay else (1,2)):low[:,k:]&=O[:,:-k]
        for k in e.sh:
            if 'hadow' in k:continue
            q=e.sh[k];on=(e.on(k,LEG)>.5)&(q['P0'][:,1]>lo+(.02 if lay else .05))&(q['P0'][:,1]<.94)&~q['done']
            if not('Body' in k or 'Gradation' in k):
                if keepleg:continue
                on&=e.on(k,r'Leg[12]|Knee')>.5
                if lay:   # what lay well inside the skirt
                    pk=q['P0'];zk=pk[:,2]-np.interp(pk[:,1],np.sort(y),zc[np.argsort(y)]);rk=np.hypot(pk[:,0],zk);gk=np.degrees(np.arctan2(np.abs(pk[:,0]),zk));o_=np.zeros(len(pk),bool)
                    for sd in RG:m=(pk[:,0]>=0)==(sd==1);o_[m]=bil(RG[sd],(pk[m,1]-y0)/(top-y0)*NY-.5,gk[m]/10-.5)-rk[m]>.012
                    on|=o_&(pk[:,1]>lo+.02)&(pk[:,1]<.97)&~q['done']&(np.abs(pk[:,0])<.35)&(e.on(k,'Arm|Hand|Finger|Wrist|Elbow')<.2)
            if lay and ('Body' in k or 'Gradation' in k):on|=(q['P0'][:,1]>lo+.02)&(q['P0'][:,1]<.93)&(np.abs(q['P0'][:,0])<.3)&(e.on(k,'Arm|Hand|Finger|Wrist|Elbow')<.2)
            v=np.flatnonzero(on);p=q['P0'][v];h_=np.zeros(len(v),bool)
            for i,sd in enumerate((1,-1)):m=(p[:,0]>=0)==(sd==1);a_,b_=cell(p[m],sd);h_[m]=low[i,a_,b_]
            h_&=p[:,1]>shin;e.cover(k,v[h_] if 'Gradation' not in k else v)   # the shading on the legs goes with them
    if lay:   # a skirt that is closed inside has a point between the legs, held by both of them: it would stay as a spike
        for n in {m for m,v in ids}:
            q=e.sh[n];z=(np.abs(q['P0'][:,0])<.02)&(q['P0'][:,1]<crotch[0]-.08)&(e.on(n,LEG)>.5)
            for l,f in enumerate(lods(e,n)):e.lose(n,l,z[f].any(1))
    if lay:underlay(e,ids,FL,side,u,y1,D,In,kk,t,rad,W,P,X_,flat,crotch,hem,knee,tint,lay,lo,np.concatenate(gn[0]) if thin else None,utop,fit,sk,flare,pleat,dip,plain[0] if plain and not isinstance(plain[0],tuple) and taper else None)
    if lay and sk and plain and taper and getattr(e,'seat',None) is not None:flush(e,ids,W,y1,In,plain,taper,O_n)
    e.uy=dict(u0=u0_,u=u,y=y1,D=D,F=FL[0],side=side,back=back(FL[0]),kk=kk,In=In,rim=rim[w_],sh=sh,ch=[(len(v),round(float(yw[v].min()),2),round(float(yw[v].max()),2),round(float(uw[v].mean()),2),int(g),int(z_)) for v,g,z_,_ in ch0])
    e.zips=[(l,len(a),len(b),round(float(lo_),2),round(float(hi_),2),round(float(np.median(uw[a])),2),int(np.sign(sw[a[0]]))) for l,a,b,lo_,hi_ in zips if l==0]
    return lo
def texel(e,cache={}):
    import bntxtex as T;from capesim import mpath
    k=p=str(getattr(e,'path',None) or mpath(e.m))   # by the file: an id() comes back for the next model of a batch
    if k not in cache:
        d,t=T.textures(p);n=[x for x in t if x.endswith('_BC') and 'Acc' not in x and 'Body' not in x];cache[k]=T.rgb(t[next((x for x in n if x==e.m+'_BC'),n[0])])[::2,::2,:3].astype(float)
    return cache[k]
def underlay(e,ids,FL,side,u,y1,D,In,KK,t,rad,W,P,X_,flat,crotch,hem,knee,tint,gap,lo,left,utop=-.035,fit=30,sk=None,flare=None,pleat=None,dip=None,cutat=None):
    """plain trousers right under the cloth, both legs and the seat in one closed surface, so that no slit, seam or crotch can show what is below. They are made of
    vertices and faces that went, in every detail level, and have the colour of the cloth (tint: a place, x y z in the source, whose colour they take, or a colour 0..255)"""
    # a plain spot of the cloth: the colour most of the outside has, where it is even
    T=texel(e);H_,W_=T.shape[:2];sh=np.concatenate([np.full(len(v),i) for i,(m,v) in enumerate(ids)]);vv=np.concatenate([v for m,v in ids]);uv=np.concatenate([e.sh[m]['uv'][v] for m,v in ids])
    f=FL[0];ar=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1);wt=np.bincount(f.ravel(),ar.repeat(3),len(P))*(~In&((y1 if (y1<.96).any() else P[:,1])<.96));out=np.flatnonzero(wt>0)
    if len(out)<50:wt=np.bincount(f.ravel(),ar.repeat(3),len(P));out=np.flatnonzero(wt>0)
    def at(uv,k=5):
        i=((uv[:,1]%1)*H_).astype(int);j=((uv[:,0]%1)*W_).astype(int);return np.stack([T[(i+a)%H_,(j+b)%W_] for a in(-k,0,k) for b in(-k,0,k)],1)
    c=at(uv[out]);dev=np.abs(c-c[:,4:5]).max((1,2))
    if tint is not None and max(tint)>2 and np.abs(c[:,4]-tint).max(1).min()>30:out=np.arange(len(P));c=at(uv);dev=np.abs(c-c[:,4:5]).max((1,2))   # that colour is on none of the outside
    if tint is not None and max(tint)>2:src=out[(dev*.5+np.abs(c[:,4]-tint).sum(1)).argmin()]
    elif tint is not None:src=out[((P[out]-tint)**2).sum(1).argmin()]
    else:h_=(c[:,4]//24).astype(int)@[1,16,256];w_=np.bincount(h_,wt[out]*(dev<30)+1e-9*wt[out]);k=h_==w_.argmax();mid=np.median(c[k,4],0);src=out[np.where(k,dev+np.abs(c[:,4]-mid).max(1),999).argmin()]
    suv=uv[src];mat=sk.mat if sk else ids[0][0].split('__')[-1];don={m:lods(e,m) for m in e.sh if m.endswith('__'+mat) and 'hadow' not in m and '_i0' in e.S[m][0] and e.S[m][0]['_i0'][0]!=0x302 and e.S[m][0].get('_w0',(0,))[0] in(0x519,0x518,0x517)}
    # how deep the cloth lies at each height and angle
    sel_=dict(ids);y0=max(lo,hem)+.004;top=crotch[1]+utop;ok=(t>.3)&~In|(t>.3)&(KK==0);
    fk=FL[0];fk=fk[ok[fk].all(1)&(np.abs(side[fk].sum(1))==3)];b_=np.stack(np.meshgrid(*[np.arange(7)/6]*2),-1).reshape(-1,2);b_=b_[b_.sum(1)<=1];b_=np.c_[b_,1-b_.sum(1)];S_=np.einsum('ij,fjk->fik',b_,W[fk]).reshape(-1,3)   # the middle of a wide face lies deeper than its corners
    cx,cz=[np.interp(S_[:,1],X_[:,1],X_[:,i]) for i in(0,2)];dx=np.abs(S_[:,0])-cx;dx=np.where(dx<0,dx/np.interp(S_[:,1],*flat),dx);dz=S_[:,2]-cz;us_=(np.arctan2(dz,-dx)/(2*np.pi))%1;Ds=np.interp(S_[:,1],*e.radius)-np.hypot(dx,dz);m=(S_[:,1]>=y0-.01)&(S_[:,1]<crotch[0])&(Ds<.05)
    G=bins(np.r_[y1[ok],S_[m,1]],np.r_[u[ok],us_[m]],np.r_[D[ok],Ds[m]],20,12,(y0,top),(0,1.0001));G=np.where(np.isnan(G),0,G);G=maximum_filter(G,3,mode='nearest');G=gaussian_filter1d(gaussian_filter1d(G,.8,axis=0,mode='nearest'),.8,axis=1,mode='nearest')
    # where the cloth lies closed over them they are left out, so that they cannot come through it at a bent knee
    cov=None
    if not getattr(e,"nocov",False) and (left is not None):
        cov=np.zeros((2,140,72),bool);z_=np.stack(np.meshgrid(*[np.arange(11)/10]*2),-1).reshape(-1,2);z_=z_[z_.sum(1)<=1];z_=np.c_[z_,1-z_.sum(1)];S_=np.einsum('ij,fjk->fik',z_,W[left]).reshape(-1,3);cx,cz=[np.interp(S_[:,1],X_[:,1],X_[:,i]) for i in(0,2)];ua=(np.arctan2(S_[:,2]-cz,cx-np.abs(S_[:,0]))/(2*np.pi))%1
        cov[(S_[:,0]<0).astype(int),np.clip((S_[:,1]*100).astype(int),0,139),(ua*72).astype(int)%72]=True;pad=np.pad(cov,((0,0),(0,0),(4,4)),mode='wrap');pad=np.stack([binary_erosion(binary_closing(x,np.ones((3,3))),np.ones((5,3))) for x in pad]);cov=pad[:,:,4:-4]
    up_=(y1>crotch[0]-.06)&~In;r_=np.hypot(W[:,0],W[:,2]);an=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]))
    made=[]
    for l in range(max(len(x) for x in don.values())):
        best=None;cand=[]
        for m,lf in don.items():
            if l>=len(lf):continue
            _,nv,L=e.S[m];f=lf[l];nz=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2]);f=f[nz];k=e.kept(m,l)[nz];use=np.zeros(nv,bool);use[f[k]]=True;end=L[l+1][2] if l+1<len(L) else nv;free=np.arange(L[l][2],end);free=free[~use[free]];room=len(lf[l])-int(k.sum())
            cand.append((min(room,2*len(free)),m,free,room))
        cand.sort(key=lambda x:-x[0]);
        if getattr(e,'spare',None) and (l<3 or len(cand[0][2])-e.spare[min(l,4)][0]>=160):sv,sf=e.spare[min(l,4)];c_=cand[0];cand[0]=(max(c_[0]-max(2*sv,sf),0),c_[1],c_[2][:max(len(c_[2])-sv,0)],c_[3]-sf);cand.sort(key=lambda x:-x[0])   # room for what is laid over them (over.py); far away the trousers come first
        _,n,free,room=cand[0];q=e.sh[n];q.setdefault('add',{});q.setdefault('newn',{});own=int(sel_.get(n,np.zeros(1,int))[0])
        if sk:   # with the skirt's own pattern (skin.py)
            sk.hip=((crotch[0]-y0)/(top-y0),(min(crotch[1],top)-y0)/(top-y0)) if (cutat or 1)>.90 else (2,3)
            form=lambda Y,U:shape((Y-y0)/(top-y0),U,flare,pleat)
            area=[np.ptp([c[0] for c in x[1]])*np.ptp([c[1] for c in x[1]]) for x in sk.paint];every=sk.paint;grids=((48,36),(40,32),(36,28),(32,24),(28,20),(24,16),(20,13),(16,11),(12,8),(8,6),(8,5),(4,4));fine_=(6,7,7,8,9)[min(l,4)]
            # as fine as it fits; where there is little room the smallest panels go first, then the evenness. The two legs may be in two shapes
            tries=[(g,0) for g in grids[:fine_+1]]+[(g,a) for a in((.8,3,8,30) if every else ()) for g in grids[max(fine_-2,0):fine_+2]]+[(g,a) for g in grids[fine_+1:] for a in((0,.8,3,8,30,170) if every else (0,))]
            for (nu,ny),amin in tries:   # a row of points at the front, the outside and the back of the leg
                sk.paint=[x for x,a in zip(every,area) if a>=amin]
                if amin and len(sk.paint)==sum(a>=amin*.27 for a in area) and amin!=.8:continue
                if 2*(nu+1)*(ny+1)*1.02>sum(len(x[2]) for x in cand[:2]) or 4*nu*ny>sum(x[3] for x in cand[:2]):continue
                ys=np.linspace(y0,top,ny+1);cr=int(np.argmin(np.abs(ys-(crotch[0]-.004))));ys[cr]=crotch[0]-.004;Y,U=np.meshgrid(ys,np.arange(nu+1)/nu,indexing='ij');n1=nu+1;tt=smooth(Y,crotch[1],crotch[0])
                d=bil(G,(Y.ravel()-y0)/(top-y0)*20-.5,U.ravel()*12-.5).reshape(Y.shape)*np.interp(Y,[y0,y0+.05],[.9,1])+gap*np.interp(Y,[y0,y0+.05],[.4,1]);gt=gap+(.045 if utop<=0 else .012 if fit<50 else 0)*smooth(ys,.82,.93)
                rr=np.interp(Y,*e.radius)-d+form(Y,U);a=2*np.pi*U;cx,cz=[np.interp(Y,X_[:,1],X_[:,i]) for i in(0,2)];c=-np.cos(a);fl=np.interp(Y,*flat);N=np.stack([np.maximum(cx+rr*np.where(c<0,c*fl,c),.002),Y+(np.interp(U*180,*dip)*np.clip(1-(Y-y0)/.3,0,1) if dip else 0),cz+rr*np.sin(a)],-1);Z=np.zeros_like(N);ang=U*180
                last=None
                for i in range(ny+1):
                    m=up_&(np.abs(y1-ys[i])<.03)
                    if tt[i,0]>=1 or m.sum()<10 and last is None:Z[i]=N[i];continue
                    if m.sum()<10:Z[i]=last+[0,ys[i]-last[0,1],0];continue   # no cloth to go by up here: straight up, not two tubes
                    zc=(np.percentile(W[m,2],2)+np.percentile(W[m,2],98))/2;am=np.degrees(np.arctan2(np.abs(W[m,0]),W[m,2]-zc));rm=np.hypot(W[m,0],W[m,2]-zc);b=np.array([np.percentile(rm[np.abs(am-x)<15],8 if utop<=0 else fit) if (np.abs(am-x)<15).any() else np.nan for x in np.arange(0,181,15)]);b=fillnan(b[None],1)[0]
                    r1=np.interp(ang[i],np.arange(0,181,15),b)-gt[i]
                    if cutat:   # the hips go on from the outline of the two legs, neither pinched nor puffed out
                        c0=int(np.argmin(np.abs(ys-(crotch[0]-.03))));hw=N[c0,:,0].max();hd=np.ptp(N[c0,:,2])/2;w=np.radians(ang[i]);el=1/np.sqrt((np.sin(w)/hw)**2+(np.cos(w)/hd)**2);h_=float(smooth(np.array([ys[i]]),crotch[0]-.03,1.02)[0]);r0=np.interp(ang[i],np.arange(0,181,15),b)-gap;r1=np.clip(r0,el*(.97-.10*h_),el*(1.02-.02*h_));zc=zc*h_+(1-h_)*(N[c0,:,2].min()+N[c0,:,2].max())/2
                    Z[i]=np.stack([np.maximum(r1*np.sin(np.radians(ang[i])),.001),np.full(n1,ys[i]),zc+r1*np.cos(np.radians(ang[i]))],-1);last=Z[i]
                N=Z*(1-tt[...,None])+N*tt[...,None];idx=np.arange((ny+1)*n1).reshape(ny+1,n1);N[cr:,0,0]=N[cr:,-1,0]=0;
                if cutat:   # the outline the cloth has to meet; above it the trousers go in under the cloth
                    if l==0:i=int(np.argmin(np.abs(ys-cutat)));e.seat=N[i].copy()
                    zm=(N[:,0,2]+N[:,-1,2])/2;rl=np.hypot(N[...,0],N[...,2]-zm[:,None]);k_=1-.016*smooth(ys,cutat-.004,cutat+.02)[:,None]/np.maximum(rl,.05);N[...,0]*=k_;N[...,2]=zm[:,None]+(N[...,2]-zm[:,None])*k_
                grid_=(ys,N.copy(),cutat or top)
                mid=np.zeros((ny+1,n1),bool);mid[cr:,0]=mid[cr:,-1]=True;mid=mid.ravel();T_=[]
                for i in range(ny):
                    for j in range(nu):T_+=[(idx[i,j],idx[i+1,j],idx[i+1,j+1]),(idx[i,j],idx[i+1,j+1],idx[i,j+1])]
                T_=np.array(T_);keep_=np.ones(len(T_),bool);yy=Y.ravel();uu=U.ravel()
                sides=[];tot=0
                for s_,sd in enumerate((1,-1)):
                    k=keep_
                    if cov is not None and l<3:
                        b3=np.stack(np.meshgrid(*[np.arange(6)/5]*2),-1).reshape(-1,2);b3=b3[b3.sum(1)<=1];b3=np.c_[b3,1-b3.sum(1)];y3=yy[T_]@b3.T;u3=uu[T_]@b3.T;k=~((y3.min(1)>y0+.05)&(y3.max(1)<crotch[0]-.02)&cov[s_][np.clip((y3*100).astype(int),0,139),np.clip((u3*72).astype(int),0,71)].all(1))
                    Pn=N.reshape(-1,3).copy();Pn[:,0]*=sd;wl=np.arange(len(Pn));wl[idx[:cr+1,-1]]=idx[:cr+1,0];nn=vnormals(Pn,wl[T_])[wl]
                    nn[mid,0]=0   # the two halves meet in the middle, in front and behind, above the crotch
                    nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12);(I_,t_),c_,uv_,F_=skin_mesh(sk,sd,(yy-y0)/(top-y0),uu*180,T_[k]);mix=lambda M:(M[I_]*t_[...,None]).sum(1)
                    sides.append((mix(Pn),mix(nn),uv_,F_,I_,t_));tot+=len(I_)
                fits=lambda x,c:len(x[0])<=len(c[2]) and len(x[3])<=c[3]
                if tot<=len(free) and sum(len(x[3]) for x in sides)<=room:into=[cand[0],cand[0]];break
                if len(cand)>1 and fits(sides[0],cand[0]) and fits(sides[1],cand[1]):into=[cand[0],cand[1]];break
                if len(cand)>1 and fits(sides[1],cand[0]) and fits(sides[0],cand[1]):into=[cand[1],cand[0]];break
            else:sk.paint=every;print(n,'level',l,'no room for the trousers below:',len(free),'vertices',room,'faces');continue
            if l==0:e.grid=grid_;e.own={m:int(v[0]) for m,v in sel_.items() if len(v)}
            sk.paint=every;o=0;F=[];ot=[]
            for s_,(p_,nn,uv_,F_,I_,t_) in enumerate(sides):
                if s_ and into[1] is not into[0]:o=0
                _,n,free,room=into[s_];q=e.sh[n];q.setdefault('add',{});q.setdefault('newn',{});own=int(sel_.get(n,np.zeros(1,int))[0]);w=free[o:o+len(p_)];o+=len(p_);ot.append((n,q,own,w));ctr=p_-np.stack([np.sign(p_[:,0])*np.interp(p_[:,1],X_[:,1],X_[:,0]),p_[:,1],np.interp(p_[:,1],X_[:,1],X_[:,2])],1);m=p_[:,1]<crotch[0]-.05;m=m if m.any() else np.ones(len(p_),bool);sg=np.sign(np.median((nn*ctr).sum(1)[m])) or 1;q['P'][w]=p_;q['uv'][w]=np.clip(uv_,0,1);q['newn'].update(zip(w.tolist(),nn*sg));F.append(w[F_] if sg>0 else w[F_][:,::-1])
                yy=p_[:,1];hi=smooth(yy,.80,.95);dn=smooth(yy,X_[1,1]+knee,X_[1,1]-knee) if lo<X_[1,1]-.05 else np.zeros(len(yy));E1='LR'[s_];nm=next(j for j in('Jnt_%s_Leg1Twist'%E1,'Jnt_%s_Leg1'%E1,'Jnt_%s_Hip'%E1) if j in e.pal);ww={'Jnt_C_Hip':hi,nm:(1-hi)*(1-dn)}
                if 'Jnt_%s_Leg2'%E1 in e.pal:ww['Jnt_%s_Leg2'%E1]=(1-hi)*dn
                o_=next(j for j in('Jnt_%s_Leg1Twist'%'RL'[s_],'Jnt_%s_Leg1'%'RL'[s_],'Jnt_%s_Hip'%'RL'[s_]) if j in e.pal);h_=.5*(mid[I_]|(t_<1e-6)).all(1)*ww[nm];ww[nm]=ww[nm]-h_;ww[o_]=h_   # and hang on both legs alike there
                e.weigh(n,w,ww)
            for (n,q,own,w),f_ in zip(ot,F):q['add'][l]=[tuple(x) for x in f_]+q['add'].get(l,[]);q.setdefault('newsrc',{}).update({int(x):int(own) for x in w});q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),w);q['drop'][w]=9;q['done'][w]=True
            made.append((ot[0][0][7:].split('__')[0]+('' if ot[0][0]==ot[1][0] else '+'+ot[1][0][7:].split('__')[0]),nu,ny,amin,tot));continue
        for nu,ny in((24,20),(20,16),(16,12),(12,9),(10,7),(8,6),(8,5),(6,5),(6,4),(5,4)):
            V=2*(nu*(ny+1)+0);
            if V<=len(free) and 4*nu*ny+4*ny+4<=room:break
        else:print(n,'level',l,'no room for the trousers below:',len(free),'vertices',room,'faces');continue
        ys=np.linspace(y0,top,ny+1)
        cr=int(np.argmin(np.abs(ys-(crotch[0]-.004))));ys[cr]=crotch[0]-.004;us=np.arange(nu)/nu   # the column at 0 is the inside seam; above the crotch it opens into the front and the back
        Y,U=np.meshgrid(ys,us,indexing='ij');tt=smooth(Y,crotch[1],crotch[0]);d=bil(G,(Y.ravel()-y0)/(top-y0)*20-.5,U.ravel()*12-.5).reshape(Y.shape)*np.interp(Y,[y0,y0+.05],[.9,1])+gap*np.interp(Y,[y0,y0+.05],[.4,1]);gt=gap+(.045 if utop<=0 else .012 if fit<50 else 0)*smooth(ys,.82,.93)
        rr=np.interp(Y,*e.radius)-d;a=2*np.pi*U;cx,cz=[np.interp(Y,X_[:,1],X_[:,i]) for i in(0,2)];c=-np.cos(a);fl=np.interp(Y,*flat);nx=np.maximum(cx+rr*np.where(c<0,c*fl,c),.002);nz=cz+rr*np.sin(a);N=np.stack([nx,Y,nz],-1)
        # the seat: the skirt's own round form above the crotch, a little inside
        Z=np.zeros_like(N);ang=U*180
        for i in range(ny+1):
            m=up_&(np.abs(y1-ys[i])<.03)
            if tt[i,0]>=1 or m.sum()<10:Z[i]=N[i];continue
            zc=(np.percentile(W[m,2],2)+np.percentile(W[m,2],98))/2;am=np.degrees(np.arctan2(np.abs(W[m,0]),W[m,2]-zc));rm=np.hypot(W[m,0],W[m,2]-zc);b=np.array([np.percentile(rm[np.abs(am-x)<15],8 if utop<=0 else fit) if (np.abs(am-x)<15).any() else np.nan for x in np.arange(0,181,15)]);b=fillnan(b[None],1)[0]
            r1=np.interp(ang[i],np.arange(0,181,15),b)-gt[i];Z[i]=np.stack([r1*np.sin(np.radians(ang[i])),np.full(nu,ys[i]),zc+r1*np.cos(np.radians(ang[i]))],-1)
        # u runs 0..1 but the last column stops short of the back middle; above the crotch the back is closed with faces of its own
        N=Z*(1-tt[...,None])+N*tt[...,None] if (tt<1).any() else N
        ids_=free[:V].reshape(2,ny+1,nu);F=[]
        for s_,sd in enumerate((1,-1)):
            Pn=N.copy();Pn[...,0]*=sd;I=ids_[s_];w=I.ravel();q['P'][w]=Pn.reshape(-1,3);q['uv'][w]=suv
            yy=Y.ravel();hi=smooth(yy,.80,.95);dn=smooth(yy,X_[1,1]+knee,X_[1,1]-knee) if lo<X_[1,1]-.05 else np.zeros(len(yy));E1='LR'[s_];nm=next(j for j in('Jnt_%s_Leg1Twist'%E1,'Jnt_%s_Leg1'%E1,'Jnt_%s_Hip'%E1) if j in e.pal);ww={'Jnt_C_Hip':hi,nm:(1-hi)*(1-dn)}
            if 'Jnt_%s_Leg2'%E1 in e.pal:ww['Jnt_%s_Leg2'%E1]=(1-hi)*dn
            e.weigh(n,w,ww);T_=[]
            for i in range(ny):
                for j in range(nu):
                    k_=(j+1)%nu
                    if k_==0 and i>=cr:continue
                    T_+=[(I[i,j],I[i+1,j],I[i+1,k_]),(I[i,j],I[i+1,k_],I[i,k_])]
            F+=[x if sd==1 else x[::-1] for x in T_]
        a_,b_=ids_
        for i in range(cr,ny):F+=[(b_[i,0],b_[i+1,0],a_[i+1,0]),(b_[i,0],a_[i+1,0],a_[i,0]),(a_[i,-1],a_[i+1,-1],b_[i+1,-1]),(a_[i,-1],b_[i+1,-1],b_[i,-1])]
        F+=[(a_[cr,0],a_[cr,-1],b_[cr,-1]),(a_[cr,0],b_[cr,-1],b_[cr,0])]
        F=np.array(F)
        if cov is not None and l<3:
            Fy=np.tile(Y.ravel(),2);Fu=np.tile(U.ravel(),2);Fs=np.repeat([0,1],Y.size);ix={int(x):i for i,x in enumerate(ids_.ravel())};fi=np.array([[ix[int(x)] for x in f_] for f_ in F]);yy=Fy[fi];uu=Fu[fi];uu=np.where((uu<.01)&(uu.max(1,keepdims=True)>.6),1.,uu);b3=np.stack(np.meshgrid(*[np.arange(6)/5]*2),-1).reshape(-1,2);b3=b3[b3.sum(1)<=1];b3=np.c_[b3,1-b3.sum(1)];yy=yy@b3.T;uu=uu@b3.T
            hid=(Fs[fi]==Fs[fi][:,:1]).all(1)&(yy.min(1)>y0+.05)&(yy.max(1)<crotch[0]-.02)&cov[Fs[fi][:,:1],np.clip((yy*100).astype(int),0,139),(uu*72).astype(int)%72].all(1)
        else:hid=np.zeros(len(F),bool)
        nn=vnormals(q['P'],F);w=ids_.ravel();nn=nn[w]/np.maximum(np.linalg.norm(nn[w],axis=1,keepdims=True),1e-12)
        ctr=q['P'][w]-np.stack([np.sign(q['P'][w,0])*np.interp(q['P'][w,1],X_[:,1],X_[:,0]),q['P'][w,1],np.interp(q['P'][w,1],X_[:,1],X_[:,2])],1);sg=np.sign(np.median((nn*ctr).sum(1)))
        if sg<0:F=F[:,::-1];nn=-nn
        q['add'][l]=[tuple(x) for x in F[~hid]]+q['add'].get(l,[]);q['newn'].update(zip(w.tolist(),nn));q.setdefault('newsrc',{}).update({int(x):int(own) for x in w});q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),w);q['drop'][w]=9;q['done'][w]=True;made.append((n[7:].split('__')[0],nu,ny))
    e.lay=(made,P[src].round(2).tolist(),at(suv[None])[0,4].round().tolist())
def flush(e,ids,W,y1,In,plain,H,O_n):
    """the cloth above the cut plain[0] draws in (or out) over the height H until its edge lies on the trousers (e.seat, their outline there)"""
    h=plain[0];p=e.seat;z0=(p[:,2].min()+p[:,2].max())/2;A=np.arange(0,181,6.);an=lambda x,z:np.degrees(np.arctan2(np.abs(x),z-z0));a=an(p[:,0],p[:,2]);o=np.argsort(a);r=np.interp(A,a[o],np.hypot(p[:,0],p[:,2]-z0)[o]);r=gaussian_filter1d(maximum_filter(r,3,mode='nearest'),1.5,mode='nearest')
    s0=0;on=np.zeros(len(W),bool)
    for n,v in ids:
        k=np.isin(e.pieces(n)[v],plain[2]) if len(plain)>2 and not callable(plain[2]) else np.ones(len(v),bool);k&=~np.isin(v,np.fromiter(e.sh[n].get('newn',{}),int));on[s0:s0+len(v)]=k;s0+=len(v)   # not those the trousers are made of
    on&=(y1>h-1e-4)&(y1<h+H)
    if on.sum()<20:return
    x,z=W[on,0],W[on,2]-z0;b=an(W[on,0],W[on,2]);rr=np.hypot(x,z);i=(b/12).astype(int).clip(0,14);j=((y1[on]-h)/H*4).astype(int).clip(0,3);M=np.zeros((4,15));np.maximum.at(M,(j,i),rr);M=maximum_filter(M,(1,3),mode='nearest');deep=np.clip(M[j,i]-rr,0,.012)*.6
    def to(b,rr,y,deep):w=1-smooth(y,h,h+H);return rr*(1-w)+(np.interp(b,A,r)+.007-deep)*w
    f=to(b,rr,y1[on],deep)/np.maximum(rr,1e-3);Q=W[on].copy();Q[:,0]*=f;Q[:,2]=z0+z*f;R=W.copy();R[on]=Q;s0=0
    for n,v in ids:
        g=on[s0:s0+len(v)];e.sh[n]['P'][v[g]]=R[s0:s0+len(v)][g];s0+=len(v)
    from scipy.spatial import cKDTree
    q0,sh_=W[on],Q-W[on];tr=cKDTree(q0)
    for n,g in O_n:   # what is sewn on goes along
        P=e.sh[n]['P'];c=P[g].mean(0)
        if h-.02<c[1]<h+H and not np.isin(g,np.fromiter(e.sh[n].get('newn',{}),int)).any():
            d,k=tr.query(c,k=6)
            if d[0]<.05:P[g]+=sh_[k].mean(0)
def shorten(e,n,v,end,bone='Jnt_C_Hip',lie=0.):
    """a hanging strip v ends at the height end with a straight edge. lie: degrees it is turned forward (it lies on the lap)"""
    q=e.sh[n];P=q['P0'][v];c=P[:,1]<end;C=np.zeros(len(q['P0']),bool);C[v]=c;q['P'][v]=P;q['P'][v[c],1]=end;q['done'][v]=True;f=np.concatenate(lods(e,n));g=C[f].all(1);q['drop'][np.setdiff1d(f[g],f[~g])]=9
    if lie:
        t=P[:,1].max();d=t-q['P'][v,1];a=np.radians(lie)*smooth(d,0,.05);q['P'][v,2]+=d*np.sin(a);q['P'][v,1]=t-d*np.cos(a)
    e.weigh(n,v,{bone:np.ones(len(v))})
def shrink(e,n,v,pivot,scale,turn=0.):
    """v is made smaller towards the pivot and turned forward by turn degrees"""
    q=e.sh[n];p=(q['P0'][v]-pivot)*scale;a=np.radians(turn);q['P'][v]=np.array(pivot)+np.stack([p[:,0],p[:,1]*np.cos(a)+p[:,2]*np.sin(a),p[:,2]*np.cos(a)-p[:,1]*np.sin(a)],1);q['done'][v]=True
def rigid(e,n,v,bone='Jnt_C_Hip'):
    """v keeps its shape and hangs on one bone"""
    e.weigh(n,v,{bone:np.ones(len(v))})
def finish(e,out):
    n=max((k for k in e.sh if 'hadow' not in k and 'Body' not in k and 'Mant' not in k),key=lambda k:e.sh[k]['done'].sum());e.shadow(n);r=e.save(out);print('faces collapsed',r);return e
