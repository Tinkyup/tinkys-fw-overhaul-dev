"""Capes at riding length that hang and move like the game's own riding cape (CD_099, Alexandra).
Owner, 2026-12-30: "I want the clothing to be resting naturally, not poking up and having weird floating or stiffness; same applies to capes".
A long cape has three or four joints one above the other, 30 to 45 cm apart. Cut for the saddle it hung on the first of them alone: a board, as wide as the hem of the long one. Her cape is narrow (23 cm to
either side at the hem), falls in folds and has three joints in the same length. So: fall(g) draws the cape in towards the hem, lays what is too wide in folds, sets the joints of every strip evenly over the
new length and shares the cloth out between them; joints(g,L) writes the new places and the cloth values of her cape into the file."""
import os,re,numpy as np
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
def iron(LS,top,soft=.10,hide=1.,cloth=False,line=True):
    """The pleats sculpted into the long cape do not survive being drawn in: they crumpled, and lining and cloth went through each other (seen in the attack, 2026-12-30). So the cloth is unrolled first: s = how
    far across the cloth a point is, measured along the cloth through every pleat (one solve over the whole sheet); as a smooth function of s and the height it lies smooth. Lining, trimmings and
    the lower levels of detail are remembered by the place of the cloth they lie on. Leaves in every L: main, P1, s, and at (where, shares, distance)."""
    from scipy.sparse import coo_matrix,csr_matrix
    from scipy.sparse.linalg import spsolve
    from scipy.sparse.csgraph import connected_components
    def comps(P,F,uv=None):
        i=np.unique(P.round(4) if uv is None else np.c_[P.round(4),(uv/max(np.ptp(uv),1e-6)).round(4)],axis=0,return_inverse=True)[1].ravel();n=i.max()+1;E=np.concatenate([F[:,[0,1]],F[:,[1,2]]]);return i,connected_components(coo_matrix((np.ones(len(E)),(i[E[:,0]],i[E[:,1]])),(n,n)),directed=False)[1][i]
    unit=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    G=[L for L in LS if L['lv']==0];P=np.concatenate([L['P'] for L in G]);N=np.concatenate([L['N'] for L in G]);at=np.cumsum([0]+[len(L['P']) for L in G]);F=np.concatenate([np.asarray(L['F'])+a for L,a in zip(G,at)]);keep=np.zeros(len(F),bool);fa=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);ar=np.linalg.norm(fa,axis=1)/2;ct=P[F].mean(1);out=(fa*np.c_[ct[:,0],0*ct[:,0],ct[:,2]-.02]).sum(1)>0;sh=[]
    for L,a,z in zip(G,at,at[1:]):   # sheets of every part by the picture: the outer ones
        c=comps(L['P'],np.asarray(L['F']),np.asarray(L['uv'],float))[1];k=np.flatnonzero((F[:,0]>=a)&(F[:,0]<z));cf=c[F[k,0]-a]
        for q in np.unique(cf):
            f=k[cf==q];A=ar[f].sum();o=(ar[f]*out[f]).sum()/max(A,1e-12)
            if A>.004 and o>.62:sh.append((f,A,o))
    big=max(x[1] for x in sh)
    for f,A,o in sh:
        if A>.06*big:keep[f]=True
    F1=F[keep];main=np.zeros(len(P),bool);main[F1]=True;i,c=comps(P,F1);nn=i.max()+1;S=np.zeros(len(P));P1=P.copy();rep=[]
    # s: its slope along the cloth is 1 in the horizontal direction, 0 up and down
    e1,e2=P[F1[:,1]]-P[F1[:,0]],P[F1[:,2]]-P[F1[:,0]];n=unit(np.cross(e1,e2));h=np.cross(n,[0,1.,0]);l=np.linalg.norm(h,axis=1);h=unit(h);w=np.sqrt(ar[keep]*l)+1e-6;m=len(F1);R=np.arange(m);cc=P[F1].mean(1);h=h*np.where((n*np.c_[cc[:,0],0*cc[:,0],cc[:,2]-.02]).sum(1)<0,hide,1.)[:,None]   # hide: the layer inside a pleat, painted dark, stays narrow
    # along both edges of each triangle: s1-s0=e1.h, s2-s0=e2.h
    A=csr_matrix((np.concatenate([w,-w,w,-w]),(np.r_[R,R,m+R,m+R],np.r_[i[F1[:,1]],i[F1[:,0]],i[F1[:,2]],i[F1[:,0]]])),(2*m,nn));b=np.r_[w*(e1*h).sum(1),w*(e2*h).sum(1)];x0=np.zeros(nn);x0[i]=P[:,0];s_=spsolve((A.T@A+1e-9*coo_matrix((np.ones(nn),(range(nn),range(nn))),(nn,nn))).tocsc(),A.T@b+1e-9*x0)[i];wv=np.zeros(len(P))
    for q in range(3):np.add.at(wv,F1[:,q],ar[keep]/3)
    # places where the cloth still turns back on itself (pinched pleats): evened out along the cloth until every face lies the right way round
    fi=i[F1];sg_=s_[np.unique(i[main],return_index=True)[1]] if 0 else None;sn=np.zeros(nn);sn[i[main]]=s_[main];yn=np.zeros(nn);yn[i[main]]=P[main,1];dw=np.zeros(nn,bool);dw[i[main]]=P[main,1]<top+.05
    e_=np.unique(np.sort(np.concatenate([fi[:,[0,1]],fi[:,[1,2]],fi[:,[2,0]]]),1),axis=0);Ad=csr_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nn,nn));dg=np.maximum(np.asarray(Ad.sum(1)).ravel(),1);nf=[]
    for z in range(260):
        d1,d2=sn[fi[:,1]]-sn[fi[:,0]],sn[fi[:,2]]-sn[fi[:,0]];y1,y2=yn[fi[:,1]]-yn[fi[:,0]],yn[fi[:,2]]-yn[fi[:,0]];back=(d2*y1-d1*y2<.02*2*ar[keep])&dw[fi].all(1);nf.append(int(back.sum()))   # seen from outside s runs to the left
        if not back.any():break
        k=np.zeros(nn,bool);k[fi[back]]=True
        for _ in range(1+min(z//15,9)):k|=(Ad@k.astype(float))>0
        sn=np.where(k,.4*sn+.6*(Ad@sn)/dg,sn)
    s_[main]=sn[i[main]];print('  faces that turned back',nf[0],'->',nf[-1],'of',len(fi))
    for q in np.unique(c[main]):
        v=np.flatnonzero(main&(c==q));s_[v]-=np.average(s_[v]-P[v,0],weights=wv[v]+1e-9);src=v if len(v)<4000 else v[np.random.RandomState(1).choice(len(v),4000,replace=False)]
        for bw in(.055,.08,.11,.15,.20):   # until every pleat is out: seen along the cloth it goes on round the body and nowhere back
            sc=np.r_[bw,.055];U=np.c_[s_[v],P[v,1]]/sc;Ts=cKDTree(np.c_[s_[src],P[src,1]]/sc);kk=min(300,len(src));d,j=Ts.query(U,kk);d=d.reshape(len(v),-1);j=src[j.reshape(len(v),-1)]
            g=np.exp(-.5*d**2)*(wv[j]+1e-9);X=np.stack([np.ones_like(d),s_[j]-s_[v][:,None],P[j,1]-P[v,1][:,None]],2);M=np.einsum('nk,nki,nkj->nij',g,X,X);M+=np.eye(3)*(1e-14+1e-7*np.trace(M,axis1=1,axis2=2)[:,None,None])*[1e-3,1,1];B=np.einsum('nk,nki,nkj->nij',g,X,P[j]);Q=np.linalg.solve(M,B);r=np.c_[Q[:,0,0],Q[:,0,2]-.02];r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-6);tg=-(Q[:,1,0]*r[:,1]-Q[:,1,2]*r[:,0]);lw=P[v,1]<top;bad=(tg[lw]<.2).mean() if lw.any() else 0
            if bad<.004:break
        if not np.isfinite(Q).all():print('  not finite',(~np.isfinite(Q).all((1,2))).sum(),np.isfinite(s_[v]).all(),len(src));Q=np.where(np.isfinite(Q).all((1,2),keepdims=True),Q,P[v][:,None])
        P1[v,0],P1[v,2]=Q[:,0,0],Q[:,0,2];rep.append((round(bw,3),round(float(bad),3)));rep.append((len(v),round(1e3*np.linalg.norm(P1[v]-P[v],axis=1).mean()),round(float(np.ptp(s_[v])),2),round(float(np.ptp(P[v,0])),2)))
    # leaves that are sewn together at the top only and lie one over the other further down: which one is above stays so
    E=np.sort(np.concatenate([i[F1[:,[0,1]]],i[F1[:,[1,2]]],i[F1[:,[2,0]]]]),1);ue,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();fa_=np.tile(np.arange(m),3);o=np.argsort(inv,kind='stable');a_,b_=o[:-1],o[1:];same=inv[a_]==inv[b_];lf=connected_components(coo_matrix((np.ones(same.sum()),(fa_[a_[same]],fa_[b_[same]])),(m,m)),directed=False)[1];big=[q for q in np.unique(lf) if (lf==q).sum()>.02*m];rank=np.zeros(len(P));over={}
    for x in range(len(big)):
        for y in range(x):
            va,vb=[np.unique(F1[lf==big[q]]) for q in(x,y)]
            if not np.isin(c[va[0]],c[vb]):continue
            d,j=cKDTree(np.c_[s_[vb],P[vb,1]]).query(np.c_[s_[va],P[va,1]]);k=d<.012
            if k.sum()<20:continue
            e_=((P[va[k]]-P[vb[j[k]]])*unit(N[vb[j[k]]])).sum(1).mean();over[x,y]=np.sign(e_)
    if over:
        lv_=np.zeros(len(big))
        for _ in range(len(big)):
            for (x,y),g_ in over.items():
                a_,b_=(x,y) if g_>0 else(y,x);lv_[a_]=max(lv_[a_],min(lv_[b_]+1,4))
        for x in range(len(big)):rank[np.unique(F1[lf==big[x]])]=lv_[x]
        print('  leaves over each other',len(big),lv_)
    t=SM((top+.03-P[:,1])/soft)[:,None];P1=P+(P1-P)*t;v=np.flatnonzero(main);Nv=unit(N);q_=4;bc=np.array([(x+1/3,y+1/3,q_-x-y-2/3) for x in range(q_) for y in range(q_-x)])/q_;T=cKDTree(np.einsum('ij,fjk->fik',bc,P[F1]).reshape(-1,3));print('  cape ironed: sheets (points, mm moved, width of the cloth, width as it hung)',rep)
    for L in LS:
        P_=np.asarray(L['P'],float);N_=unit(np.asarray(L['N'],float));d,q=T.query(P_,40);fc=q//len(bc);ok=np.einsum('nki,ni->nk',n[fc],N_);du,dl=np.where(ok>.2,d,9).min(1),np.where(ok<-.2,d,9).min(1);under=dl+.0003<du;x=np.where(np.where(under[:,None],ok<-.2,ok>.2),d,d+5).argmin(1);R=np.arange(len(P_));j=F1[fc[R,x]];w=bc[q[R,x]%len(bc)]   # the place of the cloth it lies on, on the side it belongs to
        i0=np.linalg.norm(P[j]-P_[:,None],axis=2);z=i0.min(1)<2e-5;w=np.where(z[:,None],np.eye(3)[i0.argmin(1)],w)
        n0=unit((Nv[j]*w[:,:,None]).sum(1));D=P_-(P[j]*w[:,:,None]).sum(1);hh=(D*n0).sum(1);L.update(fc=fc[R,x],j=j,w=w,h=hh,D=D-hh[:,None]*n0,lin=under,near=SM((.12-d[:,0])/.05))
    # the lining new: the same faces as the cloth, turned round, on the very same points (so nothing of it can come through), with the picture the lining had there
    B=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],1);made=0
    for L in LS:
        P_=np.asarray(L['P'],float);F_=np.asarray(L['F']);un=L['lin'];nr_=.07 if cloth else .03;ne=np.abs(L['h'])<nr_;ne&=np.linalg.norm(L['D'],axis=1)<nr_;fn=unit(np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]]));n0=unit((n[fc_] if (fc_:=L.pop('fc')) is not None else 0));fl=(fn*n0[F_].mean(1)).sum(1)
        dn=(P_[F_,1]<top+.02).all(1);li=(un[F_]&ne[F_]).all(1)&(fl<-.2)&dn;ou=(~un[F_]&ne[F_]).all(1)&(fl>.2)&dn
        if L['lv']==0 and len(P_)>800:print('   ',len(F_),int(li.sum()),int(ou.sum()))
        if not line or li.sum()<12 or ou.sum()<12 or not .2<(li.sum()/ou.sum())<4:continue
        sv=(s_[L['j']]*L['w']).sum(1);v=np.unique(F_[li]);sc=[sv[v].mean(),P_[v,1].mean()];uv=np.asarray(L['uv'],float);A=B(sv[v]-sc[0],P_[v,1]-sc[1]);wt=np.ones(len(v))
        for _ in range(8):
            co=np.linalg.lstsq(A*wt[:,None],uv[v]*wt[:,None],rcond=None)[0];r=np.linalg.norm(A@co-uv[v],axis=1);wt=1/np.sqrt(1+(r/max(np.median(r)*2,1e-9))**2)
        o=np.unique(F_[ou]);new=np.full(len(P_),-1);new[o]=len(P_)+np.arange(len(o));uo=B(sv[o]-sc[0],P_[o,1]-sc[1])@co;uo=np.clip(uo,np.percentile(uv[v],1,axis=0),np.percentile(uv[v],99,axis=0));uo=uv[o] if cloth else uo;made+=ou.sum()
        for key in('P','P0','j','w','h','D','lin','near'):L[key]=np.concatenate([L[key],L[key][o]])
        L['lin'][len(P_):]=True
        L['h'][len(P_):]=L['h'][o];L['N']=np.concatenate([L['N'],-np.asarray(L['N'])[o]]);L['uv']=np.concatenate([uv,uo]);L['W']={k:np.concatenate([np.broadcast_to(np.asarray(x,float),(len(P_),)),np.broadcast_to(np.asarray(x,float),(len(P_),))[o]]) for k,x in L['W'].items()}
        L['F']=np.concatenate([F_[~li],new[F_[ou]][:,::-1]])
    print('  new lining',int(made),'faces')
    return dict(comp=c,rank=rank,P=P,P1=P1,s=s_,main=main,F=F1,N=N,t=t[:,0],v=np.flatnonzero(main))
def together(LS):
    """points that lay on each other in the cape stay on each other: no seam opens"""
    for l in {L['lv'] for L in LS}:
        G=[L for L in LS if L['lv']==l];P0=np.concatenate([L['P0'] for L in G]);i=np.unique(P0.round(4),axis=0,return_inverse=True)[1].ravel();c=np.bincount(i)
        for key in('P','S','Q'):
            if key not in G[0]:continue
            V=np.concatenate([L[key] for L in G]);M=np.zeros((len(c),V.shape[1]));np.add.at(M,i,V);M=(M/c[:,None])[i];o=0
            for L in G:L[key]=M[o:o+len(L[key])];o+=len(L[key])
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
def shrink(g,pat,H,top=None,also=()):
    """the game's own cape as a whole, every point of it, only so much shorter: below its uppermost joints all heights in the same measure, as wide and as far back as the long one is at that height. For a plain
    cloak whose folds lie several deep: cut and hemmed anew they tore open in the blow (Credna, 2026-12-30)"""
    e=g.e;b=e.b;J=[i for n,i in b.ix.items() if JN.match(n) and re.search(pat,n.replace('Jnt_','').replace('Cloth',''))];GT=top or max(b.W0[i,1,3] for i in J)+.02;Z=[]
    for n,q in e.sh.items():
        if 'hadow' in n or not len(q['P0']):continue
        w=(q['W']*np.array([bool(re.search(pat,str(x).replace('Jnt_','').replace('Cloth',''))) for x in q['bone']])[q['I']]).sum(1);pc=e.pieces(n);P0=np.asarray(q['P0'],float);k=np.isin(pc,[i for i in range(pc.max()+1) if (w[pc==i]>.3).mean()>.1 and np.ptp(P0[pc==i][:,1])>.45])
        if k.any():Z.append((n,q,k))
    X=np.concatenate([np.asarray(q['P0'],float)[k] for _,q,k in Z]);GB=X[:,1].min();b1=np.arange(GB-.03,1.62,.02);has=lambda y:(np.abs(X[:,1]-y)<.03).sum()>4;ok=np.array([has(y) for y in b1]);wd=np.interp(b1,b1[ok],[np.percentile(np.abs(X[np.abs(X[:,1]-y)<.03,0]),97) for y in b1[ok]]);zc=np.interp(b1,b1[ok],[np.median(X[np.abs(X[:,1]-y)<.03,2]) for y in b1[ok]]);kz=(GT-H)/(GT-GB);f=lambda a,h:np.interp(h,b1,a)
    for n,q,k in Z:
        P=np.asarray(q['P0'],float)[k];y=np.where(P[:,1]<GT,GT-(GT-P[:,1])*kz,P[:,1]);q['P'][k]=np.c_[P[:,0]*f(wd,y)/np.maximum(f(wd,P[:,1]),.02),y,P[:,2]-f(zc,P[:,1])+f(zc,y)];q['drop'][k&(q['drop']==9)]=0;q['done'][k]=True;print('  cape as a whole',n[-18:],int(k.sum()),'from',round(GB,2),'to',H)
def held(b,i,pal):
    """what holds the first joint: the next one up that the mesh may use"""
    i=b.par[i]
    while b.name[i] not in pal:i=b.par[i]
    return b.name[i]
def fall(g,stay=(),hw=None,top=1.34,keep=.10,wave=.11,deep=1.,slope=.42,pat=None,rows=None,hem=None,damp=.4,stiff=.08,grav=.8,seed=0,most=.016,arms=False,clear=.012,up=0.,asis=not os.environ.get('SMOOTH'),hide=1.,nar=None,push=None,rest=.022,same=False,game=bool(os.environ.get('GAME')),under=None,soft=int(os.environ.get('SOFTW',0)),pure=os.environ.get('PURE')!='0',even=int(os.environ.get('EVEN',24)),begin=float(os.environ.get('LOWT',1.17)),calm=(),armfade=(),glue=0.,ylow=-60.,blur=float(os.environ.get('BLUR',0))):
    """hw: half the width at the hem; keep: so far from the middle the cloth stays as wide as it is; wave: from fold to fold; deep: share of the surplus cloth that goes into folds; slope: how far back it may stand away per metre
    rest: so far off the rider's body the joints lie on the back (their collision radius). None: no collision, held off the back by a limit of 2 degrees. That limit counts from the upper back: when the rider
    leans forward the cape could not fall and stood out like a board (seen in the attack, 2026-12-30), so only capes that hang from the lower back (022x) or over the shoulder (027y) have it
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
            finer(L,most*(1,1.6,2.4,3.4,5)[min(l,4)],lambda P:P[:,1]<top+.02);L['lv']=l
    DUMP=1 if os.environ.get('FALLDUMP') else None
    for L in LS:L['P0']=L['P'].copy()
    Z=iron(LS,top,hide=hide,cloth=same,line=not pure);ZP=Z['P'].copy()   # same: the inside in the picture of the cloth (Dietrich's own white one showed in patches)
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
    X=np.concatenate(X);SX=np.concatenate(SX);s=SX.sum(1);k=s>.4;X,SX=X[k],SX[k]/s[k,None];u,i=np.unique(X.round(4),axis=0,return_index=True);X,SX=X[i],SX[i];T=cKDTree(X);kw=.09 if arms else .045;d,j=T.query(X,200 if arms else 60,distance_upper_bound=2.5*kw);w=np.where(np.isfinite(d),np.exp(-(np.where(np.isfinite(d),d,1)/kw)**2),0);j=np.where(np.isfinite(d),j,0);SX=(SX[j]*w[:,:,None]).sum(1)/w.sum(1)[:,None]   # one strip goes over into the next, not at a line
    # the two edges of the cape at every height, how much cloth lies between them, and where the edges go
    A=Z['P1'][Z['v']];As=Z['s'][Z['v']];yy=np.arange(.60,1.60,.01);lo=A[:,1].min();from scipy.ndimage import gaussian_filter1d
    def edge(X,sg):
        e=np.full(len(yy),np.nan)
        for i,y in enumerate(yy):
            k=np.abs(A[:,1]-y)<.015
            if k.sum()>3:e[i]=(sg*X[k]).max()
        k=np.isfinite(e)
        if not k.any():print('no edge',len(A),A.min(0),A.max(0),X.min(),X.max())
        e=np.interp(yy,yy[k],e[k]);e=np.where(yy<top+.02,np.maximum.accumulate(np.where(yy<top+.02,e,-9)[::-1])[::-1],e);return sg*gaussian_filter1d(e,2.5,mode='nearest')
    xl,xr=edge(A[:,0],-1),edge(A[:,0],1);sl,sr=edge(As,-1),edge(As,1);w0=np.maximum(-xl,xr);wt=np.interp(top,yy,w0)
    hw=max(hw,.82*np.interp(lo+.02,yy,w0)) if arms else hw;t=SM((top-yy)/max(top-lo-.12,.15));at=lambda e:np.interp(top,yy,e);tl,tr=xl*(1-t)+np.maximum(xl,np.minimum(-hw,at(xl)))*t,xr*(1-t)+np.minimum(xr,np.maximum(hw,at(xr)))*t
    zz=np.array([A[(np.abs(A[:,1]-y)<.03)&(np.abs(A[:,0])<.12),2].min(initial=9) for y in yy]);k=zz<8;z0=float(np.interp(top,yy[k],zz[k])) if k.any() else float(A[:,2].min());rs=np.random.RandomState(seed+int(re.sub(r'\D','',g.m) or 0));ph=rs.uniform(0,6.28,6)
    def move(P):
        """cloth drawn in towards the hem -> new places, and how much narrower it lies there than the cloth is"""
        x,y,z=P.T;f=lambda e:np.interp(y,yy,e);a,b,c,d=f(xl),f(xr),f(tl),f(tr);q=c+(x-a)/np.maximum(b-a,.02)*(d-c);r=(d-c)/np.maximum(np.maximum(f(sr)-f(sl),b-a),.02);r=1-(1-r)*SM((top-y)/.15)
        lim=z0-slope*np.clip(top-y,0,None);z2=np.where(z<lim,z+(lim-z)*.75*SM((top-y)/.10),z);return np.c_[q,y,z2],np.clip(r,.4,1)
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
    unit=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    P=Z['P1'];Q,r=move(P);f=folds(P,Q,r)*Z['main'];o=np.c_[Q[:,0]*.75,np.zeros(len(Q)),Q[:,2]-.02];o/=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-6);k=arm(P) if arms else np.zeros(len(P));V_=Q+o*(f*(1-k)+.006*Z['rank']*Z['t'])[:,None]
    if arms or asis:   # the cloth keeps the folds it was modelled with; nar: only drawn in towards the hem as a whole (half the width there), which leaves every fold as it is
        P=Z['P'].copy()
        if nar:
            x,y=P[:,0],P[:,1];t=SM((top-y)/max(top-lo-.12,.15));f=lambda e:1-t*(1-np.minimum(1,nar/np.maximum(np.abs(np.interp(y,yy,e)),.02)));m=SM((x+.12)/.24);P[:,0]=x*(f(xl)*(1-m)+f(xr)*m)
        if push:   # (place, how wide, how far back): there the shoulder blade came through the cape
            c_,r_,z_=push;P[:,2]-=z_*np.exp(-((P[:,:2]-np.array(c_))**2).sum(1)/r_**2)
        V_=P;Z['t'][:]=0;Z['P1']=P;Z['P']=P
    n1=unit(normals(V_,Z['F'],Z['N']))
    for L in LS:
        j,w=L.pop('j'),L.pop('w')[:,:,None];mix=lambda X:(X[j]*w).sum(1);h=L.pop('h');lin=L['un_']=L.pop('lin');D=L.pop('D');nr=L.pop('near')[:,None];tt=(Z['t'][j]*w[:,:,0]).sum(1);P=L['P0'];h=h*(1-tt)+tt*np.where(lin,-np.clip(np.abs(h),.003,.006),np.where(np.abs(h)<.02,np.clip(h,-.001,.006),h))
        L['P']=(mix(V_)+D+h[:,None]*unit(mix(n1)))*nr+P*(1-nr);Q=(mix(Q_:=Z['P'] if arms or asis else np.where(Z['main'][:,None],move(Z['P1'])[0],Z['P1']))+D)*nr+P*(1-nr);L['k']=(k[j]*w[:,:,0]).sum(1);L['sv']=(Z['s'][j]*w[:,:,0]).sum(1);L['cv']=Z['comp'][j[np.arange(len(j)),w[:,:,0].argmax(1)]]
        if pure:L['P']=P+mix(V_-ZP)*nr   # the cape exactly as it was cut, every layer at its own distance: laid anew on the outer cloth they went through each other (Credna, 2026-12-30)
        L['Q']=Q;d,j=T.query(L['P0'],8);w=1/(d+.004)**2;Sx=(SX[j]*(w/w.sum(1,keepdims=True))[:,:,None]).sum(1);L['S']=Sx
    if not arms:   # from the middle of one strip to the middle of the next one the cloth goes over evenly: where it changed within a few centimetres the hem broke up into a notch (CD_126)
        G=[L for L in LS if L['lv']==0];S=np.concatenate([L['S'] for L in G]);sv=np.concatenate([L['sv'] for L in G]);cv=np.concatenate([L['cv'] for L in G]);yv=np.concatenate([L['Q'][:,1] for L in G]);low=yv<top;co={}
        for q in np.unique(cv[low]):
            k=low&(cv==q);js=[j for j in range(len(C)) if (S[k,j]>.6).sum()>=max(8,.03*k.sum())]
            if js:co[q]=sorted((float(np.average(sv[k],weights=S[k,j]**2)),j) for j in js)
        for L in LS:
            for q,z in co.items():
                k=L['cv']==q;U=np.zeros((k.sum(),len(C)));ce=np.array([x for x,_ in z])
                for i,(_,j) in enumerate(z):U[:,j]=np.interp(L['sv'][k],ce,np.eye(len(ce))[i])
                L['S'][k]=U
        print('  strips',{int(q):[(round(x,2),j) for x,j in z] for q,z in co.items()})
    for L in LS:
        L.pop('sv');L.pop('cv')
        for a_,b_,h_ in calm:L['S'][:,b_]+=h_*L['S'][:,a_];L['S'][:,a_]*=1-h_   # an outer corner that folded over by itself in the wind goes with the strip beside it
    if not(arms or asis):   # a face that still lies the wrong way round is turned over, cloth and lining: the picture of the lining stood in spots on the cloth
        for L in LS:
            P,F=L['P'],np.asarray(L['F']);c=P[F].mean(1);d=(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])*np.c_[c[:,0],0*c[:,0],c[:,2]-.02]).sum(1);u=np.asarray(L['un_'])[F];lw=(L['P0'][F,1]<top-.03).all(1);k=lw&((~u).all(1)&(d<0)|u.all(1)&(d>0));L['F']=np.where(k[:,None],F[:,::-1],F)
    for L in LS:L.pop('un_',0)
    together(LS)
    if DUMP is not None:
        for L in LS:L['P1']=L['Q']
        import pickle;pickle.dump([{k:v for k,v in L.items() if k!='W'} for L in LS],open(os.environ['FALLDUMP']+'/%s.pkl'%g.m,'wb'))
    for L in LS:L['lv_']=L.pop('lv');L['P0_']=L.pop('P0');L.pop('P1',0)
    AX,AW=[],[]   # the shares of arm and shoulder in the cape as the game has it, by place
    ar=re.compile('Jnt_[LR]_(Arm|Elbow|CapeBack|CapeArm|Clavicle)')
    for n,q in edit(g.m).sh.items():
        if 'hadow' in n or not len(q['P0']):continue
        nm=[str(x) for x in q['bone']];ic=np.array([x in col for x in nm])[q['I']];cw=(q['W']*ic).sum(1);pc_=edit(g.m).pieces(n);k=np.isin(pc_,[i for i in range(pc_.max()+1) if (cw[pc_==i]>.3).mean()>.3 and np.ptp(q['P0'][pc_==i][:,1])>.18])
        if not k.any():continue
        AX.append(np.asarray(q['P0'],float)[k]);D_={}
        for c_ in range(q['I'].shape[1]):
            for x in np.unique(q['I'][k,c_]):
                if ar.match(nm[x]):
                    y=nm[x]
                    if y not in g.e.pal:y=next((z for z in(y[:6]+'Arm1Twist',y[:6]+'Arm1') if z in g.e.pal),held(b,b.ix[y],g.e.pal)) if 'Cape' not in y else held(b,b.ix[y],g.e.pal)
                    D_[y]=D_.get(y,0)+np.where(q['I'][k,c_]==x,q['W'][k,c_],0)
        AW.append(D_)
    AN=sorted({y for D_ in AW for y in D_})
    if AX:AS=np.concatenate([np.stack([np.broadcast_to(D_.get(y,0.),(len(X_),)) for y in AN],1) if AN else np.zeros((len(X_),0)) for X_,D_ in zip(AX,AW)]);AX=np.concatenate(AX);u,i_,c_=np.unique(AX.round(4),axis=0,return_index=True,return_counts=True);AX,AS=AX[i_],AS[i_];AT=cKDTree(AX);AV=1/np.maximum(AT.query_ball_point(AX,.03,return_length=True),1);print('  arm and shoulder in the cape as in the game:',{y:round(float(AS[:,i].mean()),3) for i,y in enumerate(AN)})
    # joints: evenly over the new length of every strip
    GT=max(W0[ch[k][0],1,3] for k in C)+.02;GX=X;GB=float(np.percentile(X[:,1],1));GH=float(np.percentile(np.concatenate([L['P'][:,1] for p in PT for L in p.L[:1]]),1))
    new={};B={};info=[];V=np.concatenate([L['P'] for p in PT for L in p.L[:1]]);SV=np.concatenate([L['S'] for p in PT for L in p.L[:1]])
    for j,k in enumerate(C):
        J=ch[k][:rows] if rows else ch[k];n=len(J);v=SV[:,j]>.6
        if v.sum()<8:v=SV[:,j]>.35
        if v.sum()<8 and game:v=np.exp(-((V[:,0]-W0[ch[k],0,3].mean()*.8)/.06)**2)>.5
        if v.sum()<8:continue
        yb=np.percentile(V[v,1],1);O=W0[ch[k],:3,3]
        # where the game lets the strip begin to fall, if that is lower: above it the cloth goes with shoulders and arms, and a joint up there folded it up in the blow (seen on 13 capes, 2026-12-30)
        yt=min(top,V[v,1].max()-.01,max(O[0,1]+.02,begin));G=np.linspace(yt,yb-.02,n)
        if game:   # the game's own joints, only nearer together below the first one
            y0_=O[:n,1];G=GT-(GT-y0_)*np.where(y0_<GT,(GT-GH)/(GT-GB),1.);yt=G[0]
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
    side={}   # rows of joints beside the cape's that no cloth of the outfit hangs on (CD_018y): the game ties neighbours to each other, left at their old length they pulled the middle one aside
    for j,k in enumerate(C):
        if j in new or not new or not any(C[q][0]==k[0] for q in new):continue
        q=min((q for q in new if C[q][0]==k[0]),key=lambda q:abs(q-j));n=len(ch[k]);R=np.array([new[q][min(i,len(new[q])-1)] for i in range(n)]);O=W0[ch[k],:3,3];R[:,0]=[O[0,0]*np.interp(r[1],yy,tr if O[0,0]>0 else -tl)/max(np.interp(O[0,1],yy,xr if O[0,0]>0 else -xl),.05) if n>1 else O[0,0] for r in R];R[:,2]+=O[0,2]-W0[ch[C[q]][0],2,3];side[j]=R
        for i,a in enumerate(ch[k]):M=B[b.name[ch[C[q]][min(i,len(ch[C[q]])-1)]]].copy();M[:3,3]=R[i];B[b.name[a]]=M
        print('  goes along without cloth',k,R.round(2).tolist())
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
    if not arms and len(AX) and len(AN):   # by place, and then evened out along the cloth: the arm turns by 80 degrees, every unevenness of the shares was a wrinkle
        from scipy.sparse import csr_matrix
        for l in {L['lv_'] for L in LS}:
            G=[L for L in LS if L['lv_']==l];X_=np.concatenate([L['P0_'] for L in G]);d,j=AT.query(X_,min(160,len(AX)));w=np.exp(-(d/.05)**2)*AV[j]+1e-12;w/=w.sum(1,keepdims=True);Y=(AS[j]*w[:,:,None]).sum(1)*SM((.10-d[:,:1])/.05)
            i=np.unique(X_.round(4),axis=0,return_inverse=True)[1].ravel();n=i.max()+1;c=np.bincount(i)[:,None];M=np.zeros((n,Y.shape[1]));np.add.at(M,i,Y);M/=c;at_=np.cumsum([0]+[len(L['P0_']) for L in G]);F_=np.concatenate([i[np.asarray(L['F'])+o] for L,o in zip(G,at_)]);E=np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]);A_=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n));dg=np.maximum(np.asarray(A_.sum(1)),1)
            for _ in range(even):M=.4*M+.6*(A_@M)/dg
            for L,o in zip(G,at_):L['ash']=M[i[o:o+len(L['P0_'])]]
    if game:   # the shares of the game's own cape, taken from where the place was before the cape became so much shorter: the same cloth on the same joints
        NM=sorted({str(b_) for n_,q_ in edit(g.m).sh.items() if 'hadow' not in n_ for b_ in q_['bone']});VX=[];VW=[];VA=[]
        for n_,q_ in edit(g.m).sh.items():
            if 'hadow' in n_ or not len(q_['P0']):continue
            nm=[str(x) for x in q_['bone']];cw=(q_['W']*np.array([x in col for x in nm])[q_['I']]).sum(1);pc_=edit(g.m).pieces(n_);k=np.isin(pc_,[i for i in range(pc_.max()+1) if (cw[pc_==i]>.3).mean()>.1 and np.ptp(q_['P0'][pc_==i][:,1])>.18])
            if not k.any():continue
            M=np.zeros((k.sum(),len(NM)));R=np.arange(k.sum())
            for c_ in range(q_['I'].shape[1]):np.add.at(M,(R,np.array([NM.index(x) for x in nm])[q_['I'][k,c_]]),q_['W'][k,c_])
            f_=edit(g.m).faces(n_,0);f_=f_[k[f_].all(1)];at_=np.cumsum(k)-1;f_=at_[f_];P_=np.asarray(q_['P0'],float)[k];ed=max(1,1);u_=np.array([(x+1/3,y+1/3,8-x-y-2/3) for x in range(8) for y in range(8-x)])/8   # the places between the points too: they lie 5 cm apart
            ar_=np.linalg.norm(np.cross(P_[f_[:,1]]-P_[f_[:,0]],P_[f_[:,2]]-P_[f_[:,0]]),axis=1)/2
            for q2,sel in((8,ar_>6e-4),(3,(ar_>5e-5)&(ar_<=6e-4)),(1,ar_<=5e-5)):
                u_=np.array([(x+1/3,y+1/3,q2-x-y-2/3) for x in range(q2) for y in range(q2-x)])/q2;VX.append(np.einsum('ij,fjk->fik',u_,P_[f_[sel]]).reshape(-1,3));VW.append(np.einsum('ij,fjk->fik',u_,M[f_[sel]]).reshape(-1,len(NM)));VA.append(np.repeat(ar_[sel]/len(u_),len(u_)))
        VX,VW,VA=np.concatenate(VX),np.concatenate(VW),np.concatenate(VA);u=VW.max(0)>1e-3;VW=VW[:,u];NM=[x for x,y in zip(NM,u) if y];mix=lambda W_,j,w:np.concatenate([(W_[j[a:a+1500]]*w[a:a+1500,:,None]).sum(1) for a in range(0,len(j),1500)]);b1=np.arange(GB-.03,1.62,.02);wd=np.array([np.percentile(np.abs(VX[np.abs(VX[:,1]-y)<.03,0]),97) if (np.abs(VX[:,1]-y)<.03).sum()>4 else np.nan for y in b1]);wd=np.interp(b1,b1[np.isfinite(wd)],wd[np.isfinite(wd)]);kz=(GT-GH)/(GT-GB)
        zc=np.array([np.median(VX[np.abs(VX[:,1]-y)<.03,2]) if (np.abs(VX[:,1]-y)<.03).sum()>4 else np.nan for y in b1]);zc=np.interp(b1,b1[np.isfinite(zc)],zc[np.isfinite(zc)]);XO=VX;f=lambda a,h:np.interp(h,b1,a);y_=np.where(VX[:,1]<GT,GT-(GT-VX[:,1])*kz,VX[:,1]);VX=np.c_[VX[:,0]*f(wd,y_)/np.maximum(f(wd,VX[:,1]),.02),y_,VX[:,2]-f(zc,VX[:,1])+f(zc,y_)]
        AI=[i for i,x in enumerate(NM) if ar.match(x)];o_=VA>1e-9;c0=np.unique((VX0:=np.c_[VX[:,0]*0,VX[:,1],VX[:,2]]) if 0 else (XO/.006).round().astype(int),axis=0,return_inverse=True)[1].ravel();a0=np.bincount(c0,VA+1e-12);XO=np.stack([np.bincount(c0,XO[:,i]*(VA+1e-12))/a0 for i in range(3)],1);WO=np.stack([np.bincount(c0,VW[:,i]*(VA+1e-12))/a0 for i in AI],1) if AI else np.zeros((len(a0),0));OT=cKDTree(XO)
        cell=np.unique((VX/.006).round().astype(int),axis=0,return_inverse=True)[1].ravel();n_=cell.max()+1;a_=np.bincount(cell,VA+1e-12);avg=lambda X:np.stack([np.bincount(cell,X[:,i]*(VA+1e-12))/a_ for i in range(X.shape[1])],1);VX,VW,VA=avg(VX),avg(VW),a_;VT=cKDTree(VX);print('  the shares of the game, taken from',round(GB,2),'to',round(GT,2),'for',round(GH,2),len(VX))
        for L in LS:
            d,j=VT.query(L['P0_'],160);w=np.exp(-(np.sqrt(np.maximum(d**2-d[:,:1]**2,0))/.022)**2)*VA[j]+1e-15;M=mix(VW,j,w/w.sum(1,keepdims=True))
            if AI:   # what lies over the arm goes with it as far down as in the long cape
                d,j=OT.query(L['P0_'],100);w=np.exp(-(np.sqrt(np.maximum(d**2-d[:,:1]**2,0))/.022)**2)*a0[j]+1e-15;A_=mix(WO,j,w/w.sum(1,keepdims=True));A_=np.maximum(A_,M[:,AI]);sa=A_.sum(1);A_*=np.minimum(1,1/np.maximum(sa,1e-9))[:,None];no=1-M[:,AI].sum(1);M=M*((1-np.minimum(sa,1))/np.maximum(no,1e-6))[:,None];M[:,AI]=A_
            W={}
            for i_,b_ in enumerate(NM):
                if M[:,i_].max()<1e-3:continue
                k=b_
                if k in col:
                    j_=ch[C[col[k]]];q_=j_.index(b.ix[k])
                    if k not in g.e.pal or col[k] not in new:k=next((b.name[a] for a in sorted(j_,key=lambda a:abs(j_.index(a)-q_)) if b.name[a] in g.e.pal),par[col[k]])
                elif k not in g.e.pal:k=held(b,b.ix[k],g.e.pal)
                W[k]=W.get(k,0)+M[:,i_]
            L['W']=W;L.pop('S');[L.pop(z,0) for z in('ash','P0_','lv_','k','Q')];L['N']=normals(L['P'],L['F'],L['N'])
    for L in LS if not game else ():
        P,S,F=L['Q'],L.pop('S'),L['F'];t=hold(P,S);old={}
        for k,w in L['W'].items():
            for q in ([par[col[k]]] if k in col else [gone.get(k,k)]):old[q]=old.get(q,0)+np.asarray(w,float)*(1-t)
        for k,w in cloth(P,S).items():old[k]=old.get(k,0)+w*t
        if 'ash' in L:   # over the shoulders and upper arms the game's cape goes with the arm: with the hanging joints alone the arms came through it (critics, 2026-12-30: Solel, Kiroc, Long, Theodora)
            a_=L.pop('ash')*(SM((P[:,1]-armfade[0])/(armfade[1]-armfade[0]))[:,None] if armfade else 1);tt=np.maximum(t,SM((1.43-P[:,1])/.06));own_=sum((w_ for b_,w_ in old.items() if ar.match(b_)),np.zeros(len(P)));sa=a_.sum(1);now=own_*(1-tt)+sa*tt;old={b_:w_*(1-tt) if ar.match(b_) else w_*(1-now)/np.maximum(1-own_,.02) for b_,w_ in old.items()};a_=a_*tt[:,None]
            for i_,b_ in enumerate(AN):old[b_]=old.get(b_,0)+a_[:,i_]
            z_=np.maximum(sum(old.values()),1e-6);old={b_:w_/z_ for b_,w_ in old.items()}
        L.pop('P0_',0);L.pop('lv_',0)
        k=L.pop('k')
        if k.any():
            old={b_:w*(1-k) for b_,w in old.items()}
            for sd,m in(('L',P[:,0]>0),('R',P[:,0]<=0)):q=next(x for x in('Jnt_%s_Arm1Twist'%sd,'Jnt_%s_Arm1'%sd) if x in g.e.pal);old[q]=old.get(q,0)+k*m
        L['W']=old;L.pop('Q');L['N']=normals(L['P'],F,L['N'])
    if soft:   # all shares evened out along the cloth: where they changed within a centimetre or two the cloth tore open and crumpled in the blow
        from scipy.sparse import csr_matrix
        for G in [[L for L in {id(p.L[l]):p.L[l] for p in PT if l<len(p.L)}.values()] for l in range(max(len(p.L) for p in PT))]:
            kw=sorted({b_ for L in G for b_ in L['W']});X_=np.concatenate([L['P'] for L in G]);M0=np.concatenate([np.stack([np.broadcast_to(np.asarray(L['W'].get(b_,0.),float),(len(L['P']),)) for b_ in kw],1) for L in G]);i=np.unique(X_.round(4),axis=0,return_inverse=True)[1].ravel();n=i.max()+1;c=np.bincount(i)[:,None];M=np.zeros((n,len(kw)));np.add.at(M,i,M0);M/=c;y_=np.zeros(n);y_[i]=X_[:,1];at_=np.cumsum([0]+[len(L['P']) for L in G]);F_=np.concatenate([i[np.asarray(L['F'])+o] for L,o in zip(G,at_)]);E=np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]);A_=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n));dg=np.maximum(np.asarray(A_.sum(1)),1);k_=.6*SM((top+.03-y_)/.08)[:,None]
            l_=np.median(np.linalg.norm(X_[np.concatenate([np.asarray(L['F'])[:,0]+o for L,o in zip(G,at_)])]-X_[np.concatenate([np.asarray(L['F'])[:,1]+o for L,o in zip(G,at_)])],axis=1))
            for _ in range(max(4,int(soft*min(1,(.012/max(l_,1e-3))**2)))):M=(1-k_)*M+k_*(A_@M)/dg
            for L,o in zip(G,at_):m_=M[i[o:o+len(L['P'])]];L['W']={b_:m_[:,j] for j,b_ in enumerate(kw) if m_[:,j].max()>1e-4}
    if blur:   # every layer of the cloth at a place takes the same shares: the mean of all that lies within blur metres (folds, lining and hem moved by different shares cut through each other over the raised arm)
        G=[L for L in LS if any(L is p.L[0] for p in PT)];kw=sorted({b_ for L in LS for b_ in L['W']});col_=lambda L:np.stack([np.broadcast_to(np.asarray(L['W'].get(b_,0.),float),(len(L['P']),)) for b_ in kw],1);X_=np.concatenate([L['P'] for L in G]);M0=np.concatenate([col_(L) for L in G]);i=np.unique((X_/.007).round().astype(int),axis=0,return_inverse=True)[1].ravel();n=np.bincount(i)[:,None];avg=lambda A:np.stack([np.bincount(i,A[:,j]) for j in range(A.shape[1])],1)/n;X_,M0=avg(X_),avg(M0);BT=cKDTree(X_);k_=min(len(X_),260)
        for L in LS:
            d,j=BT.query(L['P'],k_);w=np.exp(-(d/blur)**2)+1e-12;w/=w.sum(1,keepdims=True);M=np.concatenate([(M0[j[a:a+2000]]*w[a:a+2000,:,None]).sum(1) for a in range(0,len(j),2000)]);L['W']={b_:M[:,q] for q,b_ in enumerate(kw) if M[:,q].max()>1e-4}
    TZ=cKDTree(Z['P'][Z['v']])
    KW=sorted({b_ for L in LS for b_ in L['W']});G=list({id(p.L[0]):p.L[0] for p in PT}.values());CP=np.concatenate([L['P'] for L in G]);CW=np.concatenate([np.stack([np.broadcast_to(np.asarray(L['W'].get(b_,0.),float),(len(L['P']),)) for b_ in KW],1) for L in G]);CT=cKDTree(CP)
    # what else hangs on these joints (tassels, clasps, points on the cloth) goes along whole
    for n,q in g.e.sh.items():
        nm=q['bone'];h=np.array([str(x) in col or str(x) in gone for x in nm])
        w=(q['W']*h[q['I']]).sum(1);v=np.flatnonzero((w>.02)&(q['drop']!=9))
        if not len(v):continue
        P=np.asarray(q['P'][v],float);d,j=TZ.query(P,4);x=1/(d+.004)**2;x/=x.sum(1,keepdims=True);D=((V_-Z['P'])[Z['v']][j]*x[:,:,None]).sum(1);Q=P+D;pc=g.e.pieces(n)[v]
        all_=g.e.pieces(n);part=np.ones(len(v))
        for i in np.unique(pc):
            z=pc==i
            if any(n.endswith(x_) and i in y_ for x_,y_ in stay):part[z]=0;D[z]=0;continue   # hangs on a plate over the cloth: goes with the plate alone (Yanjin's grey flaps splayed into needles)
            if (w[all_==i]<.1).mean()>.15 and np.ptp(q['P'][all_==i][:,1])<.35 and not(np.ptp(P[z][:,1])>.12 and np.median(CT.query(P[z])[0])<.03):part[z]=w[v[z]];D[z]=0;continue   # held by the outfit above, only its end hangs with the cape: shares as they were
            if np.ptp(P[z],0).max()<.12:D[z]=D[z].mean(0)
        d,j=T.query(P,8);x=1/(d+.004)**2;S=(SX[j]*(x/x.sum(1,keepdims=True))[:,:,None]).sum(1);t=np.minimum(hold(Q,S),1)*part;W={}
        I,Wv=q['I'][v],q['W'][v]
        for k in range(I.shape[1]):
            for a in np.unique(I[:,k]):s=str(nm[a]);s=par[col[s]] if s in col else gone.get(s,s);W[s]=W.get(s,0)+np.where(I[:,k]==a,Wv[:,k],0)*(1-t)
        for k,x in cloth(Q,S).items():W[k]=W.get(k,0)+x*t
        d,j=CT.query(Q,400 if glue else 6);x=np.exp(-(d/glue)**2)+1e-9 if glue else 1/(d+.003)**2;x/=x.sum(1,keepdims=True);c_=SM(((.12 if glue else .045)-d[:,0])/.02)*(part>0);Y=(CW[j]*x[:,:,None]).sum(1)   # what lies on the cloth moves exactly as the cloth under it does, shoulder and arm too: the plum band of Credna's cloak sank into it in the blow
        W={k:np.asarray(W.get(k,0.))*(1-c_)+(Y[:,KW.index(k)]*c_ if k in KW else 0) for k in {*W,*KW}};W={k:np.broadcast_to(x_,(len(v),)) for k,x_ in W.items() if np.max(x_)>1e-3}
        q['P'][v]=P+D;g.e.weigh(n,v,{k:x for k,x in W.items() if k in g.e.pal or x.max()>.01});print('  with the cape',n[-18:],len(v))
    if under is not None:   # the cloak's outer cloth under a broad band sewn on it is left out: band and cloth bend in different places and the cloth came through in the blow
        q=g.e.sh[g.shape];f=g.e.faces(g.shape,0);f=f[(g.e.pieces(g.shape)[f]==under).all(1)&(q['drop'][f]!=9).all(1)];P=np.asarray(q['P'],float);ed=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);_,iu=np.unique(P[:].round(4),axis=0,return_inverse=True);iu=iu.ravel();eu,ei,ec=np.unique(np.sort(iu[ed],1),axis=0,return_index=True,return_counts=True);bd=ed[ei[ec==1]];t_=np.linspace(0,1,12)[:,None,None];ET=cKDTree((P[bd[:,0]]*(1-t_)+P[bd[:,1]]*t_).reshape(-1,3)[:,:2]);SP=np.einsum('ij,fjk->fik',bc,P[f]).reshape(-1,3);ST=cKDTree(SP)
        for L in G if 0 else {id(l):l for p in PT for l in p.L}.values():
            F=np.asarray(L['F']);c=L['P'][F].mean(1);n_=np.cross(L['P'][F[:,1]]-L['P'][F[:,0]],L['P'][F[:,2]]-L['P'][F[:,0]]);k=(n_[:,2]<0)&(ST.query(c)[0]<.03)&(ET.query(c[:,:2])[0]>.012)&(cKDTree(SP[:,:2]).query(c[:,:2])[0]<.012);L['F']=F[~k];print('  cloth left out under the band',int(k.sum()),'of',len(F),[int(z.sum()) for z in((n_[:,2]<0),(ST.query(c)[0]<.03),(ET.query(c[:,:2])[0]>.012),(cKDTree(SP[:,:2]).query(c[:,:2])[0]<.012))],len(f)) if len(F)>3000 else 0
    g.bones={**getattr(g,'bones',{}),**B};data={};rr_=[]
    for j in [*new,*side]:
        for i,a in enumerate(ch[C[j]]):
            k=b.name[a];o={x:v for x,v in b.U[k].items() if x.startswith('cloth')};d={'cloth_use_capsule':[1],'cloth_radius':[round(.02+.01*min(i,2),3)]}
            if rest:   # as far off the collision shapes of back and hips as the clothes over them are thick: armour, sashes and pouches came through the cape
                p=B[k][:3,3];C3=[(W0[b.ix[n_],:3,3],float(b.U[n_]['col'][0])) for n_ in('Jnt_C_Hip','Jnt_C_Spine1','Jnt_C_Spine2') if 'col' in b.U.get(n_,{})];ys=[q_[0][1] for q_ in C3];cz,cr=[np.interp(p[1],ys,[f_(q_) for q_ in C3]) for f_ in(lambda q_:q_[0][2],lambda q_:q_[1])]
                x_=np.linspace(-.02,abs(p[0])+.02,12)*(1 if p[0]>=0 else -1);zb_=map_coordinates(Zb,[(x_+.6)/gx,np.full(12,(max(p[1],.85)-.8)/gy)],order=1,mode='nearest');k_=zb_<cz-.03;th=(np.hypot(x_,zb_-cz)-cr)[k_].max() if k_.any() else 0;d0=np.hypot(p[0],p[2]-cz)-cr   # never farther than it hangs at rest
                d['cloth_radius']=[round(float(np.clip(th+.012,rest,max(rest,min(.13,d0)))),3)];rr_.append(d['cloth_radius'][0])
            if i==0:d.update(cloth_param=[damp,stiff,grav],cloth_param2=[.5,.25,0.],cloth_tag=[3 if rest else o.get('cloth_tag',[2])[0]],cloth_quiver=[1],**({} if rest else dict(cloth_flag=[1])))   # 3: back, hips and legs, not the arms: with those it goes by its shares
            if rest:d.update(cloth_y_limited=[1],cloth_y_angle=[ylow if i else -60.,45.],cloth_z_limited=[1],cloth_z_angle=[-35.,35.])
            else:d.update(cloth_y_limited=[1],cloth_y_angle=[-2.,45.])
            data[k]=d
    g.clothdata={**getattr(g,'clothdata',{}),**data};print('  off the back',rr_);print('  cape falls',info,'half width %.2f -> %.2f'%(np.interp(lo+.03,yy,w0),hw))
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
        for k in [k for k in range(b.ns) if struct.unpack_from('<H',d,Q(fs+24)+2*k)[0]==i]:struct.pack_into('<12f',d,inv+48*k,*np.linalg.inv(new[i])[:3].ravel())
        assert not (b.sl[b.ns:]==i).any(),nm
    for nm,D in g.clothdata.items():
        i=b.ix[nm];o=arr+96*i;keep=[(k,v) for k,v in b.U[nm].items() if not k.startswith('cloth')];z=keep+list(D.items());tab=L.add(bytes(64*len(z)))
        for j,(k,v) in enumerate(z):
            f=isinstance(v[0],float);p=L.add(struct.pack('<%d%s'%(len(v),'f' if f else 'i'),*v));e=tab+64*j;L.refs[e]=k.encode();L.ptrs[0]|={e,e+8};struct.pack_into('<QQI',d,e,0,p,len(v));d[e+0x14]=int(f)
        q=L.dictionary([k for k,_ in z])
        for a,v in((o+8,tab),(o+16,q)):struct.pack_into('<Q',d,a,v);L.ptrs[0].add(a);L.refs.pop(a,None)
        struct.pack_into('<H',d,o+0x32,len(z))
    print('  joints moved',n,'cloth values on',len(g.clothdata))
