"""what lay under another cloth in the outfit's own shape stays under it in the riding version.
Shortened and laid over the seated thighs, layers that were centimetres apart come to lie millimetres apart, with joints that differ a little: the lower one came through the upper one in ragged patches as soon as the rider moved
(owner, 2026-12-28; critics, 2026-12-29: Maria, Cleobulus, Nydine, Aurora). Which of two layers is the upper one is read from the outfit as the game has it. Well inside the upper layer the lower one is left out, as in the game's own models;
near the upper one's edge, and under belts and sashes, it goes in under it and moves exactly as it does."""
import numpy as np
from scipy.spatial import cKDTree
BC=np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,1],[4,1,1],[1,4,1],[1,1,4],[1,1,0],[0,1,1],[1,0,1]],float);BC/=BC.sum(1,keepdims=True)
unit=lambda n:n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12)
class Sheet:
    """one cloth: rest places O, places now P, faces F, weights as a matrix, which vertices of what it is"""
    def __init__(s,key,O,P,F,W,src,ids,alpha=None):s.key,s.O,s.P,s.F,s.W,s.src,s.ids=key,O,P,F,W,src,ids
    def outside(s):
        """samples of its outside: rest place, normal at rest, place, normal, distance from its edge now, weights"""
        F=s.F;t=s.O[F];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);l=np.linalg.norm(n,axis=1);ok=(l>1e-10)&((n*t.mean(1)*[1,0,1]).sum(1)>0);F=F[ok]
        if len(F)<8:return None
        _,w=np.unique(s.P.round(4),axis=0,return_inverse=True);w=w.ravel();G=w[F];e=np.sort(np.r_[G[:,:2],G[:,1:],G[:,[2,0]]],1);e,c=np.unique(e,axis=0,return_counts=True);rim=np.unique(e[c==1]);first=np.zeros(w.max()+1,int);first[w]=np.arange(len(w))
        def nor(X):
            o=np.zeros((w.max()+1,3));m=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])
            for k in range(3):np.add.at(o,G[:,k],m)
            return unit(o)[w]
        n0,n1=nor(s.O),nor(s.P);u=lambda a:np.einsum('ij,fj...->fi...',BC,a[F]).reshape((-1,)+a.shape[1:]);X=u(s.P);a=np.linalg.norm(np.cross(s.P[F[:,1]]-s.P[F[:,0]],s.P[F[:,2]]-s.P[F[:,0]]),axis=1);good=np.repeat(a>1e-10,len(BC))
        far=cKDTree(s.P[first[rim]]).query(X)[0] if len(rim) else np.full(len(X),9.)
        return [z[good] for z in(u(s.O),unit(u(n0)),X,unit(u(n1)),far,u(s.W))]
def sheets(g,names,level=0):
    from build import _cols
    R=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Grad' in n or not len(q['P']):continue
        f=g.e.faces(n,0);f=f[g.e.kept(n,0)&(q['drop'][f]!=9).all(1)]
        if not len(f):continue
        pc=g.e.pieces(n);M=_cols(q,names);P=np.asarray(q['P'],float);O=np.asarray(q['P0'],float)
        for i in np.unique(pc[f[:,0]]):
            k=f[pc[f[:,0]]==i];v,r=np.unique(k,return_inverse=True)
            if O[v,1].min()>1.12 or len(k)<4:continue
            R.append(Sheet((n,int(i)),O[v],P[v],r.reshape(-1,3),M[v],('shape',n),v))
    for p in g.parts:
        L=p.L[min(level,len(p.L)-1)]
        if 'O' not in L or not len(L['F']):continue
        v,r=np.unique(L['F'],return_inverse=True);W=np.zeros((len(v),len(names)))
        for b,x in L['W'].items():W[:,names.index(b)]=np.broadcast_to(np.asarray(x,float),(len(L['P']),))[v]
        R.append(Sheet((p.name,-1),L['O'][v],np.asarray(L['P'],float)[v],r.reshape(-1,3),W,('part',L),v))
    return R
def keep_under(g,inner=.024,reach=.040,gap=.0035,fade=.030):
    names=sorted({str(b) for q in g.e.sh.values() for b in q['bone']}|{b for p in g.parts for L in p.L for b in (L.get('W') or ())});top=sheets(g,names);outs=[(s,s.outside()) for s in top];outs=[(s,o,cKDTree(o[0]),cKDTree(o[2])) for s,o in outs if o is not None and np.ptp(s.P,axis=0).max()>.05]
    nl=max([len(p.L) for p in g.parts if p.L and 'O' in p.L[0]] or [1]);log=[]
    for lv in range(nl):
        S=top if lv==0 else [s for s in sheets(g,names,lv) if s.src[0]=='part']
        for s in S:
            hid=np.zeros(len(s.P),bool);mv=np.zeros(len(s.P));D=np.zeros((len(s.P),3));W=s.W.copy();to=np.zeros(len(s.P));low=s.P[:,1]<1.06
            if not low.any() or s.key in getattr(g,'stiff',()) or s.src[0]=='shape' and np.ptp(s.O,axis=0).max()<.10:continue   # belts and medallions (atelier.asis), tassels and beads (charm) and small ornaments stay whole
            T0=cKDTree(s.O);nb=T0.query(s.O,min(24,len(s.O)))[1]
            if nb.ndim==1:nb=nb[:,None]
            for o,(O,N0,X,N,far,JW),K0,K in outs:
                if o.key==s.key:continue
                d,k=K0.query(s.O,distance_upper_bound=.06);z=np.isfinite(d)
                if z.sum()<8:continue
                h0=np.full(len(d),np.nan);h0[z]=((s.O[z]-O[k[z]])*N0[k[z]]).sum(1);lat=np.zeros(len(d));lat[z]=np.sqrt(np.maximum(d[z]**2-h0[z]**2,0));un=np.where(z&(lat<.02),np.where(h0<-.0004,1.,np.where(h0>.0004,0.,np.nan)),np.nan)
                import warnings
                with warnings.catch_warnings():warnings.simplefilter('ignore');u=np.nan_to_num(np.nanmean(un[nb],1),nan=0.)
                under=(u>.7)&low
                if under.sum()<4:continue
                d,k=K.query(s.P,distance_upper_bound=.05);z=np.isfinite(d)&under
                if not z.any():continue
                i=np.flatnonzero(z);k=k[i];h=((s.P[i]-X[k])*N[k]).sum(1);la=np.sqrt(np.maximum(d[i]**2-h**2,0))
                hid[i]|=(far[k]>inner)&(la<.012)&(np.abs(h)<reach)
                c=(h>-gap-.02)&(h<.030)&(la<fade);w=np.clip(1-la/fade,0,1);w=w*w*(3-2*w)*c;need=np.clip(h+gap,0,.022)*w;b=w>to[i]
                j=i[b];to[j]=w[b];D[j]=-N[k[b]]*need[b][:,None];W[j]=s.W[j]*(1-w[b])[:,None]+JW[k[b]]*w[b][:,None]
            f=hid[s.F].all(1);t=np.flatnonzero((to>.02)&~hid)
            if not f.any() and not len(t):continue
            if lv==0:log.append('%s out %d of %d, in %d'%(s.key[0].split('__')[-1]+(':%d'%s.key[1] if s.key[1]>=0 else ''),f.sum(),len(f),len(t)))
            if s.src[0]=='shape':
                q=g.e.sh[s.src[1]];g.e.cover(s.src[1],s.ids[hid]);v=s.ids[t]
                if len(v):q['P'][v]=s.P[t]+D[t];g.e.weigh(s.src[1],v,{b:x for b,x in zip(names,W[t].T) if x.max()>1e-3 and b in g.e.pal});q['done'][v]=True
            else:
                L=s.src[1];dead=np.zeros(len(L['P']),bool);dead[s.ids[hid]]=True;L['F']=np.asarray(L['F'])[~dead[L['F']].all(1)];P=np.asarray(L['P'],float).copy();P[s.ids[t]]+=D[t];L['P']=P
                full={b:np.broadcast_to(np.asarray(x,float),(len(P),)).copy() for b,x in L['W'].items()}
                for b,x in zip(names,W[t].T):
                    if b in full:full[b][s.ids[t]]=x
                    elif len(x) and x.max()>1e-3:full[b]=np.zeros(len(P));full[b][s.ids[t]]=x
                L['W']=full
    if log:print('  under:','; '.join(log))
    g._bg=None
