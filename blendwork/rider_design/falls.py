"""Capes at riding length that hang and move like the game's own riding cape (CD_099, Alexandra).
Owner, 2026-12-30: "I want the clothing to be resting naturally, not poking up and having weird floating or stiffness; same applies to capes".
A long cape has three or four joints one above the other, 30 to 45 cm apart. Cut for the saddle it hung on the first of them alone: a board, as wide as the hem of the long one. Her cape is narrow (23 cm to
either side at the hem), falls in folds and has three joints in the same length. So: fall(g) draws the cape in towards the hem, lays what is too wide in folds, sets the joints of every strip evenly over the
new length and shares the cloth out between them; joints(g,L) writes the new places and the cloth values of her cape into the file."""
import re,numpy as np
from scipy.spatial import cKDTree
SM=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
JN=re.compile(r'^(Jnt_\w_ClothCD\d?__[A-Za-z]+_)(\w)(\w)$')
def finer(L,most,where):
    """edges longer than most (metres) in half, again and again, wherever where(P) holds; the same edge in the same way on both sides"""
    P,N,uv,F=[np.asarray(L[k]) for k in('P','N','uv','F')];P,N,uv=P.astype(float),N.astype(float),uv.astype(float);K=list(L['W']);W=np.stack([np.broadcast_to(np.asarray(L['W'][k],float),(len(P),)) for k in K],1);D=np.concatenate([P,N,uv,W],1)
    for _ in range(9):
        E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,i=np.unique(E,axis=0,return_inverse=True);i=i.ravel().reshape(3,-1).T;l=np.linalg.norm(D[u[:,0],:3]-D[u[:,1],:3],axis=1);cut=(l>most)&where((D[u[:,0],:3]+D[u[:,1],:3])/2)
        if not cut.any():break
        # only the longest edge of a triangle, unless a neighbour cuts another one
        m=np.full(len(u),-1);m[cut]=len(D)+np.arange(cut.sum());D=np.concatenate([D,(D[u[cut,0]]+D[u[cut,1]])/2]);out=[F[~cut[i].any(1)]];n=cut[i].sum(1)
        f,e=F[n==3],m[i[n==3]];out+=[np.c_[f[:,0],e[:,0],e[:,2]],np.c_[e[:,0],f[:,1],e[:,1]],np.c_[e[:,2],e[:,1],f[:,2]],np.c_[e[:,0],e[:,1],e[:,2]]]
        for q in range(3):
            k=(n==1)&cut[i[:,q]];f=np.roll(F[k],-q,1);e=m[i[k,q]];out+=[np.c_[f[:,0],e,f[:,2]],np.c_[e,f[:,1],f[:,2]]]
            k=(n==2)&~cut[i[:,q]];f=np.roll(F[k],-q,1);e1,e2=m[i[k,(q+1)%3]],m[i[k,(q+2)%3]];out+=[np.c_[e2,e1,f[:,2]],np.c_[f[:,0],f[:,1],e1],np.c_[f[:,0],e1,e2]]
        F=np.concatenate(out)
    N=D[:,3:6];L['P'],L['N'],L['uv'],L['F']=D[:,:3],N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),D[:,6:8],F;L['W']={k:D[:,8+j] for j,k in enumerate(K)}
    for k in [k for k in L if k not in('P','N','uv','F','W') and hasattr(L[k],'__len__') and len(L[k])==len(P)]:L.pop(k)
def normals(P,F,N0):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o=np.zeros_like(P)
    for k in range(3):np.add.at(o,F[:,k],n)
    s0=np.sign((o*N0).sum(1));i=np.unique(np.c_[P.round(4),s0],axis=0,return_inverse=True)[1].ravel();s=np.zeros((i.max()+1,3));np.add.at(s,i,o);s=s[i];l=np.linalg.norm(s,axis=1,keepdims=True);return np.where(l>1e-12,s/np.maximum(l,1e-12),N0)
def own(g,pat,share=.3,mini=.18):
    """a cape that was taken up as a whole (capelist CAPES) leaves the outfit's mesh and becomes a part of its own, with the picture it has"""
    from kit import Part
    from rideredit import raw,unpack,slots
    from write import OWN,S
    e=g.e;S_=slots(bytes(e.d))
    for n,q in e.sh.items():
        if 'hadow' in n or not len(q['P']):continue
        w=(q['W']*np.array([bool(re.search(pat,str(x).replace('Jnt_','').replace('Cloth',''))) for x in q['bone']])[q['I']]).sum(1);pc=e.pieces(n);big=[i for i in range(pc.max()+1) if (w[pc==i]>.3).mean()>share and np.ptp(q['P'][pc==i][:,1])>mini and (q['drop'][pc==i]!=9).any()]
        if not big:continue
        N0=unpack(np.ascontiguousarray(raw(e.d,S_[n][0]['_n0'],S_[n][1],4)))[0];U=[];M=np.zeros((len(w),len(q['bone'])))
        for k in range(q['I'].shape[1]):np.add.at(M,(np.arange(len(M)),q['I'][:,k]),q['W'][:,k])
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);f=f[np.isin(pc[f[:,0]],big)&(q['drop'][f]!=9).all(1)]
            if not len(f):U.append(U[-1]);continue
            u,i=np.unique(f,return_inverse=True);U.append(dict(P=np.asarray(q['P'][u],float),N=N0[u],uv=np.asarray(q['uv'][u],float)*(S if n.split('__')[-1] in OWN else 1),F=i.reshape(-1,3),W={str(q['bone'][j]):M[u,j] for j in np.flatnonzero(M[u].max(0)>.002)}))
        p=Part('cape',U,old=True);p.shade=True;p.back=False;p.home=None if n.split('__')[-1] in OWN else n;g.parts.append(p);e.cover(n,np.flatnonzero(np.isin(pc,big)));print('  cape of its own',n[-18:],big,len(U[0]['P']))
def held(b,i,pal):
    """what holds the first joint: the next one up that the mesh may use"""
    i=b.par[i]
    while b.name[i] not in pal:i=b.par[i]
    return b.name[i]
def fall(g,hw=None,top=1.34,keep=.10,wave=.11,deep=1.,slope=.42,pat=None,rows=None,hem=None,damp=.4,stiff=.08,grav=.8,seed=0,most=.016,arms=False,clear=.012,up=0.):
    """hw: half the width at the hem; keep: so far from the middle the cloth stays as wide as it is; wave: from fold to fold; deep: share of the surplus cloth that goes into folds; slope: how far back it may stand away per metre
    arms: a cape that lies over both arms keeps its width and the part round each upper arm goes with the arm, like a sleeve. clear: so far it stays off what is worn under it"""
    from capelist import RECUT,CAPES
    b=g.e.b;W0=b.W0;ch={}
    also=RECUT[g.m]['pat'] if g.m in RECUT else None
    if not pat:pat=RECUT[g.m]['pat'] if g.m in RECUT else '|'.join('(?:%s)'%c['chains'] for c in CAPES[g.m] if not c.get('skirt'))
    if not any(p.old and p.name.startswith('cape') for p in g.parts):own(g,pat)
    for n,i in b.ix.items():
        m=JN.match(n)
        if m and re.search(pat,n.replace('Jnt_','').replace('Cloth','')):ch.setdefault((m[1],m[2]),[]).append((int(m[3],36),i))
    ch={k:[i for _,i in sorted(v)] for k,v in ch.items()};C=sorted(ch,key=lambda k:-W0[ch[k][0],0,3]);col={b.name[i]:j for j,k in enumerate(C) for i in ch[k]};par=[held(b,ch[k][0],g.e.pal) for k in C];gone={n:held(b,i,g.e.pal) for n,i in b.ix.items() if n not in col and JN.match(n) and also and re.search(also,n.replace('Jnt_','').replace('Cloth',''))}
    PT=[p for p in g.parts if re.match('cape',p.name)];hw=hw or (.27 if g.sex=='F' else .31);slope=1.5 if arms else slope
    LS=list({id(l):l for p in PT for l in p.L}.values())
    for q,p in enumerate(PT):
        for l,L in enumerate(p.L):
            if any(L is x for x in p.L[:l]):continue
            finer(L,most*(1,1.6,2.4,3.4,5)[min(l,4)],lambda P:P[:,1]<top+.02)
    def shares(P,W,far=None):
        S=np.zeros((len(P),len(C)))
        for k,w in W.items():
            if k in col:S[:,col[k]]+=w
        return S
    from kit import edit   # which strip a place belongs to: as in the long cape
    X=[];SX=[]
    for n,q in edit(g.m).sh.items():
        if 'hadow' in n or not len(q['P0']):continue
        m=np.zeros((len(q['P0']),len(C)))
        for k in range(q['I'].shape[1]):
            c=np.array([col.get(str(x),-1) for x in q['bone']])[q['I'][:,k]];v=np.flatnonzero(c>=0);np.add.at(m,(v,c[v]),q['W'][v,k])
        X.append(np.asarray(q['P0'],float));SX.append(m)
    X=np.concatenate(X);SX=np.concatenate(SX);s=SX.sum(1);k=s>.4;X,SX=X[k],SX[k]/s[k,None];u,i=np.unique(X.round(4),axis=0,return_index=True);X,SX=X[i],SX[i];T=cKDTree(X);d,j=T.query(X,60,distance_upper_bound=.11);w=np.where(np.isfinite(d),np.exp(-(np.where(np.isfinite(d),d,1)/.045)**2),0);j=np.where(np.isfinite(d),j,0);SX=(SX[j]*w[:,:,None]).sum(1)/w.sum(1)[:,None]   # one strip goes over into the next, not at a line
    # half the width of the cape at every height, and what it becomes
    yy=np.arange(.60,1.60,.01);A=np.concatenate([L['P'] for p in PT for L in p.L[:1]]);w0=np.array([np.abs(A[np.abs(A[:,1]-y)<.02,0]).max(initial=0) for y in yy]);z=w0>0;w0=np.interp(yy,yy[z],w0[z]);w0=np.convolve(np.pad(w0,4,'edge'),np.ones(9)/9,'valid');lo=A[:,1].min();wt=np.interp(top,yy,w0)
    hw=max(hw,.82*np.interp(lo+.02,yy,w0)) if arms else hw;t=SM((top-yy)/max(top-lo-.12,.15));want=np.minimum(w0,np.maximum(wt,hw)*(1-t)+hw*t)
    z0=float(np.interp(top,*(lambda h:(h[0],h[1]))((yy,np.array([A[(np.abs(A[:,1]-y)<.03)&(np.abs(A[:,0])<.12),2].min(initial=0) for y in yy])))));rs=np.random.RandomState(seed+int(re.sub(r'\D','',g.m) or 0));ph=rs.uniform(0,6.28,6)
    def move(P):
        """cloth drawn in towards the hem -> new places, and how much of the width is surplus there"""
        x,y,z=P.T;W=np.interp(y,yy,w0);w=np.interp(y,yy,want);a=np.abs(x);m=np.minimum(keep,w*.6);r=(w-m)/np.maximum(W-m,1e-6);q=np.where(a>m,a-(1-r)*np.clip(a-m,0,.05)**2/.1,a);q=np.where(a>m+.05,m+.05*(1+r)/2+(a-m-.05)*np.clip((w-m-.05*(1+r)/2)/np.maximum(W-m-.05,1e-6),0,1),q)
        lim=z0-slope*np.clip(top-y,0,None);z2=np.where((z<lim)&(y<top),lim+(z-lim)*.25,z);sq=np.where(a>m,r,1-.0*a);return np.c_[np.sign(x)*q,y,z2],np.where(a>m,np.clip(r,.4,1),np.clip(1-.12*SM((top-y)/.2),.4,1))
    def folds(P,Q,r):
        x,y=Q[:,0],Q[:,1];z=Q[:,2];ang=x+.25*np.abs(z-z0)*np.clip(x/.14,-1,1);p=6.283*ang/wave+1.1*np.sin(ang*9+ph[0])+.4*np.sin(ang*23+ph[1])+1.2*(top-y)*np.sin(ang*13+ph[2]);A_=wave/4*np.sqrt(np.maximum(1/r**2-1,0))*deep;A_=np.clip(A_,.007*min(deep,1),.018)*(.8+.35*np.sin(ang*17+ph[3]));t=SM((top-.02-y)/.24)
        return A_*t*(np.sin(p)+.15*np.sin(2*p+ph[4]))
    # what is worn under it: how far back it reaches, by width and height
    gx,gy=.02,.02;Zb=np.zeros((61,61));U=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or not len(q['P']):continue
        w=(q['W']*np.array([str(x) in col or str(x) in gone or bool(re.search('Arm|Hand|Finger|Cape|Mant',str(x))) for x in q['bone']])[q['I']]).sum(1);w=np.where((np.abs(q['P'][:,0])<.19)&(q['P'][:,1]>1.15)&(g.e.on(n,'Arm')>.05),0,w);f=g.e.faces(n,0);c=(q['W']*np.array(['Cloth' in str(x) for x in q['bone']])[q['I']]).sum(1);f=f[(q['drop'][f]!=9).all(1)&(w[f]<.4).all(1)&((c[f]<.4)|(q['P'][f][:,:,1]<1.10)).all(1)]
        if len(f):U.append(np.asarray(q['P'],float)[f])
    for p in g.parts:
        if not any(p is x for x in PT):L=p.L[0];U.append(np.asarray(L['P'],float)[np.asarray(L['F'])])
    U=np.concatenate(U);bc=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6.;x=np.einsum('ij,fjk->fik',bc,U).reshape(-1,3);x=x[(x[:,2]<0)&(x[:,1]>.8)&(x[:,1]<2)&(np.abs(x[:,0])<.6)];np.minimum.at(Zb,(np.round((x[:,0]+.6)/gx).astype(int),np.round((x[:,1]-.8)/gy).astype(int)),x[:,2])
    from scipy.ndimage import minimum_filter,gaussian_filter,map_coordinates
    Zb=gaussian_filter(minimum_filter(Zb,3),1.2)
    def off(P):
        z=map_coordinates(Zb,[(P[:,0]+.6)/gx,(P[:,1]-.8)/gy],order=1,mode='nearest');t=SM((top-.03+up*SM((np.abs(P[:,0])-.06)/.05)-P[:,1])/.12)*SM((-z-.03)/.05);d=np.minimum(z-clear-.012-P[:,2],0);d=d*SM((.05-P[:,2])/.10)*t;return np.c_[P[:,0],P[:,1],P[:,2]+d]
    move0=move
    def arm(P):
        """how far a place belongs to the upper arm; side"""
        o=np.zeros(len(P))
        for sd in 'LR':
            a,e=[W0[b.ix['Jnt_%s_%s'%(sd,x)],:3,3] for x in('Arm1','Arm2')];u=e-a;t=((P-a)@u)/(u@u);d=np.linalg.norm(P-a-np.clip(t,0,1)[:,None]*u,axis=1);o=np.maximum(o,SM((.21-d)/.08)*SM((t+.05)/.35))
        return o
    def move(P):
        Q,r=move0(P);Q=off(Q) if clear else Q
        if arms:k=arm(P)[:,None];Q=Q*(1-k)+P*k
        return Q,r
    # the direction in which the folds stand out: across the smooth cloth
    Y0=[]
    for L in LS:
        P=np.asarray(L['P'],float);Q,r=move(P);f=folds(P,Q,r);o=np.c_[Q[:,0]*.75,np.zeros(len(Q)),Q[:,2]-.02];o/=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-6);o[:,1]=0;L['k']=arm(P) if arms else np.zeros(len(P));L['P']=Q+o*(f*(1-L['k']))[:,None]
        # the lining goes exactly where the cloth over it goes: by itself it came to lie on or before it (dark dashes, a band of other cloth)
        r_=np.c_[P[:,0],np.zeros(len(P)),P[:,2]-.02];N_=np.asarray(L['N'],float);in_=(r_*N_).sum(1)<0;a_,b_=np.flatnonzero(in_),np.flatnonzero(~in_)
        if len(a_) and len(b_)>=8:
            dd,jj=cKDTree(P[b_]).query(P[a_],8);ww=np.where((dd<.035)&((N_[b_][jj]*N_[a_][:,None]).sum(2)<-.2),1/(dd+.002)**2,0);sw=ww.sum(1);h=sw>0;ww=ww[h]/sw[h,None];a_=a_[h];D_=L['P']-P;E_=Q-P;L['P'][a_]=P[a_]+(D_[b_][jj[h]]*ww[:,:,None]).sum(1);Q[a_]=P[a_]+(E_[b_][jj[h]]*ww[:,:,None]).sum(1)
        L['Q']=Q;d,j=T.query(P,8);w=1/(d+.004)**2;Sx=(SX[j]*(w/w.sum(1,keepdims=True))[:,:,None]).sum(1);L['S']=Sx
    # joints: evenly over the new length of every strip
    new={};B={};info=[];V=np.concatenate([L['P'] for p in PT for L in p.L[:1]]);SV=np.concatenate([L['S'] for p in PT for L in p.L[:1]])
    for j,k in enumerate(C):
        J=ch[k][:rows] if rows else ch[k];n=len(J);v=SV[:,j]>.6
        if v.sum()<8:v=SV[:,j]>.35
        if v.sum()<8:continue
        yb=np.percentile(V[v,1],1);yt=min(top-.03*0,V[v,1].max()-.01);G=np.linspace(yt,yb-.02,n)
        O=W0[ch[k],:3,3]
        def at(y):
            h=np.clip(y,O[-1,1],O[0,1]);p=np.array([np.interp(h,O[::-1,1],O[::-1,i]) for i in range(3)])
            if y>O[0,1]:p=np.array([p[0]*min(1,np.interp(y,yy,w0)/max(np.interp(O[0,1],yy,w0),1e-3)),y,p[2]+.35*(y-O[0,1])])
            w=np.exp(-((X-p)**2).sum(1)/.035**2);return (X*w[:,None]).sum(0)/w.sum() if w.sum()>.5 else p
        R=move(np.array([at(max(y,yb+.01)) for y in G]))[0];R[:,1]=G;zz=np.polyfit(R[:,1],R[:,2],min(2,n-1));xx=np.polyfit(R[:,1],R[:,0],min(2,n-1));R[:,2]=np.polyval(zz,G);R[:,0]=np.polyval(xx,G);new[j]=R
        for i,(a,p) in enumerate(zip(J,R)):
            d=R[min(i+1,n-1)]-R[min(i+1,n-1)-1];x=d/np.linalg.norm(d);y0=.3*W0[a,:3,1]+[0,0,-1.];y=y0-x*(y0@x);y/=np.linalg.norm(y);z=np.cross(x,y)*np.sign(np.linalg.det(W0[a,:3,:3]));M=np.eye(4);M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,y,z,p;B[b.name[a]]=M
        for a in ch[k][n:]:M=B[b.name[J[-1]]].copy();M[:3,3]+=M[:3,0]*.05*(ch[k].index(a)-n+1);B[b.name[a]]=M
        info.append((k[0][4:5]+k[1],round(float(yt),2),round(float(yb),2),n))
    for j in list(new):
        if not any(b.name[a] in g.e.pal for a in ch[C[j]]):new.pop(j)
    ok=np.array([j in new for j in range(len(C))])
    def cloth(P,S):
        """shares of the joints for the places P whose strips are S"""
        S=S*ok;S=S/np.maximum(S.sum(1,keepdims=True),1e-9);o=np.argsort(-S,1);S2=S.copy()
        if S.shape[1]>2:S2=np.maximum(S2-np.take_along_axis(S2,o[:,2:3],1),0);S2[S2.sum(1)<1e-6]=S[S2.sum(1)<1e-6];S2/=S2.sum(1,keepdims=True)
        W={}
        for j in new:
            R=new[j];n=len(R);mid=(R[1:,1]+R[:-1,1])/2;nm=[b.name[a] for a in ch[C[j]]];has=[i for i in range(len(nm)) if nm[i] in g.e.pal];nm=[nm[min(has,key=lambda q:(abs(q-i),q))] for i in range(len(nm))] if has else nm   # a joint the mesh may not use: its neighbour
            for i in range(n-1):
                h=np.zeros(n-1);h[i]=1;W[nm[i]]=W.get(nm[i],0)+S2[:,j]*(np.interp(P[:,1],mid[::-1],h[::-1]) if n>2 else 1.)
        return W
    def hold(P,S):yt=(S*np.array([new[j][0,1] if j in new else top for j in range(len(C))])).sum(1)/np.maximum(S.sum(1),1e-9);return SM((yt+.035-P[:,1])/.09)
    for L in LS:
        P,S,F=L['Q'],L.pop('S'),L['F'];t=hold(P,S);old={}
        for k,w in L['W'].items():
            for q in ([par[col[k]]] if k in col else [gone.get(k,k)]):old[q]=old.get(q,0)+np.asarray(w,float)*(1-t)
        for k,w in cloth(P,S).items():old[k]=old.get(k,0)+w*t
        k=L.pop('k')
        if k.any():
            old={b_:w*(1-k) for b_,w in old.items()}
            for sd,m in(('L',P[:,0]>0),('R',P[:,0]<=0)):q=next(x for x in('Jnt_%s_Arm1Twist'%sd,'Jnt_%s_Arm1'%sd) if x in g.e.pal);old[q]=old.get(q,0)+k*m
        L['W']=old;L.pop('Q');L['N']=normals(L['P'],F,L['N'])
    # what else hangs on these joints (tassels, clasps, points on the cloth) goes along whole
    for n,q in g.e.sh.items():
        nm=q['bone'];h=np.array([str(x) in col for x in nm])
        w=(q['W']*h[q['I']]).sum(1);v=np.flatnonzero((w>.02)&(q['drop']!=9))
        if not len(v):continue
        P=np.asarray(q['P'][v],float);Q,r=move(P);f=folds(P,Q,r);o=np.c_[Q[:,0]*.75,np.zeros(len(Q)),Q[:,2]-.02];o/=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-6);D=Q+o*np.maximum(f,0)[:,None]-P;pc=g.e.pieces(n)[v]
        all_=g.e.pieces(n);part=np.ones(len(v))
        for i in np.unique(pc):
            z=pc==i
            if (w[all_==i]<.1).mean()>.15 and np.ptp(q['P'][all_==i][:,1])<.35:part[z]=w[v[z]];D[z]=0;continue   # held by the outfit above, only its end hangs with the cape: shares as they were
            if np.ptp(P[z],0).max()<.12:D[z]=D[z].mean(0)
        d,j=T.query(P,8);x=1/(d+.004)**2;S=(SX[j]*(x/x.sum(1,keepdims=True))[:,:,None]).sum(1);t=np.minimum(hold(Q,S),1)*part;W={}
        I,Wv=q['I'][v],q['W'][v]
        for k in range(I.shape[1]):
            for a in np.unique(I[:,k]):s=str(nm[a]);s=par[col[s]] if s in col else gone.get(s,s);W[s]=W.get(s,0)+np.where(I[:,k]==a,Wv[:,k],0)*(1-t)
        for k,x in cloth(Q,S).items():W[k]=W.get(k,0)+x*t
        q['P'][v]=P+D;g.e.weigh(n,v,{k:x for k,x in W.items() if k in g.e.pal or x.max()>.01});print('  with the cape',n[-18:],len(v))
    g.bones={**getattr(g,'bones',{}),**B};data={}
    for j in new:
        for i,a in enumerate(ch[C[j]]):
            k=b.name[a];o={x:v for x,v in b.U[k].items() if x.startswith('cloth')};d={'cloth_use_capsule':[1],'cloth_radius':[round(.02+.01*min(i,2),3)]}
            if i==0:d.update(cloth_flag=[1],cloth_param=[damp,stiff,grav],cloth_param2=[.5,.25,0.],cloth_tag=[o.get('cloth_tag',[2])[0]],cloth_quiver=[1])
            d.update(cloth_y_limited=[1],cloth_y_angle=[-2.,45.]);data[k]=d
    g.clothdata={**getattr(g,'clothdata',{}),**data};print('  cape falls',info,'half width %.2f -> %.2f'%(np.interp(lo+.03,yy,w0),hw))
def joints(g,L):
    """the new places of the joints and their cloth values into the file that write.py puts together (L: its Layout)"""
    import struct,skl,resdic
    B=getattr(g,'bones',None)
    if not B:return
    d=L.d;b=g.e.b;Q=lambda o:struct.unpack_from('<Q',d,o)[0];new=b.W0.copy();old=b.W0
    kids={}
    for i,p in enumerate(b.par):kids.setdefault(p,[]).append(i)
    for i,n in enumerate(b.name):
        if n in B:new[i]=B[n]
        elif b.par[i]>=0:new[i]=new[b.par[i]]@b.loc[i]
    fs=bytes(d).index(b'FSKL');arr=Q(fs+16);inv=Q(fs+32);n=0
    for i,nm in enumerate(b.name):
        if np.abs(new[i]-old[i]).max()<1e-6:continue
        o=arr+96*i;assert struct.unpack_from('<H',d,o+0x28)[0]==i and (o not in L.refs or L.refs[o].decode()==nm),nm;M=np.linalg.inv(new[b.par[i]])@new[i] if b.par[i]>=0 else new[i];fl=b.B[i]['flags'];q0=b.B[i];R=M[:3,:3];at=b.B[i]['off']-0
        S_=next(k for k in range(0x30,0x48,4) if np.allclose(struct.unpack_from('<10f',d,o+k),[*q0['s'],*q0['r'],*q0['t']],atol=1e-5)) if 's' in q0 else 0x38
        if (fl>>12)&7:
            y=-np.arcsin(np.clip(R[2,0],-1,1));r=[np.arctan2(R[2,1],R[2,2]),y,np.arctan2(R[1,0],R[0,0]),1.]
        else:
            from scipy.spatial.transform import Rotation;r=list(Rotation.from_matrix(R).as_quat())
        struct.pack_into('<4f3f',d,o+S_+12,*r,*M[:3,3]);n+=1
        for k in np.flatnonzero(b.sl[:b.ns]==i):struct.pack_into('<12f',d,inv+48*k,*np.linalg.inv(new[i])[:3].ravel())
        assert not (b.sl[b.ns:]==i).any(),nm
    for nm,D in g.clothdata.items():
        i=b.ix[nm];o=arr+96*i;keep=[(k,v) for k,v in b.U[nm].items() if not k.startswith('cloth')];z=keep+list(D.items());tab=L.add(bytes(64*len(z)))
        for j,(k,v) in enumerate(z):
            f=isinstance(v[0],float);p=L.add(struct.pack('<%d%s'%(len(v),'f' if f else 'i'),*v));e=tab+64*j;L.refs[e]=k.encode();L.ptrs[0]|={e,e+8};struct.pack_into('<QQI',d,e,0,p,len(v));d[e+0x14]=int(f)
        q=L.dictionary([k for k,_ in z])
        for a,v in((o+8,tab),(o+16,q)):struct.pack_into('<Q',d,a,v);L.ptrs[0].add(a);L.refs.pop(a,None)
        struct.pack_into('<H',d,o+0x32,len(z))
    print('  joints moved',n,'cloth values on',len(g.clothdata))
