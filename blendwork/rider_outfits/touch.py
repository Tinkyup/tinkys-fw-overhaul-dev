"""The last contacts between an outfit and the mounts: the small steps of touch.json (found by solve_touch.py) on a model that peplum.py or recipes.py has made"""
import json,os
import numpy as np
from scipy.sparse import coo_matrix,csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
TOUCH=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'touch.json')))
def used(e,n,l):
    """the vertices of a detail level that show: its faces that stay, and those that a new hem added"""
    f=e.faces(n,l);return np.union1d(f[e.kept(n,l)],np.array(e.sh[n].get('add',{}).get(l,[]),int)).astype(int)
def picked(e,n,runs):
    """vertices of the full mesh by their runs, and those of the coarser detail levels that lie on them now"""
    q=e.sh[n];on=np.zeros(len(q['P']),bool);u=used(e,n,0);t=cKDTree(q['P'][u])
    for a,b in runs:on[a:b+1]=True
    for l in range(1,len(e.S[n][2])):
        w=used(e,n,l)
        if len(w):on[w]=on[u][t.query(q['P'][w])[1]]
    return np.flatnonzero(on)
def gone(e,n,k):
    """the faces on these vertices go, a new hem's too"""
    q=e.sh[n];C=np.zeros(len(q['P']),bool);C[k]=True
    if 'hold' in q:q['hold'][k]=False
    for l in range(len(e.S[n][2])):
        e.lose(n,l,C[e.faces(n,l)].any(1))
        if l in q.get('add',{}):q['add'][l]=[x for x in q['add'][l] if not C[list(x)].any()]
def trim(P):
    """a bead, tassel or stud: small enough to be one stiff thing"""
    return len(P)>0 and np.linalg.norm(np.ptp(P,0))<.11
def blend(W,I,j,w):
    """the weights at places between vertices: j their neighbours, w the shares; the four strongest bones stay"""
    n=len(j);D=np.zeros((n,max(int(I.max())+1,4)));r=np.repeat(np.arange(n),j.shape[1]*4)
    np.add.at(D,(r,I[j].reshape(-1)),(W[j]*w[:,:,None]).reshape(-1));o=np.argsort(-D,1)[:,:4];x=np.take_along_axis(D,o,1);return x/np.maximum(x.sum(1,keepdims=True),1e-9),o
def hull(B):
    """the outline round a body, both thighs in one: [z of its axis, lowest height, step, distances in mm by height and direction]"""
    from scipy.spatial import ConvexHull
    zc=float(np.median(B[(B[:,1]>.7)&(B[:,1]<1.2),2]).round(3));t=np.arange(24)*np.pi/12;D=np.c_[np.sin(t),np.cos(t)];R=[]
    for y in np.arange(.5,1.17,.03):
        p=B[np.abs(B[:,1]-y)<.03][:,[0,2]]-[0,zc]
        if len(p)<8:R.append(None);continue
        e=ConvexHull(p+np.random.default_rng(0).normal(0,2e-4,p.shape)).equations;c=D@e[:,:2].T;R.append([int(1000*max(x,0)) for x in np.where(c>1e-6,-e[:,2]/np.where(c>1e-6,c,1),9).min(1)])
    ok=[i for i,x in enumerate(R) if x];return [zc,.5,.03,[R[min(ok,key=lambda j:abs(j-i))] for i in range(len(R))]]
def outline(H,X):
    """the distance of that outline from its axis at the height and in the direction of the points X"""
    T=np.array(H[3])/1000;y=np.clip((X[:,1]-H[1])/H[2],0,len(T)-1.001);i=y.astype(int);u=y-i;a=(np.arctan2(X[:,0],X[:,2]-H[0])%(2*np.pi))/(np.pi/12);j=a.astype(int)%24;v=a-np.floor(a);g=lambda i:T[i,j]*(1-v)+T[i,(j+1)%24]*v;return g(i)*(1-u)+g(i+1)*u
def moved(P,W,I,k,group,op):
    """one step on the vertices k of a mesh (P, W and I are changed). group: the connected piece of every vertex.
    ['short',1,y,f]: below the height y the cloth keeps the share f of its length: every point slides up along the cloth itself and takes the weights that the cloth has there.
    ['short',2,z,f], ['short',3,z,f]: what lies behind or before z is drawn towards it. ['slim',x,f]: the same from both sides. ['fit',f,f1,gap,hull]: close round the body, the share f of the distance stays at the back and f1 in front. ['draw',y,f,y1,z1]: a cape, below y drawn towards the line y1, z1 across its back. ['move',[x,y,z]]. ['bump',place,radius,[x,y,z]]: round a place where the corner of a saddle comes through, all layers a little outwards"""
    if op[0]=='move':P[k]+=np.array(op[1],float);return
    if op[0]=='bump':P[k]+=np.clip(1-((P[k]-op[1])**2).sum(1)/op[2]**2,0,1)[:,None]**2*np.array(op[3],float);return
    x0=P[k].copy();g=group[k];tr=np.zeros(len(k),bool)
    for i in np.unique(g):
        if trim(x0[g==i]):tr|=g==i
    if tr.all():tr[:]=False
    c=np.flatnonzero(~tr);X=x0[c];n=X.copy()
    if op[0]=='fit':   # close to the body: of the distance from the waist's, hips' and thighs' own outline (hull) the share f stays, less at the back than in front, all of it within the gap, so that layers keep theirs
        r=np.hypot(X[:,0],X[:,2]-op[4][0]);h=outline(op[4],X)+op[3];c_=(1+(X[:,2]-op[4][0])/np.maximum(r,1e-6))/2;f_=op[1]+(op[2]-op[1])*c_;s_=np.clip((1.14-X[:,1])/.08,0,1);b=(r>h)&(s_>0);q_=(1-(1-(h+f_*(r-h))/np.maximum(r,1e-6))*s_)[b];n[b,0]*=q_;n[b,2]=op[4][0]+(X[b,2]-op[4][0])*q_
    elif op[0]=='slim':b=np.abs(X[:,0])>op[1];n[b,0]=np.sign(X[b,0])*(op[1]+(np.abs(X[b,0])-op[1])*op[2])
    elif op[0]=='draw':b=X[:,1]<op[1];n[b,1:]=X[b,1:]+(X[b,1:]-[op[3],op[4]])*(op[2]-1)
    elif op[1]==1:b=X[:,1]<op[2];n[b,1]=op[2]+(X[b,1]-op[2])*op[3]
    else:b=(X[:,2]<op[2] if op[1]==2 else X[:,2]>op[2])&(X[:,1]<1.14);n[b,2]=X[b,2]+(op[2]-X[b,2])*(1-op[3])*np.clip((1.14-X[b,1])/.12,0,1)   # not the bodice: it fades out at the waist
    if not b.any():return
    W0,I0=W[k[c]].copy(),I[k[c]].copy();G=g[c]
    if op[0]=='short' and op[1]==1:   # one field for all layers, so that they keep their order: where the cloth lies in this direction and at this height, layers and folds evened out
        R=np.hypot(X[:,0],X[:,2]);m=max(np.median(R),.05);d=np.flatnonzero(b)
        def t(V):r=np.maximum(np.hypot(V[:,0],V[:,2]),1e-3);return np.c_[V[:,0]/r*m,V[:,2]/r*m,V[:,1]]
        q=np.unique((t(X)/.012).round().astype(int),axis=0,return_index=True)[1];T=cKDTree(t(X[q]))   # evenly spread
        def lie(V):
            D,j=T.query(t(V),k=min(40,len(q)));D,j=D.reshape(len(V),-1),j.reshape(len(V),-1);w=np.exp(-(D/np.maximum(D[:,-1:]*.6,.012))**2)+1e-12;w/=w.sum(1,keepdims=True);return D[:,0],(X[q][j]*w[:,:,None]).sum(1)
        p0=lie(X[d])[1];D,p1=lie(n[d]);on=np.clip((.07-D[:,None])/.03,0,1);y=n[d,1].copy();n[d]+=(p1-p0)*on;n[d,1]=y   # where the cloth has no point at that height, straight up
    for i in np.unique(G[b]):   # the bones: each piece on itself
        a=np.flatnonzero(G==i);d=a[b[a]];up=op[0]=='short' and op[1]==1;f=t if up else lambda V:V
        D,j=cKDTree(f(X[a])).query(f(n[d]),k=min(24 if up else 4,len(a)));D,j=D.reshape(len(d),-1),j.reshape(len(d),-1)
        w=np.exp(-(D/np.maximum(D[:,-1:]*.6,.01))**2)+1e-12 if up else 1/np.maximum(D,2e-3)**2;w/=w.sum(1,keepdims=True)   # evened out too: a cloth and its lining move alike
        W[k[c[d]]],I[k[c[d]]]=blend(W0[a],I0[a],j,w)
    P[k[c]]=n
    for i in np.unique(g[tr]):trimmed(P,W,I,k[g==i],k[c],x0[g==i],X)
def trimmed(P,W,I,v,cloth,xv,xc):
    """the trim v goes with the point of the cloth that it hangs on, stiff, on the bones of that point"""
    d=cKDTree(xc).query(xv)[0].argmin();j=cKDTree(xc).query(xv[d])[1];a=cloth[j]
    if np.abs(P[a]-xc[j]).max()<1e-5:return   # the cloth stays there: so does the trim
    P[v]=xv+P[a]-xc[j];W[v]=W[a];I[v]=I[a]
def sheets(e,n,l,P):
    """the connected piece of every vertex of a detail level, a new hem's own faces included"""
    g=e.pieces(n)[:len(P)].copy();a=np.array(e.sh[n].get('add',{}).get(l,[]),int).reshape(-1,3)
    if len(a):
        v=np.unique(a);_,x=np.unique(P[v].round(5),axis=0,return_inverse=True);x=x.ravel();f=x[np.searchsorted(v,a)];g[v]=g.max()+1+connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(x.max()+1,)*2))[1][x]
    return g
class Together:
    """All layers of a skirt, with its borders, beads and tassels, go together: what the steps do to some of them becomes one smooth movement of the space round the waist and the thighs.
    So no layer gets through another, nothing tears off, and a hem stays a hem. Capes are a second group of their own; the body, trousers, boots and sleeves (still) take no part, and the cloth stays outside them"""
    S1=.035;S2=.02;EPS=.12
    def __init__(s,P0,W0,I0,g,still,F):
        s.P0,s.g=P0,np.unique(g,return_inverse=True)[1].ravel();s.n=np.bincount(s.g);s.still=still;s.W0,s.I0=W0,I0;N=len(P0);nb=int(I0.max())+1
        lo=np.full(len(s.n),9.);hi=-lo;np.minimum.at(lo,s.g,P0[:,1]);np.maximum.at(hi,s.g,P0[:,1]);cape=(hi>1.28)&(hi-lo>.45)&(s.n>=60);big=s.n>=60;s.cape=cape[s.g]
        a,b=np.flatnonzero(big[s.g]&~still&cape[s.g]),np.flatnonzero(big[s.g]&~still&~cape[s.g])
        if len(a) and len(b):   # a border or a stud belongs to what it lies on
            q=np.flatnonzero(~big[s.g]);da,db=cKDTree(P0[a]).query(P0[q])[0],cKDTree(P0[b]).query(P0[q])[0];s.cape[q]=(np.bincount(s.g[q],da,minlength=len(s.n))<np.bincount(s.g[q],db,minlength=len(s.n)))[s.g[q]]
        elif len(a):s.cape[~big[s.g]]=True
        s.G=[]
        for c in(False,True):
            v=np.flatnonzero(~still&(s.cape==c))
            if len(v)<4:continue
            x=np.unique((P0[v]/.016).round().astype(int),axis=0,return_inverse=True)[1].ravel();ns=x.max()+1;A=csr_matrix((np.ones(len(v)),(x,np.arange(len(v)))),(ns,len(v)));Q=A@P0[v]/np.asarray(A.sum(1));T=cKDTree(Q)
            D,j=T.query(P0[v],k=min(72,ns));D,j=D.reshape(len(v),-1),j.reshape(len(v),-1);K=csr_matrix((np.exp(-D.ravel()**2/(2*s.S1**2)),(np.repeat(np.arange(len(v)),D.shape[1]),j.ravel())),(len(v),ns))
            w=np.zeros((len(v),nb));np.add.at(w,(np.repeat(np.arange(len(v)),4),I0[v].ravel()),W0[v].ravel());w=A@w;w/=np.maximum(w.sum(1,keepdims=True),1e-9);s.G.append((v,A,K,T,w,s.look(T,w,P0[v])))
        f=F[still[F].all(1)];M=np.cross(P0[f[:,1]]-P0[f[:,0]],P0[f[:,2]]-P0[f[:,0]]);l=np.linalg.norm(M,axis=1);s.C=P0[f].mean(1)[l>1e-10];s.M=M[l>1e-10]/l[l>1e-10][:,None];s.TC=cKDTree(s.C) if len(s.C)>20 else None
        s.s0=np.full(N,-1.)
        if s.TC is not None:v=np.flatnonzero(~still&(s.P0[:,1]>.3)&(s.P0[:,1]<1.25));s.s0[v]=s.side(P0[v])[0]
        one=W0.max(1)>.97;b0=I0[np.arange(N),W0.argmax(1)];x=np.unique(P0.round(5),axis=0,return_inverse=True)[1].ravel()[F];x=x[(x[:,0]!=x[:,1])&(x[:,1]!=x[:,2])&(x[:,0]!=x[:,2])];f0=np.zeros(len(s.n));e_=np.zeros(len(s.n));ix=np.unique(P0.round(5),axis=0,return_index=True)[1]
        E=np.sort(np.r_[x[:,:2],x[:,1:],x[:,[0,2]]],1);E,c_=np.unique(E,axis=0,return_counts=True);np.add.at(e_,s.g[ix[E[:,0]]],1);np.add.at(f0,s.g[ix[E[:,0]]],c_==1);shut=f0<.12*np.maximum(e_,1)   # a thing, such as a ring or a sheath, has no open border; a cloth on one bone has
        rigid=lambda k:one[k].all() and shut[s.g[k[0]]] and (b0[k]==b0[k[0]]).all() and np.linalg.norm(np.ptp(P0[k],0))<.8;s.trims=[k for k in np.split(np.argsort(s.g,kind='stable'),np.cumsum(s.n)[:-1]) if len(k)<60 or trim(P0[k]) or rigid(k)];s.trims=[k[~still[k]] for k in s.trims if not still[k].all()];s.stiff=np.zeros(N,bool)
        for k in s.trims:s.stiff[k]=True
    def look(s,T,w,Q):
        """the weights that the cloth has round the places Q"""
        D,j=T.query(Q,k=min(12,len(w)));D,j=D.reshape(len(Q),-1),j.reshape(len(Q),-1);D=D-D[:,:1];z=np.exp(-D**2/(2*s.S2**2));z/=z.sum(1,keepdims=True);return csr_matrix((z.ravel(),(np.repeat(np.arange(len(Q)),D.shape[1]),j.ravel())),(len(Q),len(w)))@w
    def side(s,Q):
        """how far outside the body and the legwear, over the nearest faces that look the same way"""
        D,j=s.TC.query(Q,k=6);w=1/np.maximum(D,3e-3)**2*((s.M[j]*s.M[j[:,0]][:,None]).sum(2)>.3);w/=w.sum(1,keepdims=True);m=(s.M[j]*w[:,:,None]).sum(1);m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9);return ((Q-(s.C[j]*w[:,:,None]).sum(1))*m).sum(1),m,D[:,0]
    def out(s,P,v):
        """the push that brings the cloth v out of the legs"""
        q=v[(np.linalg.norm(P[v]-s.P0[v],axis=1)>.003)&(s.s0[v]>1e-3)&~s.stiff[v]];d=np.zeros_like(P)
        if len(q):s1,m,D=s.side(P[q]);x=s.s0[q];w=np.where(x<.004,x,np.minimum(.004+(x-.004)*.4,.02));b=(s1<w)&(s1>-.09)&(D<.1);d[q[b]]=m[b]*(w-s1)[b][:,None]
        return d
    def go(s,P,part,lost=None):
        """P: places after the steps, part: the vertices that a step has had. Returns the places and the weights"""
        P1=s.P0.copy();W,I=s.W0.copy(),s.I0.copy();lost=np.zeros(len(P),bool) if lost is None else lost
        for v,A,K,T,w,w0 in s.G:
            a=np.where(part[v],1.,s.EPS)*~lost[v];d=(P-s.P0)[v]
            if not (np.abs(d[~lost[v]])>1e-4).any():continue
            den=np.maximum(K@(A@a),1e-9)[:,None];f=lambda d:s.even(v,K@(A@(d*a[:,None]))/den);D=f(d);P1[v]=s.P0[v]+D
            if s.TC is not None:
                for _ in range(3):
                    c=s.out(P1,v)[v];h=(np.abs(c).max(1)>1e-5).astype(float)
                    if not h.any():break
                    P1[v]+=s.even(v,(K@(A@c))/np.maximum(K@(A@np.maximum(h,.12)),1e-9)[:,None])
                P1+=s.out(P1,v)
            D=P1[v]-s.P0[v];b=np.linalg.norm(D,axis=1)>.004
            if not b.any():continue
            z=np.zeros((b.sum(),w.shape[1]));np.add.at(z,(np.repeat(np.arange(len(z)),4),s.I0[v[b]].ravel()),s.W0[v[b]].ravel());z+=s.even(v[b],s.look(T,w,P1[v[b]])-w0[b]);z=np.maximum(z,0)
            o=np.argpartition(-z,3,axis=1)[:,:4];x=np.take_along_axis(z,o,1);W[v[b]]=x/np.maximum(x.sum(1,keepdims=True),1e-9);I[v[b]]=o
        return P1,W,I
    def even(s,v,d):
        """beads, studs and tassels stay stiff: each goes as a whole"""
        q=s.stiff[v]
        if q.any():x=s.g[v[q]];n=np.maximum(np.bincount(x,minlength=len(s.n)),1);d=d.copy();d[q]=np.stack([np.bincount(x,d[q,k],minlength=len(s.n))/n for k in range(d.shape[1])],1)[x]
        return d
def standing(P,W,I,g,bones,body):
    """what takes no part: the body, trousers and boots (pieces that go down the leg and move with it), sleeves"""
    on=lambda t:(W*np.array([any(u in q for u in t) for q in bones])[I]).sum(1);w=on(('Leg','Knee','Foot','Toe'));low=P[:,1]<.6;n=g.max()+1;c=np.bincount(g[low],minlength=n);leg=(c>12)&(np.bincount(g[low],w[low],minlength=n)>.35*np.maximum(c,1))
    gown=leg&(np.bincount(g[(P[:,1]<.5)&(np.abs(P[:,0])<.03)&(P[:,2]>.1)],minlength=n)>=3);leg&=~gown   # a gown has cloth between the knees; the legs in the same piece stay
    a=on(('Arm','Hand','Finger','__Sl_'));z=np.full(n,9.);np.minimum.at(z,g,P[:,2]);return body|leg[g]|gown[g]&(w>.6)|(a>.3)&(z[g]>-.28)
def touch(e,m):
    if m not in TOUCH:return
    S=[n for n in e.sh if '_Body' not in n and e.S[n][0]['_p0'][0]==0x518];old={n:e.sh[n]['P'].copy() for n in S};part={n:np.zeros(len(old[n]),bool) for n in S}
    for l,op in TOUCH[m]:   # [[shape, runs of vertices], ...], step
        for n,r in l:
            if n not in part:continue
            q=e.sh[n];k=picked(e,n,r)
            if op[0] in('cut','as','calm','dye'):continue
            if op[0]=='gone':gone(e,n,k)
            else:moved(q['P'],q['W'].copy(),q['I'].copy(),k,e.pieces(n)[:len(q['P'])],op);part[n][k]=True
    for n in S:   # the skirt's own shadow, a sheet painted round the thighs: a shorter skirt would leave it bare
        if 'Gradation' in n and any(op[:2]==['short',1] for _,op in TOUCH[m]):
            P=e.sh[n]['P'];k=np.flatnonzero((P[:,1]>.5)&(P[:,1]<.95)&(np.abs(P[:,0])<.25));gone(e,n,k) if len(k) else None
    N=[(n,used(e,n,0)) for n in S]+[(n,used(e,n,0)) for n in e.sh if n not in S and 'hadow' not in n];N=[(n,u) for n,u in N if len(u)];o=0;g=[];F=[];z=0
    for n,u in N:
        q=e.sh[n];x=sheets(e,n,0,old.get(n,q['P']))[u];g.append(x+z);z+=int(x.max())+1;x=np.full(len(q['P']),-1);x[u]=np.arange(len(u))+o;o+=len(u);f=x[np.concatenate([e.faces(n,0)[e.kept(n,0)],np.array(q.get('add',{}).get(0,[]),int).reshape(-1,3)])];F.append(f[(f>=0).all(1)])
    c=lambda f:np.concatenate([f(n)[u] for n,u in N]);P0,P1,W,I,g=c(lambda n:old.get(n,e.sh[n]['P'])),c(lambda n:e.sh[n]['P']),c(lambda n:e.sh[n]['W']),c(lambda n:e.sh[n]['I']),np.concatenate(g);bones=e.sh[N[0][0]]['bone']
    P1,W1,I1=Together(P0,W,I,g,standing(P0,W,I,g,bones,np.concatenate([np.full(len(u),n not in S) for n,u in N])),np.concatenate(F)).go(P1,c(lambda n:part.get(n,np.zeros(len(e.sh[n]['P']),bool))));o=0
    for n,u in N:
        q=e.sh[n];i=np.arange(o,o+len(u));o+=len(u)
        if n not in S:continue
        q['P']=old[n].copy();go=np.abs(P1[i]-P0[i]).max(1)>1e-6;q['P'][u],q['W'][u],q['I'][u]=P1[i],W1[i],I1[i];q['done'][u]|=go;v=np.unique(np.concatenate([used(e,n,l) for l in range(1,len(e.S[n][2]))]+[np.zeros(0,int)])).astype(int);v=np.setdiff1d(v,u)
        if len(v):j=i[cKDTree(P0[i]).query(old[n][v])[1]];b=np.abs(P1[j]-P0[j]).max(1)>1e-6;v,j=v[b],j[b];q['P'][v]=old[n][v]+P1[j]-P0[j];q['W'][v]=W1[j];q['I'][v]=I1[j];q['done'][v]=True   # a coarser level goes where the full mesh has gone
    for l,op in TOUCH[m]:   # ['cut',y,k]: a panel ends at the height y+k|x|. What was below lies in the new hem, its pattern is not squeezed
        for n,r in l:
            if op[0]=='cut':
                q=e.sh[n];k=picked(e,n,r);P=q['P'][k].copy();h=op[1]+op[2]*np.abs(P[:,0]);b=P[:,1]<h;a=np.flatnonzero(~b);D,j=cKDTree(P[a][:,:2]).query(np.c_[P[b,0],h[b]],k=4);w=1/np.maximum(D,1e-3)**2;w/=w.sum(1,keepdims=True);v=k[b]
                q['P'][v]=np.c_[P[b,0],h[b],(P[a,2][j]*w).sum(1)];q['W'][v],q['I'][v]=blend(q['W'][k[a]],q['I'][k[a]],j,w);q['done'][v]=True
    for l,op in TOUCH[m]:   # ['as',shape,z]: a panel hangs on the joints of the cape it lies on, so that no setting of the joints parts the two, and lies z further out. ['calm',bone,y0,y1,f]: below y0 a cape hangs on this bone too, from y1 on by the share f
        for n,r in l:
            if op[0]=='as':q,x=e.sh[n],e.sh[op[1]];k=picked(e,n,r);u=used(e,op[1],0);D,j=cKDTree(x['P'][u]).query(q['P'][k],k=4);w=1/np.maximum(D,2e-3)**2;w/=w.sum(1,keepdims=True);q['W'][k],q['I'][k]=blend(x['W'][u],x['I'][u],j,w);q['P'][k,2]-=op[2]*np.clip((1.4-q['P'][k,1])/.2,0,1);q['done'][k]=True
            elif op[0]=='dye':   # ['dye',light] or ['dye',[r,g,b],t]: a new edge that shows a light corner of the picture, or anything but this colour, takes the colour of the cloth it is sewn to
                from ride import texel
                q=e.sh[n];k=picked(e,n,r);T=texel(e);uv=q['uv']=q['uv'].copy();x=uv[k]%1;x=T[(x[:,1]*T.shape[0]).astype(int),(x[:,0]*T.shape[1]).astype(int)].astype(int);w=x.min(1)>op[1] if len(op)<3 else np.abs(x-op[1]).max(1)>op[2]
                bad=np.zeros(len(uv),bool);bad[k[w]]=True;E=np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]+[np.array(f,int).reshape(-1,3) for f in q.get('add',{}).values()]);E=np.concatenate([E[:,[i,j]] for i in range(3) for j in range(3) if i!=j])
                all_=bad.copy()
                if len(op)>2:   # each such patch takes one place of the picture, the one that can be reached from all its neighbours without a stripe of anything else
                    off=lambda u:np.abs(T[(u[...,1]%1*T.shape[0]).astype(int),(u[...,0]%1*T.shape[1]).astype(int)].astype(int)-op[1]).max(-1)>op[2];x=E[bad[E[:,0]]&bad[E[:,1]]];_,g=connected_components(coo_matrix((np.ones(len(x)),(x[:,0],x[:,1])),(len(uv),)*2),directed=False);t=np.linspace(0,1,24)[:,None]
                    for c in np.unique(g[bad]):
                        b=np.flatnonzero(bad&(g==c));z=np.unique(E[np.isin(E[:,0],b)&~bad[E[:,1]],1])
                        if not len(z):continue
                        z=np.unique(uv[z].round(5),axis=0);D=np.concatenate([z,uv[k[~w]][::max(1,(~w).sum()//300)]])
                        uv[b]=D[np.argmin([off(z[:,None]*(1-t)+d*t).mean() for d in D])];bad[b]=False
                for _ in range(40):
                    x=E[bad[E[:,0]]&~bad[E[:,1]]]
                    if not len(x):break
                    uv[x[:,0]]=uv[x[:,1]];bad[x[:,0]]=False
                q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),np.flatnonzero(all_&~bad)).astype(int);q['done'][all_]=True
            elif op[0]=='calm':q=e.sh[n];k=picked(e,n,r);t=np.clip((op[2]-q['P'][k,1])/(op[2]-op[3]),0,1)*op[4];q['W'][k],q['I'][k]=blend(np.r_[q['W'][k],[[1,0,0,0]]],np.r_[q['I'][k],[[e.pal[op[1]]]*4]],np.c_[np.arange(len(k)),np.full(len(k),len(k))],np.c_[1-t,t]);q['done'][k]=True
