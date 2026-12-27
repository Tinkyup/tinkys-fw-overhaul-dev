"""A sash, a tabard or a row of tabs down the front, shortened without squeezing it (owner, 2026-12-26: "THEY ALL LOOK SUPER ROUGH AROUND THE EDGES"). Its lower end with hem, fringe and picture slides
up as it is until it ends at the height h; what would come out above the belt goes. It lies on one smooth sheet in front of the skirt, so it cannot crumple, and moves with the skirt beside it.
wraps.py: d['sash']={shape: {(pieces): (h, top of the visible part[, gap, or 'own': as the panel's own upper part lay, or 'press': the same, but pressed together from below instead of slid, for plain cloth that is one with the sides[, how far its upper end goes in behind the belt]])}}"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
g=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2);g=(g+1/3)/5;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
YY=np.arange(.3,1.5,.01)
def sheet(p):
    """a smooth sheet z=a(y)+c(y)*x*x through the points p; a and c for the heights YY"""
    A=np.full(len(YY),np.nan);C=A.copy()
    for i,y in enumerate(YY):
        w=np.exp(-((p[:,1]-y)/.03)**2);k=w>.02
        if w[k].sum()<3:continue
        x2=p[k,0]**2;M=np.array([[w[k].sum(),(w[k]*x2).sum()],[(w[k]*x2).sum(),(w[k]*x2*x2).sum()+w[k].sum()*2e-6]]);a,c=np.linalg.solve(M,[(w[k]*p[k,2]).sum(),(w[k]*p[k,2]*x2).sum()]);A[i]=a;C[i]=np.clip(c,-6,1)
    k=np.isfinite(A);return np.interp(YY,YY[k],A[k]),np.interp(YY,YY[k],C[k])
def at(S,x,y):return np.interp(y,YY,S[0])+np.interp(y,YY,S[1])*x*x
def sash(m,path,o,say=True):
    if not o:return
    from rideredit import Edit
    e=Edit(m,path);o0=Edit(m)
    for q in e.sh.values():q['done'][:]=False
    allids={n:[i for a,x in o.items() if n in e.named(a) for t in x for i in t] for n in e.sh}
    for n,ids in allids.items():   # its faces are all there again
        if not ids:continue
        pc=o0.pieces(n)
        for l in range(len(e.S[n][2])):
            a,b=o0.faces(n,l),e.faces(n,l);k=(a!=b).any(1)&(a<len(pc)).all(1);k[k]=np.isin(pc[a[k][:,0]],ids);off,cnt,first=e.S[n][2][l]
            for i in np.flatnonzero(k):e.d[off+6*i:off+6*i+6]=(a[i]-first).astype('<u2').tobytes()
    # the cloth beside and under it, as it is on the rider version
    S=[];SW=[];bones=sorted({str(b) for q in e.sh.values() for b in q['bone']});bi={b:i for i,b in enumerate(bones)}
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Parts' in n:continue
        pc=o0.pieces(n);P=q['P'];f=e.faces(n,0);f=f[e.kept(n,0)];f=f[(f<len(pc)).all(1)];sz={i:np.ptp(o0.sh[n]['P0'][np.flatnonzero(pc[:len(o0.sh[n]['P0'])]==i)],axis=0).max() for i in np.unique(pc)};big=np.array([sz[i]>.2 and i not in allids[n] for i in pc])
        f=f[big[f[:,0]]&(P[f][:,:,2].min(1)>-.03)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Clavicle')[f].max(1)<.2)&(P[f][:,:,1].min(1)<1.1)]
        if not len(f):continue
        S.append(np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3));W=np.zeros((len(P),len(bones)));B=np.array([bi[str(b)] for b in q['bone']]);np.add.at(W,(np.repeat(np.arange(len(P)),q['I'].shape[1]),B[q['I']].ravel()),q['W'].ravel());SW.append(np.einsum('ij,fjk->fik',g,W[f]).reshape(-1,len(bones)))
    S=np.concatenate(S);SW=np.concatenate(SW)
    for a,x in o.items():
        for n in e.named(a):
            q=e.sh[n];pc=o0.pieces(n);O=o0.sh[n]['P0'];uv0=o0.sh[n]['uv'];L=min(len(pc),len(O));pc=pc[:L];O=O[:L]
            for ids,(h,top,*r) in x.items():
                gap,tk=(*r,None)[:2] if r else (.016,None);press=gap=='press';own=press or gap=='own';gap=0. if own else gap;v=np.flatnonzero(np.isin(pc,ids)&(O[:,2]>-.02))
                if not len(v):print(m,'sash: nothing there',n,ids);continue
                size={i:np.ptp(O[pc==i],axis=0).max() for i in ids};inn=np.zeros(L,bool);inn[v]=True;fix=np.zeros(L,bool)   # fix: what goes on above the belt stays as it was
                for l in range(len(e.S[n][2])):
                    f=o0.faces(n,l);f=f[(f<L).all(1)];f=f[inn[f].any(1)];fix[f[(O[f][:,:,1]>top).any(1)]]=True
                small=np.array([size.get(i,9)<.10 for i in pc]);hang=inn&(O[:,1]<=top);vis=v[(O[v,1]<top)&~small[v]];vis=vis if len(vis) else v[O[v,1]<top];lo=O[hang,1].min();D=h-lo
                if D<=0:continue
                S0=sheet(O[vis]);hw=np.array([np.percentile(np.abs(O[vis,0][np.abs(O[vis,1]-y)<.03]),95) if (np.abs(O[vis,1]-y)<.03).any() else np.nan for y in YY]);k=np.isfinite(hw);hw=gaussian_filter1d(np.interp(YY,YY[k],hw[k]),2)
                wmax=hw[(YY>lo)&(YY<top)].max();side=np.abs(S[:,0])<wmax+.01;front=S[side];C=np.interp(front[:,1],YY,S0[1])
                base=np.array([(lambda k:(front[k,2]-C[k]*front[k,0]**2).max() if k.any() else np.nan)(np.abs(front[:,1]-y)<.012) for y in YY]);k=np.isfinite(base);base=np.interp(YY,YY[k],base[k])+gap;a0=S0[0].copy()
                A=np.where(YY>top-.02,a0,np.maximum(base,a0[np.argmin(np.abs(YY-top))]));lowk=YY<h-.05;A[lowk]=A[np.argmax(~lowk)]
                for i in range(len(YY)-2,-1,-1):
                    if YY[i]<top:A[i]=max(A[i],A[i+1]-.002)   # it does not swing back under itself
                A=np.maximum(gaussian_filter1d(A,3),np.where(YY>top-.05,-9,A-.004));S1=(A,S0[1])
                if own:S1=S0   # it lies as the upper part of the panel itself lay, with its weights
                if tk:S1=(S1[0]-tk*np.clip((YY-top+.06)/.05,0,1),S1[1])   # its end goes in behind the belt
                Q=O.copy();U=uv0.copy();mv=hang.copy()
                y=O[:,1];y1=h+(y-lo)*(top-h)/(top-lo) if press else y+D;t=np.clip((y1-(top-.10))/.10,0,1);sc=np.minimum(np.interp(np.minimum(y1,top),YY,hw)/np.maximum(np.interp(y,YY,hw),1e-3),1.);xs=O[:,0]*(1-t+t*np.maximum(sc,.5));xs=O[:,0] if press else xs;z1=at(S1,xs,np.minimum(y1,top+.01))+(O[:,2]-at(S0,O[:,0],y))
                Q[mv]=np.c_[xs,y1,z1][mv]
                for i in ids:   # ornaments keep their shape
                    if size[i]>=.10:continue
                    k=mv&(pc==i)
                    if k.any():c=O[k].mean(0);yc=c[1]+D;Q[k]=O[k]+[0,D,at(S1,c[0],yc)-at(S0,c[0],c[1])]
                gone=mv&(Q[:,1]>top)
                for i in ids:
                    if size[i]<.10:k=mv&(pc==i);gone[k]=bool(k.any() and (Q[k,1].mean()>top-.01))
                # top edge: points above the belt come down to it along an edge
                T={};k_=0
                for l in range(len(e.S[n][2])):
                    f=o0.faces(n,l);ok=(f<L).all(1);f_=np.where(f<L,f,0);z=ok&mv[f_].any(1);part=z&~mv[f_].all(1);low=z&~part;stay=fix[f_].all(1)&ok&inn[f_].any(1)&(O[f_][:,:,1]>top).any(1);dead=low&gone[f_].all(1)|low&small[f_[:,0]]&gone[f_].any(1)
                    cr=low&~dead&gone[f_].any(1)
                    for i in range(3):
                        for j in range(3):
                            if i!=j:
                                for a_,b_ in f_[cr][gone[f_[cr][:,i]]&~gone[f_[cr][:,j]]][:,[i,j]]:T.setdefault(int(a_),set()).add(int(b_))
                    mask=np.zeros(len(e.faces(n,l)),bool);mask[:len(f)]=dead|part&(not press);e.lose(n,l,mask);k_+=int(dead.sum())
                for a_,bs in T.items():
                    b=min(bs,key=lambda b:abs(Q[b,0]-Q[a_,0]));t_=np.clip((Q[a_,1]-top)/max(Q[a_,1]-Q[b,1],1e-6),0,1);Q[a_]=Q[a_]+(Q[b]-Q[a_])*t_;U[a_]=uv0[a_]+(uv0[b]-uv0[a_])*t_
                # weights: of the skirt round it, the hip's at the belt
                w=np.flatnonzero(mv);tr=cKDTree(np.c_[S[:,0]/.04,S[:,1]/.02]);X=Q[w];M=np.zeros((len(w),len(bones)));d,j=tr.query(np.c_[X[:,0]/.04,np.minimum(X[:,1],top)/.02],60);g_=np.exp(-(d-d[:,:1])**2/2);g_/=g_.sum(1,keepdims=True);M=np.einsum('ij,ijk->ik',g_,SW[j]);hp=np.clip((top-X[:,1])/.04,0,1)[:,None]
                for i in ids:
                    if size[i]<.10:
                        k=pc[w]==i
                        if k.any():M[k]=M[k].mean(0);hp[k]=hp[k].mean()
                if own:
                    q0=o0.sh[n];u=v[~small[v]&(O[v,1]<top+.06)];u=u if len(u) else v;B=np.array([bi[str(b)] for b in q0['bone']]);A0=np.zeros((len(u),len(bones)));np.add.at(A0,(np.repeat(np.arange(len(u)),q0['I'].shape[1]),B[q0['I'][u]].ravel()),q0['W'][u].ravel());d,j=cKDTree(O[u][:,:2]/[.03,.02]).query(X[:,:2]/[.03,.02],min(12,len(u)));g_=np.exp(-(d-d[:,:1])**2/2);g_/=g_.sum(1,keepdims=True);M=np.einsum('ij,ijk->ik',g_,A0[j]);hp=np.ones((len(w),1))
                    for i in ids:
                        if size[i]<.10 and (pc[w]==i).any():M[pc[w]==i]=M[pc[w]==i].mean(0)
                pal=np.array([bi[str(b)] for b in q['bone']]);HI=bi['Jnt_C_Hip'];M=M*hp;M[:,HI]+=1-hp[:,0];R=M[:,pal];R/=np.maximum(R.sum(1,keepdims=True),1e-6);c=q['W'].shape[1];od=np.argsort(-R,1)[:,:c];W=np.take_along_axis(R,od,1);W/=W.sum(1,keepdims=True)
                q['P'][w]=X;q['uv'][w]=U[w];q['W'][w]=W;q['I'][w]=np.where(W>0,od,0);q['done'][w]=True;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),w).astype(int)
                back=np.setdiff1d(np.flatnonzero(inn&~mv),w)   # above the belt: as on the normal outfit
                q['P'][back]=O[back]
                if say:print(m,'sash slides up %.2f'%D,n,ids[:6],len(w),'points',k_,'faces gone, at the belt',len(T))
    e.save(path)
if __name__=='__main__':
    import sys,ast;sash(sys.argv[2],sys.argv[1]+'/'+sys.argv[2]+'.zst',ast.literal_eval(sys.argv[3]))
