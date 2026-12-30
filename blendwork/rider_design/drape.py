"""New skirts as cloth: laid over the seated rider's legs by Blender's cloth solver (drape_bl.py) and carried back into the bind pose, so that in the saddle they fall as they settled there: no crumpled lap, no hem standing off.
The cloth is cut to the seated shape and starts from it: a skirt followed from standing into the saddle is too narrow for the spread thighs, rides up and creases (Aurora, 2026-12-28).
The pose is the rider's own idle with the lance (the one of the menus) on the horse. BPY: the python that has bpy"""
import os,sys,re,pickle,subprocess,tempfile,hashlib,shutil
import numpy as np
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__))
BPY=os.environ.get('BPY','/tmp/bv/bin/python')
ARM,WEAPON,CLIP,FRAME=os.environ.get('DRAPE_ON','CD_283'),'W2','IdleLoop',.35
def pose(m,n=24,weapon=None,clip_=None,frame=None,arm=None):
    """joints from the bind pose into the saddle in n steps: [{joint: 4x4 that carries bind places there}], the hip kept in place"""
    from scipy.spatial.transform import Slerp,Rotation
    import contact as CO,tview
    from capesim import Body,clip
    from survey import aset
    b=Body(m);P=CO.P;arm=arm or ARM;weapon,CL,frame=weapon or WEAPON,clip_ or CLIP,FRAME if frame is None else frame
    sex,a,w,h,u=P[m,arm] if (m,arm) in P else (lambda k:(k[0],tview.OTHER[arm][0][k[0]!='男'],tview.OTHER[arm][2],tview.OTHER[arm][1],[]))(next(v for (q,_),v in P.items() if q==m))
    rc,_=clip(aset(a+'_'+weapon,CL),CL);k=np.array([int(frame*(len(rc.fr)-1))]);W=b.pose(rc,k)[0];loc=np.stack([W[i] if p<0 else np.linalg.inv(W[p])@W[i] for i,p in enumerate(b.par)]);t=np.linspace(0,1,n);t=t*t*(3-2*t);L=np.tile(np.eye(4),(n,len(loc),1,1))
    for i in range(len(loc)):
        L[:,i,:3,:3]=Slerp([0,1],Rotation.from_matrix(np.stack([b.loc[i,:3,:3],loc[i,:3,:3]])))(t).as_matrix();L[:,i,:3,3]=b.loc[i,:3,3]*(1-t[:,None])+loc[i,:3,3]*t[:,None]
    X=b.fk(L);hip=b.ix['Jnt_C_Hip'];X[:,:,:3,3]-=X[:,hip:hip+1,:3,3].copy();inv=np.linalg.inv(b.W0);return {nm:X[:,i]@inv[i] for i,nm in enumerate(b.name)}
# the saddles and clips a skirt is laid in: the horse's own idle, the armoured horse's (Great Knight, Cataphract), whose riders sit with hanging thighs and the hip leaning back, both riding, and the broad dragon (owner, 2026-12-30: laid in the first alone it
# puffed up on the Great Knight). mount: the mesh of mount and armour round the rider, where cloth comes to lie
SEATS=(('CD_283','IdleLoop',.35,1.),('CD_290','IdleLoop',.35,1.4),('CD_290','RunLoop',.35,.6),('CD_283','RunLoop',.35,.6),('CD_286','IdleLoop',.35,.6))
def seats(m):
    """[(joints as pose() gives them, mount points round the hip, its faces, weight)]"""
    import contact as CO
    o=[];b=None
    for arm,cn,fr,w in SEATS:
        if b is None:b=CO.Body_(m,None)
        x=next((x for x in CO.simulate(b,m,arm) if x[0]==cn and x[1] is not None and abs(x[1]-fr)<.01),None)
        if x is None:continue
        z=np.load(x[4]);o.append(({k:v[-1:] for k,v in pose(m,2,(CO.P[m,arm][2] if (m,arm) in CO.P else None),cn,fr,arm).items()},z['V'].astype(float)-x[3],z['F'].astype(np.int64),w))
    return o
def fitted(P0,B0,W0,T,free,bend=None):
    """bind places B and joints W of a sheet (P0, laid B0, joints W0: names -> weights) whose riding poses come nearest to T = [(joints M, places X, weight)], evenly from point to point. Joints: the hip, both thighs and what W0 has"""
    bend=free if bend is None else bend   # how far a point may change its joints: near the belt hardly, or the cloth there rises over the belt with the thigh
    nm=sorted(set(W0)|{'Jnt_C_Hip','Jnt_L_Leg1','Jnt_R_Leg1'});nm=[b for b in nm if b in T[0][0]];n=len(P0);W=np.stack([np.broadcast_to(np.asarray(W0.get(b,0.),float),(n,)) for b in nm],1);W=W/W.sum(1,keepdims=True);Wa=W.copy();A=[np.stack([M[b][-1] for b in nm]) for M,_,_ in T];B=B0.copy();sw=[np.sqrt(w) for *_,w in T]
    d,j=cKDTree(P0).query(P0,60);g=np.exp(-.5*(d/.022)**2);g/=g.sum(1,keepdims=True);even=lambda x:(x[j]*g[:,:,None]).sum(1);lam=.05
    for it in range(12):
        # joints, the places fixed: least squares with sum one, never below nought
        Y=np.concatenate([w*(np.einsum('kij,nj->nki',a[:,:3,:3],B)+a[None,:,:3,3]) for a,w in zip(A,sw)],2);Z=np.concatenate([w*x for (_,x,_),w in zip(T,sw)],1);r=lam
        G=np.einsum('nki,nli->nkl',Y,Y)+r*np.eye(len(nm))*.02+4*np.ones((len(nm),)*2);h=np.einsum('nki,ni->nk',Y,Z)+r*.02*Wa+4
        V=W.copy()
        for _ in range(40):
            V=np.maximum(V-(np.einsum('nkl,nl->nk',G,V)-h)/np.trace(G,axis1=1,axis2=2)[:,None],0)
        V/=np.maximum(V.sum(1,keepdims=True),1e-9);W=even(W+(V-W)*bend[:,None]);W=W*bend[:,None]+Wa*(1-bend[:,None]);W/=W.sum(1,keepdims=True)
        H=.02*np.tile(np.eye(3),(n,1,1));q=.02*B0
        for a,(_,x,w) in zip(A,T):
            K=np.einsum('nk,kij->nij',W,a)[:,:3];H+=w*np.einsum('nji,njk->nik',K[:,:,:3],K[:,:,:3]);q=q+w*np.einsum('nji,nj->ni',K[:,:,:3],x-K[:,:,3])
        C=np.linalg.solve(H,q[:,:,None])[:,:,0];B=P0+even(C-P0)*free[:,None]
    e=[1000*np.linalg.norm((lambda K:np.einsum('nij,nj->ni',K[:,:3,:3],B)+K[:,:3,3])(np.einsum('nk,kij->nij',W,a))-x,axis=1) for a,(_,x,_) in zip(A,T)]
    print('  fitted to',len(T),'poses, off by (mm, middle/most):',' '.join('%.0f/%.0f'%(np.median(x),np.percentile(x,98)) for x in e));return B,{b:W[:,i] for i,b in enumerate(nm)}
def blend(M,W,n):
    """[frames, points, 4, 4] of weighted joints"""
    A=0;s=0
    for b,w in W.items():
        w=np.broadcast_to(np.asarray(w,float),(n,));A=A+M[b][:,None]*w[None,:,None,None];s=s+w
    return A/np.maximum(s,1e-9)[None,:,None,None]
move=lambda A,P:np.einsum('...ij,...j->...i',A[...,:3,:3],P)+A[...,:3,3]
def joined(Q):
    if len(Q)==1:return Q[0]
    n=np.cumsum([0]+[len(q['P']) for q in Q]);W={b:np.concatenate([np.broadcast_to(np.asarray(q['W'].get(b,0.),float),(len(q['P']),)) for q in Q]) for b in {b for q in Q for b in q['W']}};return dict(P=np.concatenate([q['P'] for q in Q]),N=np.concatenate([q['N'] for q in Q]),F=np.concatenate([np.asarray(q['F'])+i for q,i in zip(Q,n)]),W=W)
def outer(L):
    """the outside of a skirt as one welded sheet: (rows of the part's vertices, faces, which sheet vertex each is)"""
    P,N,F=np.asarray(L['P'],float),np.asarray(L['N'],float),np.asarray(L['F']);t=P[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);out=(fn*t.mean(1)*[1,0,1]).sum(1)>0;c=np.linalg.norm(t[:,1]-t[:,0],axis=1)
    f=F[out&(N[F]*P[F]*[1,0,1]).sum(2).min(1).__gt__(0)];_,i,j=np.unique(P.round(4),axis=0,return_index=True,return_inverse=True);j=j.ravel();f=j[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];u,r=np.unique(f,return_inverse=True);return i[u],r.reshape(-1,3)
def normals(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o=np.zeros_like(P)
    for k in range(3):np.add.at(o,F[:,k],n)
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
def lid(L,ed,under):
    """nothing of a skirt stands out before the belt that holds it"""
    P=np.asarray(L['P'],float);r=np.hypot(P[:,0],P[:,2]);q=np.minimum(r,np.maximum(ed[5](P)-.0075-.002*under-.0022*((np.asarray(L['N'])*P*[1,0,1]).sum(1)<0),.05));P[:,[0,2]]*=(q/np.maximum(r,1e-6))[:,None];L['P']=P.astype(np.asarray(L['P']).dtype)
def carry(L,P0,B,n0,n1):
    """the change of the sheet P0 -> B goes over to every vertex of a level of the part"""
    P,N=np.asarray(L['P'],float),np.asarray(L['N'],float);dd,j=cKDTree(P0).query(P,4);w=1/(dd+1e-4)**2;w/=w.sum(1,keepdims=True);D=0;M=0
    for c in range(4):a,b=n0[j[:,c]],n1[j[:,c]];D=D+w[:,[c]]*(B[j[:,c]]+turn(a,b,P-P0[j[:,c]]));M=M+w[:,[c]]*turn(a,b,N)
    L['P']=D.astype(np.asarray(L['P']).dtype);L['N']=(M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9)).astype(np.asarray(L['N']).dtype)
class Own:
    """a piece of the outfit's own cloth (Atelier.coat), handled like a new skirt"""
    sk=True
    def __init__(s,g,sh,v,pin,name,strands=None):
        q=g.e.sh[sh];s.q,s.v,s.pin,s.name,s.g,s.sh=q,v,pin,name,g,sh;f=g.e.faces(sh,0);f=f[np.isin(f,v).all(1)];r=np.full(len(q['P']),-1);r[v]=np.arange(len(v));F=r[f];P=np.asarray(q['P'][v],float);nm=[str(b) for b in q['bone']];W={}
        for c in range(q['W'].shape[1]):
            for j in np.unique(q['I'][v,c]):W[nm[j]]=W.get(nm[j],0)+np.where(q['I'][v,c]==j,q['W'][v,c],0)
        s.L=[dict(P=P,N=normals(P,F),F=F,W=W)];s.strands=strands;s.P0=P.copy()
    def sheet(s):
        """what is laid as cloth: without the strands of a fringe, which hang on from its edge as they are"""
        L=dict(s.L[0]);P,F=np.asarray(L['P'],float),np.asarray(L['F']);W={b:np.broadcast_to(np.asarray(w,float),(len(P),)) for b,w in L['W'].items()}
        if s.strands is not None:F=F[~s.strands[F].any(1)]
        n0=np.asarray(L['N'],float);t=P[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);F=F[((fn*t.mean(1)*[1,0,1]).sum(1)>0)&((n0[F]*P[F]*[1,0,1]).sum(2).min(1)>0)];u,i,j=np.unique(P.round(4),axis=0,return_index=True,return_inverse=True);P=P[i];W={b:w[i] for b,w in W.items()};F=j.ravel()[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        for _ in range(3):   # the game's cloth is coarse: laid in triangles of a centimetre, it falls round
            e=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[2,0]]],1);l=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1)
            if np.median(l)<.013 or len(F)>14000:break
            _,ix=np.unique(P.round(5),axis=0,return_inverse=True);ix=ix.ravel();u,j=np.unique(e,axis=0,return_inverse=True);j=j.ravel()+len(P);m=len(F);a,b,c=F.T;p,q,r=j[:m],j[m:2*m],j[2*m:];P=np.r_[P,(P[u[:,0]]+P[u[:,1]])/2];W={k:np.r_[w,(w[u[:,0]]+w[u[:,1]])/2] for k,w in W.items()};F=np.r_[np.stack([a,p,r],1),np.stack([p,b,q],1),np.stack([r,q,c],1),np.stack([p,q,r],1)]
        k=np.unique(F);r=np.zeros(len(P),int);r[k]=np.arange(len(k));P=P[k];F=r[F];return dict(P=P,N=normals(P,F),F=F,W={b:w[k] for b,w in W.items()})
    def back(s):
        if getattr(s,'moved',False):s.g.e.weigh(s.sh,s.v,{b:w for b,w in s.L[0]['W'].items() if np.max(w)>1e-4})
        s.q['P'][s.v]=s.L[0]['P'];s.q['done'][s.v]=True
def worn(g,n,k):
    """the points of shape n that wear() lays on a new skirt"""
    m=np.zeros(k,bool)
    for w in getattr(g,'wears',[]):
        if w[0]==n:m[w[1]]=True
    return m
def drape(g,**opt):
    S=[p for p in g.parts if getattr(p,'sk',False) and not getattr(p,'game',False) and p.L[0]['P'][:,1].max()>.86]   # Atelier.gown hangs like the game's own skirts and is not laid on the legs
    g.own=[Own(g,*c) for c in getattr(g,'coats',[])];S+=g.own
    if not S or getattr(g,'nodrape',False) or os.environ.get('NODRAPE'):return
    opt={**getattr(g,'drapeopt',{}),**opt};import hipref
    many=[] if os.environ.get('ONEPOSE') else seats(g.m);M=many[0][0] if many else pose(g.m);TG=[]
    def lie(M):
        solids=[]
        # what it lies on: the legs of the body type (their upper end, turned outwards in the saddle, drawn in inside the hip), new trousers or shorts, and the hips
        tri=lambda n,m:(lambda i,j:np.r_[np.stack([i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m],1),np.stack([i*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m],1)])(*(x.ravel() for x in np.meshgrid(np.arange(n-1),np.arange(m),indexing='ij')))
        y=np.arange(.94,.38,-.015);t=np.arange(0,360,10.);Y_,A_=(x.ravel() for x in np.meshgrid(y,t,indexing='ij'))
        for sd in(1,-1):
            X=g.point(np.full(len(Y_),sd),Y_,A_,g.under(Y_,A_)*(1-.55*np.clip((Y_-.865)/.075,0,1)**1.5)+.001);W=g.weights(X);solids.append((move(blend(M,{b:w for b,w in W.items() if b in M},len(X)),X),tri(len(y),36)[:,::sd]))
        for p in g.parts:
            if p.name=='trousers':
                L=p.L[min(1,len(p.L)-1)];W=L['W'] or g.weights(np.asarray(L['P'],float));solids.append((move(blend(M,{b:w for b,w in W.items() if b in M},len(L['P'])),np.asarray(L['P'],float)),np.asarray(L['F'])))
        for n,q in g.e.sh.items():   # plates, stockings and guards of its own on the thighs
            if 'hadow' in n or 'Body' in n or 'Grad' in n or not len(q['P']):continue
            P=np.asarray(q['P'],float);nm=[str(x) for x in q['bone']];leg=np.array([bool(re.search('Leg|Knee',x)) for x in nm]);l=np.where(leg[q['I']],q['W'],0).sum(1);f=g.e.faces(n,0);f=f[(q['drop'][f]!=9).all(1)&(l[f]>.6).all(1)&(P[f][:,:,1]<1.0).all(1)&(P[f][:,:,1]>.45).all(1)];f=f[~worn(g,n,len(P))[f].any(1)]   # not the outfit's own skirt, which comes to lie on the new one: the cloth crumpled on it
            pc=g.e.pieces(n);big=[i for i in np.unique(pc[f[:,0]]) if (np.ptp(P[np.unique(f[pc[f[:,0]]==i])],0)[[0,1]]>(.08,.12)).all()];f=f[np.isin(pc[f[:,0]],big)]   # no pendants
            if len(f)<20:continue
            u,r=np.unique(f,return_inverse=True);W={}
            for c in range(q['W'].shape[1]):
                for j in np.unique(q['I'][u,c]):W[nm[j]]=W.get(nm[j],0)+np.where(q['I'][u,c]==j,q['W'][u,c],0)
            solids.append((move(blend(M,{b:w for b,w in W.items() if b in M},len(u)),P[u]),r.reshape(-1,3)))
        y=np.arange(1.12,.85,-.01);t=np.arange(0,360,5.);R=g.hips(y,t,[]);X=np.stack([R*np.sin(np.radians(t)),np.repeat(y[:,None],72,1),R*np.cos(np.radians(t))],-1).reshape(-1,3);W=hipref.weights(g.e,X);solids.append((move(blend(M,W,len(X)),X),tri(len(y),72)))
        SX=[];SN=[];bc=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[3,3,0],[0,3,3],[3,0,3]],float);bc/=bc.sum(1,keepdims=True)
        for (F_,f) in solids[:-1]:   # legs, trousers, plates as they are in the saddle
            X=F_[-1];T=X[f];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-10;n=n[k]/l[k][:,None];SX.append(np.einsum('ij,fjk->fik',bc,T[k]).reshape(-1,3));SN.append(np.repeat(n,len(bc),0))
        SX,SN=np.concatenate(SX),np.concatenate(SN);SK=cKDTree(SX)
        def clear(Q,n,cap):
            """cloth that begins inside a thigh begins on it: out along the cloth's own outside to where the leg ends, its neighbours with it (Blender does not free a cloth that starts within a body)"""
            dd,jj=SK.query(Q,3);h=((Q[:,None]-SX[jj])*SN[jj]).sum(2).mean(1);z=np.flatnonzero((h<.004)&(dd[:,0]<.09));u=np.zeros(len(Q))
            for v in z:
                c=np.array(SK.query_ball_point(Q[v],.10),int)
                if not len(c):continue
                d=SX[c]-Q[v];t=d@n[v];k=(t>-.004)&(np.linalg.norm(d-t[:,None]*n[v],axis=1)<.012)&(SN[c]@n[v]>.15)
                if k.any():u[v]=min(t[k].max()+.005,cap[v])
            if not len(z):return Q
            T=cKDTree(Q);D,J=T.query(Q,min(120,len(Q)),distance_upper_bound=.06);ok=np.isfinite(D);J=np.where(ok,J,0);w=np.where(ok,np.exp(-(np.where(ok,D,1)/.022)**2),0);m=np.where(ok&(D<.03),u[J],0).max(1);s_=np.maximum((m[J]*w).sum(1)/w.sum(1),u);return Q+n*np.minimum(s_,cap)[:,None]
        return solids,SX,SN,SK,clear
    more=opt.get('more',.03 if not many else .008);done=[];ed=getattr(g,'held',None)   # seated, a skirt needs a little more length to reach over the thigh
    for p in S:
        if isinstance(p,Own):continue
        for L in {id(l):l for l in p.L}.values():
            P=np.asarray(L['P'],float).copy();an=np.round(np.degrees(np.arctan2(P[:,0],P[:,2]))/5).astype(int)%72;lo=np.full(72,9.);np.minimum.at(lo,an,P[:,1]);k=lo<9;lo=np.interp(np.arange(72),np.arange(72)[k],lo[k],period=72)[an];hi=np.interp(an*5.,np.arange(73)*5.,np.r_[ed[2],ed[2][:1]]) if ed else P[:,1].max()-.012;t=np.clip((hi-.05-P[:,1])/np.maximum(hi-lo-.12,.03),0,1);P[:,1]-=more*t;L['P']=P.astype(np.asarray(L['P']).dtype)
    w_=getattr(g,'weld',[]);halves=[p for p in S if p.name in w_];mates=lambda p:halves if p.name in w_ else [p]   # halves with pictures of their own are one sheet, sewn together at the front and behind
    wide=lambda p:len(np.unique(np.round(np.degrees(np.arctan2(p.L[0]['P'][:,0],p.L[0]['P'][:,2]))/5)))>=14;tabs=[p for p in S if not wide(p)];S=[p for p in S if wide(p)]
    if not S:return
    if len(S)>1:   # layers over one another move as one: the one with the lowest hem (all round) is laid, the others lie on it at their own distance. Panels side by side are all laid
        cov=lambda p:set((np.round(np.degrees(np.arctan2(p.L[0]['P'][:,0],p.L[0]['P'][:,2]))/5)%72).astype(int).tolist());low=lambda p:np.median(np.sort(p.L[0]['P'][:,1])[:200]);R_=sorted(S,key=lambda p:(len(cov(p))<30,low(p)));keep=[];seen=set()
        wn=getattr(g,'weld',[]);one=next((p for p in R_ if p.name in wn),None);R_=[p for p in R_ if p.name not in wn or p is one]
        for p in R_:
            c=cov(p) if p is not one else set(range(72))
            if len(c&seen)>.6*len(c):tabs.append(p)
            else:keep.append(p);seen|=c
        S=keep
    S=sorted(S,key=lambda p:np.median(np.hypot(*np.asarray(p.L[0]['P'])[:,[0,2]].T)));SH=[]
    for p in S:
        L=joined([x.L[0] for x in mates(p)]);L=p.sheet() if isinstance(p,Own) else L;row,F=outer(L);P=np.asarray(L['P'],float)[row];W={b:np.broadcast_to(np.asarray(w,float),(len(L['P']),))[row] for b,w in L['W'].items()};an=np.degrees(np.arctan2(P[:,0],P[:,2]))%360
        e=np.interp(an,np.arange(73)*5.,np.r_[ed[2],ed[2][:1]]) if ed else P[:,1].max()-.012;e=p.pin+.10 if isinstance(p,Own) else np.minimum(e,1.02);pin=np.clip((P[:,1]-e+.085)/.08,0,1);pin=pin*pin*(3-2*pin);SH.append((p,row,F,P,W,pin,L,e))
    runs=[]
    with tempfile.TemporaryDirectory() as tmp:
        for q,M in enumerate([x[0] for x in many] or [M]):   # every saddle and clip by itself, all at once
            solids,SX,SN,SK,clear=lie(M);cloth=[];K=[]
            for p,row,F,P,W,pin,L,e in SH:
                A=blend(M,{b:w for b,w in W.items() if b in M},len(P));st=move(A[-1:],P)
                if isinstance(p,Own):
                    for _ in range(2):st=clear(st[0],normals(st[0],F),(lambda t:.10*t*t*(3-2*t))(np.clip((e-.045-P[:,1])/.09,0,1)))[None]
                cloth.append((st,F,np.maximum(pin,opt.get('hold',.02))));K.append((p,row,F,A[-1],P,pin,L))
            dat=pickle.dumps(dict(solids=[(X[-1:],f) for X,f in solids],cloth=cloth,settle=opt.get('settle',36),opt=opt));open(f'{tmp}/i{q}','wb').write(dat);kp=os.environ.get('DRAPE_KEEP');kp=kp and os.path.join(kp,hashlib.md5(dat).hexdigest())   # DRAPE_KEEP: a folder that remembers what was laid before
            runs.append([None if kp and os.path.exists(kp) else subprocess.Popen([BPY,HERE+'/drape_bl.py',f'{tmp}/i{q}',f'{tmp}/o{q}'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True),SX,SN,SK,M,K,kp])
        for q,r in enumerate(runs):
            kp=r.pop()
            if r[0] is not None:
                er=r[0].communicate()[1]
                if r[0].returncode:raise RuntimeError(er[-2000:])
                if kp:shutil.copy(f'{tmp}/o{q}',kp+'.%d'%os.getpid());os.replace(kp+'.%d'%os.getpid(),kp)
            r.append(pickle.load(open(kp if kp else f'{tmp}/o{q}','rb')))
    _,SX,SN,SK,M,K,out=runs[0]
    for (p,row,F,A,P0,pn,L_),X in zip(K,out):
        FW=None
        if many:
            z=next(i for i,x in enumerate(K) if x[0] is p);W1=SH[z][4];B,FW=fitted(P0,P0+(move(np.linalg.inv(A),X)-P0)*.3*(1-pn[:,None]),W1,[(r[4],r[6][z],many[i][3]) for i,r in enumerate(runs)],1-pn,(lambda t:t*t*(3-2*t))(np.clip((SH[z][7]-.03-P0[:,1])/float(os.environ.get('BD','.13')),0,1)))
        B=move(np.linalg.inv(A),X) if FW is None else B;d_,j=cKDTree(P0).query(P0,90);w=np.exp(-.5*(d_/opt.get('even',.030))**2);w/=w.sum(1,keepdims=True)
        if FW is None:B=P0+((B-P0)[j]*w[:,:,None]).sum(1)*(1-pn[:,None])   # the fall of the cloth is taken over, its pleats stay the designed ones
        for SX,SN,SK,A in [(r[1],r[2],r[3],(blend(r[4],{b:w for b,w in FW.items() if b in r[4]},len(P0))[-1])) for r in runs]*2 if FW else [(SX,SN,SK,A)]:
            for _ in range(2):   # and nothing of the leg comes through where it was evened out
                Q=move(A,B);dd,jj=SK.query(Q,3);h=((Q[:,None]-SX[jj])*SN[jj]).sum(2).mean(1);u=np.where((dd[:,0]<(.07 if isinstance(p,Own) else .04))&(dd[:,0]**2-np.minimum(h,0)**2<.012**2)&(pn<.9),np.clip(.0045-h,0,.06 if isinstance(p,Own) else .03),0)
                if u.max()<3e-4:break
                w3=np.exp(-.5*(d_/.012)**2);w3/=w3.sum(1,keepdims=True);m=np.where(d_<.02,u[j],0).max(1);u=np.maximum((m[j]*w3).sum(1),u);nn=SN[jj].mean(1);nn=(nn[j]*w3[:,:,None]).sum(1);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);B=move(np.linalg.inv(A),Q+nn*u[:,None])
        d=np.linalg.norm(B-P0,axis=1);n0,n1=normals(P0,F),normals(B,F);print('  drape',p.name,len(P0),'moved %.0f mm, most %.0f'%(1000*np.median(d),1000*d.max()));done.append((P0,B,n0,n1,L_,row))
        for L in {id(l):l for x in mates(p) for l in x.L}.values():
            if FW:
                dd,jj=cKDTree(P0).query(np.asarray(L['P'],float),4);w_4=1/(dd+1e-3)**2;w_4/=w_4.sum(1,keepdims=True);L['W']={b:(w[jj]*w_4).sum(1) for b,w in FW.items() if w.max()>1e-4}
                if isinstance(p,Own):p.moved=True
            carry(L,P0,B,n0,n1)
            if isinstance(p,Own) and p.strands is not None and p.strands.any():   # each strand as a whole off the leg it would cut into
                P_=p.P0;F_=np.asarray(L['F']);F_=F_[p.strands[F_].all(1)];ix=np.unique(P_.round(5),axis=0,return_inverse=True)[1].ravel();import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components
                G=ix[F_];co=connected_components(sp.coo_matrix((np.ones(2*len(G)),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(ix.max()+1,)*2),False)[1][ix];T0=cKDTree(P0);W={b:np.broadcast_to(np.asarray(w,float),(len(P_),)) for b,w in L['W'].items()}
                for c in np.unique(co[p.strands]):
                    z=np.flatnonzero(p.strands&(co==c));q=P_[z];t=q[q[:,1]>q[:,1].max()-.004].mean(0);j=T0.query(t)[1];nn=lambda n:np.repeat(n[j][None],len(z),0);R=B[j]+turn(nn(n0),nn(n1),q-P0[j])
                    for b in W:W[b]=W[b].copy() if not W[b].flags.writeable else W[b];W[b][z]=np.asarray(np.broadcast_to(np.asarray(L_['W'].get(b,0.),float),(len(L_['P']),)))[row[j]]
                    A_=blend(M,{b:w[z[:1]] for b,w in W.items() if b in M},1)[-1];A_=np.repeat(A_,len(z),0);Q=move(A_,R);dd,jj=SK.query(Q,3);h=((Q[:,None]-SX[jj])*SN[jj]).sum(2).mean(1);u=np.where(dd[:,0]<.04,np.clip(.004-h,0,.03),0);k=u.argmax();R=move(np.linalg.inv(A_),Q+SN[jj[k]].mean(0)*u[k]);L['P'][z]=R
                L['W']=W;p.moved=True
            if ed and not isinstance(p,Own):lid(L,ed,1)
        if isinstance(p,Own):p.back()
    if tabs:   # strips and tabs lie on the outermost skirt as if sewn on: they take its fall and its joints
        P0,B,n0,n1=(np.concatenate([z[i] for z in done]) for i in range(4));T=cKDTree(P0);nb=sorted({b for z in done for b in z[4]['W']});C0=np.concatenate([np.stack([np.broadcast_to(np.asarray(z[4]['W'].get(b,0.),float),(len(z[4]['P']),))[z[5]] for b in nb],1) for z in done])
        for p in tabs:
            for L in {id(l):l for l in p.L}.values():
                P=np.asarray(L['P'],float);an=np.degrees(np.arctan2(P[:,0],P[:,2]))%360;e=np.interp(an,np.arange(73)*5.,np.r_[ed[2],ed[2][:1]]) if ed else P[:,1].max()-.03;t=np.clip((e-.005-P[:,1])/.03,0,1);dd,j=T.query(P,4);w=1/(dd+1e-3)**2;w/=w.sum(1,keepdims=True);W={}
                for b in set(L['W'])|set(nb):
                    x=np.broadcast_to(np.asarray(L['W'].get(b,0.),float),(len(P),));y_=C0[:,nb.index(b)] if b in nb else np.zeros(len(C0));x=x*(1-t)+(y_[j]*w).sum(1)*t
                    if x.max()>1e-4:W[b]=x
                L['W']=W;carry(L,P0,B,n0,n1)
                if ed and wide(p):lid(L,ed,0)
    g._bg=None;g.draped=True
def turn(a,b,x):
    """x turned by the smallest turn that carries a into b"""
    v=np.cross(a,b);c=(a*b).sum(1,keepdims=True);k=1/np.maximum(1+c,.05);return x+np.cross(v,x)+k*np.cross(v,np.cross(v,x))

POSES=(('W2','IdleLoop',.35),('W1','IdleLoop',.35),('W2','IdleLoop',.8))
def tuck(g):
    """what lies under a new skirt stays under it in the saddle: legs, stockings and shorts are drawn in where they touch or pass the cloth (nothing at the hem, so the thigh leaves the skirt in its full size)"""
    if not getattr(g,'draped',False):return
    S=[p for p in g.parts if getattr(p,'sk',False) and p.L[0]['P'][:,1].max()>.86 and len(np.unique(np.round(np.degrees(np.arctan2(p.L[0]['P'][:,0],p.L[0]['P'][:,2]))/5)))>=14]+getattr(g,'own',[])
    if not S:return
    sheets=[]
    for p in S:
        L=p.L[0];row,F=outer(L);P=np.asarray(L['P'],float)[row];W={b:np.broadcast_to(np.asarray(w,float),(len(L['P']),))[row] for b,w in L['W'].items()};e=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[2,0]]],1);e,c=np.unique(e,axis=0,return_counts=True);rim=np.unique(e[c==1]);an=np.round(np.degrees(np.arctan2(P[:,0],P[:,2]))/10).astype(int)%36;md=np.array([np.median(P[an==k,1]) if (an==k).any() else 9. for k in range(36)]);top=rim[P[rim,1]>md[an[rim]]];low=np.setdiff1d(rim,top)
        far=lambda r:cKDTree(P[r]).query(P)[0] if len(r) else np.full(len(P),1.);sheets.append((P,F,W,np.clip((far(low)-.012)/.022,0,1)*np.clip((far(top)-.004)/.02,0,1)))
    b0=[(P[F].mean(1),normals(P,F)[F].mean(1)) for P,F,_,_ in sheets];BX,BN=(np.concatenate([b[i] for b in b0]) for i in(0,1));BT=cKDTree(BX)
    def side(X):
        d,j=BT.query(X,3);h=((X[:,None]-BX[j])*BN[j]).sum(2).mean(1);return h,d[:,0]**2-np.minimum(np.abs(h),d[:,0])**2<.012**2
    U=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or not len(q['P']):continue
        nm=[str(x) for x in q['bone']];leg=np.array([bool(re.search('Leg|Knee|Hip|Buttock|Thigh',x)) for x in nm]);l=np.where(leg[q['I']],q['W'],0).sum(1);v=np.flatnonzero((q['drop']!=9)&(l>.5)&(q['P'][:,1]>.45)&(q['P'][:,1]<1.02));v=np.setdiff1d(v,np.concatenate([o.v for o in getattr(g,'own',[]) if o.sh==n]+[np.zeros(0,int)]));v=v[~worn(g,n,len(q['P']))[v]]
        if len(v)<30:continue
        if 'Body' not in n:   # belts, tabs and pendants lie over the cloth: only pieces that are under it as designed
            pc=g.e.pieces(n)[v];h,l_=side(np.asarray(q['P'][v],float));k=l_&(np.abs(h)<.05);v=v[np.isin(pc,[i for i in np.unique(pc) if (k&(pc==i)).sum()>5 and np.mean(h[k&(pc==i)]>.0005)<.25])]
            if len(v)<30:continue
        W={}
        for c in range(q['W'].shape[1]):
            for j in np.unique(q['I'][v,c]):W[nm[j]]=W.get(nm[j],0)+np.where(q['I'][v,c]==j,q['W'][v,c],0)
        U.append([q,v,W,np.asarray(q['P'][v],float),np.zeros(len(v),bool)])
    for p in g.parts:
        if p.name!='trousers':continue
        for L in {id(l):l for l in p.L}.values():P=np.asarray(L['P'],float);U.append([L,None,L['W'] or g.weights(P),P,np.zeros(len(P),bool)])
    bc=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[1,0,0]],float);bc/=bc.sum(1,keepdims=True);most=0
    for ps in POSES:
        try:M={b:x[-1:] for b,x in pose(g.m,2,*ps).items()}
        except Exception as e:print('  tuck: no',ps,type(e).__name__);continue
        SX=[];SN=[];SH=[]
        for P,F,W,hem in sheets:
            Q=move(blend(M,{b:w for b,w in W.items() if b in M},len(P))[0],P);n=normals(Q,F);SX.append(np.einsum('ij,fjk->fik',bc,Q[F]).reshape(-1,3));SN.append(np.einsum('ij,fjk->fik',bc,n[F]).reshape(-1,3));SH.append(np.einsum('ij,fj->fi',bc,hem[F]).ravel())
        SX,SN,SH=map(np.concatenate,(SX,SN,SH));T=cKDTree(SX)
        for u in U:
            q,v,W,P,hit=u;A=blend(M,{b:w for b,w in W.items() if b in M},len(P))[0]
            for _ in range(2):
                X=move(A,P);dd,j=T.query(X,4);h=((X[:,None]-SX[j])*SN[j]).sum(2);lat=dd[:,0]**2-np.minimum(np.abs(h[:,0]),dd[:,0])**2<.010**2;d=np.where((dd[:,0]<.035)&lat,np.clip(h.max(1)+.0045,0,.028),0)*SH[j].min(1)
                if d.max()<4e-4:break
                src=np.flatnonzero(d>4e-4);r,i=cKDTree(P[src]).query(P,min(12,len(src)),distance_upper_bound=.03);r=np.atleast_2d(r.T).T;i=np.atleast_2d(i.T).T;ok=np.isfinite(r);i=np.where(ok,i,0);f=np.where(ok,d[src][i]*(1-np.where(ok,r,0)/.03),0).max(1)*SH[j].min(1);f=np.maximum(f,d);nn=SN[j].mean(1);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);P=move(np.linalg.inv(A),X-nn*f[:,None]);hit|=f>1e-4;most=max(most,f.max())
            u[3],u[4]=P,hit
    n=0
    for q,v,W,P,hit in U:
        n+=int(hit.sum())
        if v is None:q['P']=np.where(hit[:,None],P,q['P']).astype(np.asarray(q['P']).dtype)
        else:q['P'][v[hit]]=P[hit];q['done'][v[hit]]=True
    print('  tucked under the skirt',n,'most %.0f mm'%(1000*most))

def cutunder(g):
    """where one new skirt lies over another, the lower one goes out of sight a hand's breadth above the upper one's hem: two sheets that lie on one another there cut through each other in the raised lap (patches of the petticoat in the gown, CD_050y)"""
    S=[p for p in g.parts if getattr(p,'sk',False) and p.L[0]['P'][:,1].max()>.9 and not getattr(p,'open',False)]
    bc=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[1,0,0]],float);bc/=bc.sum(1,keepdims=True);Z=[]
    for p in S:
        L=p.L[0];row,F=outer(L);P=np.asarray(L['P'],float)[row]
        if len(F)<20:Z.append(None);continue
        n=normals(P,F);e=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[2,0]]],1);e,c=np.unique(e,axis=0,return_counts=True);rim=np.unique(e[c==1]);an=np.round(np.degrees(np.arctan2(P[:,0],P[:,2]))/5).astype(int)%72;hi=np.full(72,-9.);np.maximum.at(hi,an,P[:,1]);lo=np.full(72,9.);np.minimum.at(lo,an,P[:,1]);low=rim[P[rim,1]<(.35*lo+.65*hi)[an[rim]]];far=cKDTree(P[low]).query(P)[0] if len(low) else np.full(len(P),1.)
        X=np.einsum('ij,fjk->fik',bc,P[F]).reshape(-1,3);N=np.einsum('ij,fjk->fik',bc,n[F]).reshape(-1,3);Z.append((cKDTree(X),X,N,np.einsum('ij,fj->fi',bc,far[F]).ravel()))
    # the sides of a panel are rims as well: only what lies well inside it is covered
    for i,p in enumerate(S):
        for j,r in enumerate(S):
            if j<=i or Z[i] is None or Z[j] is None:continue
            T,X,N,far=Z[j];Pi=Z[i][1];d,k=T.query(Pi);h=((Pi-X[k])*N[k]).sum(1);z=d<.03
            if z.sum()<30 or np.median(h[z])>.004:continue   # not under it (the parts are in the order they are worn)
            n=0
            for L in {id(l):l for l in p.L}.values():
                P=np.asarray(L['P'],float);d,k=T.query(P);h=((P-X[k])*N[k]).sum(1);lat=np.sqrt(np.maximum(d*d-h*h,0));c=(d<.045)&(lat<.014)&(far[k]>.030);f=np.asarray(L['F']);w=c[f].all(1);n+=int(w.sum());L['F']=L['F'][~w]
            if n:print('  %s under %s: %d faces out of sight'%(p.name,r.name,n))

def hemline(a,y,n=48):
    """the lowest height of a skirt in every direction, evenly from one direction to the next: a hem that runs up and down on foot comes to lie along the new one"""
    import scipy.ndimage as nd
    j=np.round(a/(360/n)).astype(int)%n;m=np.full(n,9.);np.minimum.at(m,j,y);k=m<8;m=np.interp(np.arange(n),np.arange(n)[k],m[k],period=n);m=nd.gaussian_filter1d(nd.minimum_filter1d(m,3,mode='wrap'),1.5,mode='wrap');return np.interp(a%360,np.arange(n+1)*360./n,np.r_[m,m[:1]])
def hide(layers):
    """what of the lower layers of cloth lies well inside the upper one is out of sight: it goes, or the two cut through each other"""
    import scipy.ndimage as nd
    LL,rec,out=layers[-1]
    if len(layers)<2 or out<=0 or os.environ.get('NOHIDE'):return
    s=next(i for i,x in enumerate(rec) if x);t,ang,u,_=rec[s];f=LL[s]['F'];f=f[u[f].all(1)];b=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]]);a=np.radians(ang);T=np.einsum('ij,fj->fi',b,t[f]).ravel();c=np.einsum('ij,fj->fi',b,np.cos(a)[f]).ravel();s_=np.einsum('ij,fj->fi',b,np.sin(a)[f]).ravel();A=np.degrees(np.arctan2(s_,c))%360
    C=np.zeros((60,120),bool);C[np.clip((T/.025).astype(int)+10,0,59),(A/3).astype(int)%120]=True;C=np.pad(C,((0,0),(8,8)),mode='wrap');C=nd.binary_closing(C,np.ones((3,3)));C=nd.binary_erosion(C,np.ones((9,13)))[:,8:-8];n=0
    for L2,rec2,_ in layers[:-1]:
        for x,r in zip(L2,rec2):
            if not r:continue
            m=C[np.clip((r[0]/.025).astype(int)+10,0,59),((r[1]%360)/3).astype(int)%120]&(r[0]<.92)&r[2];k=m[x['F']].all(1);n+=int(k.sum());x['F']=x['F'][~k]
    print('  out of sight under the next layer',n,'faces')
def _two(t):
    """pairs of places as one value each"""
    return np.ascontiguousarray(t).view('V48')[:,0]
def finer(P,N,D,F,step,rest=(),joint=None):
    """a coarse mesh of the game divided until no edge is longer than step (a skirt with a few large boards cut through the layer over it when the legs were raised under it): new points lie on the round surface the normals describe;
    D: columns that take the mean of the two ends; rest: positions that go along (n x 3 each) with straight means;
    joint: edges (n x 2 x 3) shared with cloth that is not divided: they stay whole, or the joint shows fine cracks"""
    tie=lambda e:np.sort((np.asarray(e).round(5)+0.).view('f8,f8,f8')[:,:,0],1);lock=np.unique(tie(joint),axis=0) if joint is not None and len(joint) else None
    P=np.asarray(P,float);N=np.asarray(N,float);D=np.asarray(D,float);F=np.asarray(F);rest=[np.asarray(r,float) for r in rest]
    for turn in range(5):
        E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);key,ix=np.unique(P.round(5),axis=0,return_inverse=True);ix=ix.ravel();a,b=ix[E[:,0]],ix[E[:,1]];code=np.minimum(a,b)*len(key)+np.maximum(a,b);long=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)>step
        if lock is not None:long&=~np.isin(_two(tie(P[E])),_two(lock))
        cut=np.unique(code[long])
        if not len(cut) or len(P)>30000:break
        c=np.isin(code,cut);m=len(F);u,inv=np.unique(np.sort(E[c],1),axis=0,return_inverse=True);id_=np.full(3*m,-1);id_[np.flatnonzero(c)]=len(P)+inv.ravel();p,r,t=id_.reshape(3,m);i,j=u.T
        # one normal per place, whichever side of the cloth a point belongs to
        ref=np.zeros((len(key),3));first=np.unique(ix,return_index=True)[1];ref=N[first];sg=np.where((N*ref[ix]).sum(1)<0,-1.,1.);M=np.zeros((len(key),3));np.add.at(M,ix,N*sg[:,None]);M/=np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9)
        mid=(P[i]+P[j])/2;ni,nj=M[ix[i]],M[ix[j]];k=(np.abs((ni*nj).sum(1))>.35)[:,None];back=lambda x,q,n:x-((x-q)*n).sum(1,keepdims=True)*n;l=np.linalg.norm(P[i]-P[j],axis=1,keepdims=True);d=.6*((back(mid,P[i],ni)+back(mid,P[j],nj))/2-mid);d=np.where(k,d*np.minimum(1,.10*l/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9)),0)
        n_=N[i]+N[j];n_=np.where(np.linalg.norm(n_,axis=1,keepdims=True)<.2,N[i],n_);P=np.r_[P,mid+d];N=np.r_[N,n_/np.linalg.norm(n_,axis=1,keepdims=True)];D=np.r_[D,(D[i]+D[j])/2];rest=[np.r_[x,(x[i]+x[j])/2] for x in rest]
        A,B,C=F.T;k=(p>=0)*1+(r>=0)*2+(t>=0)*4;out=[]
        for q,T in {0:'ABC',1:'ApC pBC',2:'BrA rCA',4:'CtB tAB',3:'Apr pBr ArC',6:'Brt rCt BtA',5:'Ctp tAp CpB',7:'Apt pBr trC prt'}.items():
            g=k==q
            if g.any():z=dict(A=A[g],B=B[g],C=C[g],p=p[g],r=r[g],t=t[g]);out+=[np.stack([z[x] for x in w],1) for w in T.split()]
        F=np.concatenate(out)
    return P,N,D,F,rest
def turned(P0,P1,N,F):
    """the game's own shading normals N, turned as the cloth between P0 and P1 turned"""
    key,ix=np.unique(P0.round(5),axis=0,return_inverse=True);ix=ix.ravel();ref=N[np.unique(ix,return_index=True)[1]];sg=((N*ref[ix]).sum(1)<0).astype(int);k=ix*2+sg;R=[]
    f0=np.cross(P0[F[:,1]]-P0[F[:,0]],P0[F[:,2]]-P0[F[:,0]]);s=np.sign((f0*(N[F[:,0]]+N[F[:,1]]+N[F[:,2]])).sum(1));s[s==0]=1
    for P in(P0,P1):
        fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*s[:,None];S=np.zeros((2*len(key),3))
        for c in range(3):np.add.at(S,k[F[:,c]],fn)
        S=S[k];R.append(S/np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-12))
    a,b=R;x=np.cross(a,b);sn=np.linalg.norm(x,axis=1);cs=(a*b).sum(1);x/=np.maximum(sn,1e-9)[:,None];r=N*cs[:,None]+np.cross(x,N)*sn[:,None]+x*((x*N).sum(1)*(1-cs))[:,None];r=np.where((sn+np.abs(cs)>.5)[:,None],r,N);return r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9)
def _low(f,ang):
    """low as a function of the direction: f(degrees from the front), or f(degrees, side) with side 1 on the left for a hem cut slanting"""
    a=(np.asarray(ang,float)+180)%360-180;return f(np.abs(a)) if f.__code__.co_argcount==1 else f(np.abs(a),np.sign(a))
def _arch(low,H):
    return lambda a:low+H(np.abs(a))-H(np.array(90.))
def wear(g):
    """the outfit's own skirt goes on in one piece from the waist (owner, 2026-12-28: "Compare to their normal version???"): below the waist its cloth lies on the new skirt that was made and draped for the saddle, height by height
    and direction by direction, with its own pleats, seams, border and fringe; then that skirt goes. Atelier.own names the pieces. Its mesh is divided finely first (finer): the cloth becomes parts of the riding version with the outfit's own picture (home, old), the coarse faces go"""
    import scipy.ndimage as nd
    from scipy.interpolate import LinearNDInterpolator   # evenly from point to point: from the few nearest ones the edges of narrow panels came out in steps
    from kit import Part;from rideredit import raw,unpack
    G_=getattr(g,'wears',[]);TOP={};LAY={};g.fine_={}   # TOP, per guide: how far out the layers put on so far reach, by direction and share
    for num,(sh,v,name,y0,low0,band,mid,H,out,relief,wide,sew,fold) in enumerate(G_):
        p=next(p for p in g.parts if p.name==name);L=p.L[0];row,F=outer(L);Q=np.asarray(L['P'],float)[row];n=normals(Q,F);W={b:np.broadcast_to(np.asarray(w,float),(len(L['P']),))[row] for b,w in L['W'].items()};q=g.e.sh[sh]
        if not len(v):print('  NOTHING to lay on',name);continue
        if fold and isinstance(low0,(int,float)):low0=_arch(low0,H)   # the hem rises over horn and back of the saddle: more is turned up there, or the cloth was squeezed into what is left (Zenzele's front came out crumpled)
        # where each point of the guide was: direction and share of the way from the waist to its hem, as it was drawn
        A0=p.angle[row];T0=p.share[row];wrap=np.r_[np.arange(len(A0)),np.flatnonzero(A0<-120),np.flatnonzero(A0>120)];off=np.r_[np.zeros(len(A0)),np.full((A0<-120).sum(),360.),np.full((A0>120).sum(),-360.)];U=np.c_[(A0[wrap]+off)/60.,T0[wrap]];one=np.unique(U.round(4),axis=0,return_index=True)[1];wrap,U=wrap[one],U[one]
        names_=list(W);M_=np.stack([W[b] for b in names_],1);tab=LinearNDInterpolator(U,np.c_[Q,n,M_][wrap]);near=cKDTree(U);k=lambda a:nd.gaussian_filter(a,(2.,2.5),mode=('nearest','wrap'))
        def lay(X,env=None,first=False,thin=0.):
            """points X of the outfit -> where they lie now, how much of it counts, joints, share t and direction"""
            ang=np.degrees(np.arctan2(X[:,0],X[:,2]));y=np.minimum(X[:,1],y0)
            if getattr(g,'warp',None):ang=g.warp(ang,X[:,1])   # f(degrees, height on foot): closes a slit that opens wide towards the long hem, so that the short skirt covers the lap with its border
            if wide:ang=np.where(X[:,2]>0,np.degrees(X[:,0]/wide),((180-np.degrees(X[:,0]/wide))+180)%360-180)   # a narrow strip keeps its width: by direction it would spread with the skirt
            low=_low(low0,ang) if callable(low0) else (env[2](ang) if env and env[2] else hemline(ang,y))-low0[1] if isinstance(low0,tuple) else low0;s=np.maximum(y-low,0) if fold else y-low;h=H(np.abs(ang));z=np.where(s<band,h+s,h+band+(s-band)*(y0-h-band)/np.maximum(y0-low-band,1e-6))
            press=np.zeros(len(z),bool)
            if sew is None and not getattr(g,'pressed',False):   # much too long for the saddle: its lower end stays as it is, a little shorter, and goes up; only what would then lie above the waist is pressed into the last centimetre under the belt (evenly pressed together, borders and folds of a long front came out crushed)
                KS,s0=.62,.014;ed_=getattr(g,'held',None);zt=np.minimum(y0-.004,(np.interp(ang%360,np.arange(73)*5.,np.r_[ed_[2],ed_[2][:1]])+.026) if ed_ else y0-.02);zt=np.maximum(zt,h+band+.03);zc=zt-s0;zA=h+band+(s-band)*KS;sc=band+(zc-h-band)/KS;st_=zt-low;long_=(st_>sc+s0)&(s>=band);press=long_&(s>sc)&(s<st_);z=np.where(long_,np.where(s>=st_,y,np.where(press,zc+s0*(s-sc)/np.maximum(st_-sc,1e-6),zA)),z)
            if sew is not None:b_=np.minimum(y0-h-sew-.028,y0-low-sew-.030);z=np.where(y>=y0-sew,y,np.where(s<b_,h+s,h+b_+(s-b_)*(y0-sew-h-b_)/np.maximum(y0-sew-low-b_,1e-6)));flat=np.where((y<y0-sew)&(s>b_),0.,np.clip(np.minimum(np.abs(y-y0+sew),np.abs(s-b_))/.03,.35,1))
            t=(z-h)/(y0-h)   # 1 at the waist, 0 at the hem; the border keeps its width
            r=np.hypot(X[:,0],X[:,2]);i=np.clip((X[:,1]/.01).astype(int),0,199);j=(np.round(ang/5).astype(int))%72
            if env is None:E=np.zeros((200,72));C=np.zeros((200,72));np.add.at(E,(i,j),r);np.add.at(C,(i,j),1.);env=[k(E)/np.maximum(k(C),1e-6),None,None]
            rel=np.clip(r-env[0][i,j],-.02,.02)*np.clip(t*1.2+.2,.35,1)*relief*(np.where(press,.3,1.) if sew is None else flat)+out;ia,it=(np.round(ang/4).astype(int))%90,np.clip((t/.04).astype(int),0,29);Z=TOP.setdefault(name,np.full((30,90),-1.))
            if first and out>0:   # never inside the layer below: the whole layer goes out evenly, so that its own two sides stay apart
                u=X[:,1]<y0;lo=np.full((30,90),9.);np.minimum.at(lo,(it[u],ia[u]),rel[u]);lo=nd.minimum_filter(lo,(3,3),mode=('nearest','wrap'));up_=np.where((Z>-.5)&(lo<8),nd.maximum_filter(Z,(3,3),mode=('nearest','wrap'))+.004-lo,0.);env[1]=np.pad(nd.gaussian_filter(nd.maximum_filter(np.clip(up_,0,.04),(3,3),mode=('nearest','wrap')),(1.,1.2),mode=('nearest','wrap')),((0,0),(2,2)),mode='wrap')
            if env[1] is not None:rel=rel+nd.map_coordinates(env[1],[np.clip(t/.04-.5,0,29),(ang/4)%90+2],order=1)
            if first:u=X[:,1]<y0;N_=Z.copy();np.maximum.at(N_,(it[u],ia[u]),rel[u]);TOP[name]=N_
            tc=np.clip(t,max(T0.min(),0)+.002,T0.max()-.002);R_=tab(np.c_[ang/60.,tc]);e=np.isnan(R_).any(1)
            if e.any():R_[e]=np.c_[Q,n,M_][wrap][near.query(np.c_[ang/60.,tc][e])[1]]
            dn=tab(np.c_[ang/60.,np.clip(tc,.06,1)]);up=tab(np.c_[ang/60.,np.clip(tc,.06,1)-.05]);g_=np.nan_to_num((up-dn)[:,:3])/.05;B=R_[:,:3]+g_*np.clip(tc-t,0,.4)[:,None]   # what hangs below the hem goes on in the direction of the cloth
            nn=R_[:,3:6];nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);zz=np.where(X[:,1]<y0,z,X[:,1]) if sew is None else X[:,1];m=np.clip((y0-zz)/mid,0,1);m=m*m*(3-2*m)
            # near the waist: the outfit's own shape at the height the cloth gets, not at the height it had (not where it is sewn: there what lies between is pressed into the seam) (a long skirt lay in a ledge under the belt, with a shadow across it)
            e_=lambda y_:nd.map_coordinates(env[0],[np.clip(y_/.01-.5,0,199),(ang/5)%72],order=1,mode='grid-wrap');far_=np.clip(1-np.abs(X[:,1]-zz)/.12,.15,1);k_=np.where(X[:,1]<y0,np.clip((e_(zz)+(r-e_(X[:,1]))*far_)/np.maximum(r,1e-6),.3,1.2),1.);own_=np.c_[X[:,0]*k_,zz,X[:,2]*k_]
            return own_,B+nn*(rel+.0015-thin)[:,None],m,np.maximum(R_[:,6:],0),t,ang,env
        A,nv,LV=g.e.S[sh];on=np.zeros(len(q['P']),bool);on[v]=True;arm=g.e.on(sh,'Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Clavicle');yes=np.asarray(q['P'])[:,1]>=y0-1e-6;yes=(on|yes&(arm<.25)).astype(float)
        bn=[str(b) for b in q['bone']];jn=sorted(set(bn));ji={b:i for i,b in enumerate(jn)};JW=np.zeros((len(q['P']),len(jn)))
        for c_ in range(q['W'].shape[1]):np.add.at(JW,(np.arange(len(JW)),[ji[bn[x]] for x in q['I'][:,c_]]),q['W'][:,c_])
        N=unpack(np.ascontiguousarray(raw(g.e.d,A['_n0'],nv,4)))[0];N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);col=np.asarray(raw(g.e.d,A['_c0'],nv,4),float) if '_c0' in A and A['_c0'][0]==0x10b else np.zeros((nv,4));sheet=sh.split('__')[-1] in('Mat_Dress','Mat_Far');env=None;LL=[];rec=[]
        for l in range(len(LV)):
            f=g.e.faces(sh,l);ok=g.e.kept(sh,l)&on[f].any(1)&(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
            use=ok.copy()
            if fold and not isinstance(low0,tuple):   # what is turned up at the hem lies in one line there: no faces needed
                PF=q['P'][f];lw=_low(low0,np.degrees(np.arctan2(PF[:,:,0],PF[:,:,2]))) if callable(low0) else low0;use&=~(PF[:,:,1]<lw-1e-4).all(1)|(((np.abs(np.degrees(np.arctan2(PF[:,:,0],PF[:,:,2])))<80).any(1)) if getattr(g,'fronts',None) else False)   # atelier.forward needs the front in its full length
            if not use.any():g.e.lose(sh,l,ok);LL.append(None);rec.append(None);continue
            u,r=np.unique(f[use],return_inverse=True);step=(.020,.034,9.,9.,9.)[min(l,4)];room=57000-len(np.unique(f[g.e.kept(sh,l)&~on[f].any(1)]))-sum(len(p.L[min(l,len(p.L)-1)]['P']) for p in g.parts if (getattr(p,'home',None) or g.shape)==sh)
            o_=f[g.e.kept(sh,l)&~use&~ok];o_=np.concatenate([o_[:,[0,1]],o_[:,[1,2]],o_[:,[2,0]]]);joint=np.asarray(q['P'],float)[o_]
            for _ in range(6):   # a shape holds 65535 points at a level
                X,n_,D,f_,(O,)=finer(q['P'][u],N[u],np.c_[JW[u],col[u],q['uv'][u],yes[u]],r.reshape(-1,3),step,[q['P0'][u]],joint)
                if len(X)<max(room*.6,len(u)*1.05):break
                step*=1.3
            nj=len(jn)
            # the inside of the cloth stays 3 mm within its outside, but for the edge where the two meet: with shallower folds they lay in one another and showed through as specks
            ky,ik=np.unique(X.round(4),axis=0,return_inverse=True);ik=ik.ravel();io=(n_*X*[1,0,1]).sum(1);both=np.zeros((len(ky),2),bool);both[ik,(io>0).astype(int)]=True;rim=both.all(1);th=getattr(g,'apart',.003);thin=np.where(io<0,th*np.clip(cKDTree(ky[rim]).query(X)[0]/.015,0,1) if rim.any() else th,0.)*np.clip((y0-X[:,1])/.03,0,1)
            Y_,B_,m,mw,t,ang,env_=lay(X,env,env is None,thin)
            if env is None:
                env=env_
                if isinstance(low0,tuple):a_=ang.copy();y_=np.minimum(X[:,1],y0);env[2]=lambda x,a_=a_,y_=y_:np.interp(x%360,np.arange(0,361,3.),hemline(np.r_[a_,np.arange(0,361,3.)],np.r_[y_,np.full(121,9.)])[len(a_):])
            m=m*np.clip(D[:,nj+6],0,1);P=Y_*(1-m[:,None])+B_*m[:,None];up_=np.clip((Y_[:,1]-X[:,1]-.02)/.06,0,1)*(X[:,1]<y0);V={b:D[:,i]*(1-m)*(1-up_) for b,i in ji.items()};V['Jnt_C_Hip']=V.get('Jnt_C_Hip',0)+(1-m)*up_*sum(D[:,i] for i in ji.values())
            for b,x in zip(names_,mw.T):V[b]=V.get(b,0)+x*m
            uv=D[:,nj+4:nj+6].copy()
            if sheet:uv[:,1]*=.5
            LL.append(dict(P=P,N=turned(X,P,n_,f_),uv=uv,F=f_,W={b:x for b,x in V.items() if np.max(x)>1e-4},c0=np.round(D[:,nj:nj+4]).astype(np.uint8),O=O,N0=n_,inner=io<0,lw=np.broadcast_to(np.asarray(_low(low0,ang) if callable(low0) else low0,float),(len(X),)) if fold and not isinstance(low0,tuple) else np.full(len(X),-9.)));rec.append((t,ang,X[:,1]<y0,O));g.e.lose(sh,l,ok)
        s=next(i for i,x in enumerate(LL) if x);empty=lambda x:{**x,'F':x['F'][:0]};LL=[x or empty(LL[s]) for x in LL];w_=Part('own %d'%num,LL,True);w_.home=sh;g.parts.append(w_);g.fine_.setdefault(sh,[]).append((v,LL[s],rec[s][3]))
        # the outfit's own points as well: what is sewn on the cloth, its shadow
        X=np.asarray(q['P'][v],float);Y_,B_,m,mw,*_=lay(X,env);q['P'][v]=Y_*(1-m[:,None])+B_*m[:,None];up_=np.clip((Y_[:,1]-X[:,1]-.02)/.06,0,1)*(X[:,1]<y0);V={b:JW[v][:,i]*(1-m)*(1-up_) for b,i in ji.items()};V['Jnt_C_Hip']=V.get('Jnt_C_Hip',0)+(1-m)*up_*sum(JW[v][:,i] for i in ji.values())
        for b,x in zip(names_,mw.T):V[b]=V.get(b,0)+x*m
        if 'hold' in q:
            for l in range(len(LV)):f=g.e.faces(sh,l);q['hold'][np.unique(f[on[f].any(1)])]=False   # held faces would stay in spite of lose
        g.e.weigh(sh,v,{b:x for b,x in V.items() if np.max(x)>1e-4});q['done'][v]=True;print('  own skirt on',name,len(v),'->',len(LL[s]['P']),'points')
        LAY.setdefault(name,[]).append((LL,rec,out))
        if not getattr(g,'fronts',None):hide(LAY[name])   # else under.py does it, once the front is in its place
    if not getattr(g,'keepguide',False):   # g.keepguide: the guide is a drawn skirt of its own, the laid pieces lie on it
        for name in {x[2] for x in G_}:g.parts=[p for p in g.parts if p.name!=name]
    g._bg=None
