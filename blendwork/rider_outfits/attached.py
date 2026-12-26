"""Nothing floats: python3 attached.py MODELS_DIR CD_... lists the pieces of a rider version that hang on nothing (more than one or two GAP from everything that is joined to the body), but did not in the normal outfit"""
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from rideredit import Body
GAP=.008
def pieces(path,m):
    b=Body(m,path);b.prep();V=b.V;off=0;F=[];nm=[];b.at={}
    for n,P,f,at in b.sh:
        if 'hadow' in n:off+=len(P);continue
        b.at[n]=off;F.append(f+off);nm+=[n]*len(f);off+=len(P)
    f=np.concatenate(F);nm=np.array(nm);k=np.linalg.norm(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]),axis=1)>1e-9;f,nm=f[k],nm[k]
    ix=np.unique(V.round(4),axis=0,return_inverse=True)[1].ravel();g=ix[f];n=ix.max()+1;c=connected_components(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(n,n)))[1][g[:,0]];c=np.unique(c,return_inverse=True)[1]
    # points on every face, about 8 mm apart
    e=np.max([np.linalg.norm(V[f[:,i]]-V[f[:,i-1]],axis=1) for i in range(3)],0);S=[];C=[]
    for q in np.unique(np.clip(np.ceil(e/.008).astype(int),1,14)):
        w=np.clip(np.ceil(e/.008).astype(int),1,14)==q;a=(np.stack(np.meshgrid(*[np.arange(q+1)]*2),-1).reshape(-1,2))/q;a=a[a.sum(1)<=1+1e-9];a=np.c_[a,1-a.sum(1)];S.append(np.einsum('ij,fjk->fik',a,V[f[w]]).reshape(-1,3));C.append(np.repeat(c[w],len(a)))
    return b,V,f,nm,c,np.concatenate(S),np.concatenate(C)
def groups(path,m):
    b,V,f,nm,c,S,C=pieces(path,m);N=c.max()+1;q=np.floor((S-S.min(0))/GAP).astype(np.int64)+1;D=q.max(0)+3;key=lambda q:(q[:,0]*D[1]+q[:,1])*D[2]+q[:,2]
    u=np.unique(key(q)*N+C);K,Cu=u//N,u%N;E=[]   # which pieces have points in each cube, and in the cubes beside it
    first=np.unique(K,return_index=True);x=Cu[np.repeat(first[1],np.diff(np.r_[first[1],len(K)]))];E.append(np.c_[Cu,x])
    for a in np.ndindex(3,3,3):
        s=((a[0]-1)*D[1]+a[1]-1)*D[2]+a[2]-1
        if s<=0:continue
        j=np.searchsorted(first[0],K+s);j=np.minimum(j,len(first[0])-1);h=first[0][j]==K+s;E.append(np.unique(np.c_[Cu[h],Cu[first[1][j[h]]]],axis=0))
    E=np.concatenate(E);main=0
    g=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(N,N)))[1];main=np.bincount(g[c]).argmax()
    return b,V,f,nm,c,g,main
def loose(path,m,full=False):
    b,V,f,nm,c,g,main=groups(path,m);o=[]
    for q in np.unique(g):
        if q==main:continue
        k=g[c]==q;v=np.unique(f[k]);o.append((nm[k][0][len(m)+1:],int(k.sum()),V[v].min(0).round(2).tolist(),V[v].max(0).round(2).tolist())+((nm[k],f[k],b.at),)*full)
    return o
def new(path,m,full=False):
    y=loose(None,m);return [p for p in loose(path,m,full) if not any(np.abs(np.array(p[2])-q[2]).max()<.03 and np.abs(np.array(p[3])-q[3]).max()<.03 for q in y)]
def tidy(e,out,finish):
    """what hangs on nothing any more goes too, in every detail level (not the feet and shoes: they are only joined less closely)"""
    def leg(p):   # legwear is no loose piece: where it hangs on nothing the thigh is missing (covered.py)
        nm,f,at=p[4];return np.mean([e.on(n,r'Leg|Knee|Foot|Toe')[np.unique(f[nm==n])-at[n]].mean() for n in np.unique(nm)])>.5 and np.ptp([p[2][1],p[3][1]])>.2
    for _ in range(2):
        w=[p for p in new(out,e.m,True) if 'Body' not in p[0] and p[3][1]>.20 and not leg(p)]
        if not w:return
        for p in w:
            nm,f,at=p[4]
            for n in np.unique(nm):
                q=e.sh[n];v=np.unique(f[nm==n])-at[n];L=e.S[n][2];z=np.zeros(len(q['P']),bool);z[v]=True
                if len(L)>1:
                    u=np.unique(np.r_[e.faces(n,0)[e.kept(n,0)].ravel(),np.array(q.get('add',{}).get(0,[]),int).ravel()]).astype(int);t=cKDTree(q['P'][u])
                    for l in range(1,len(L)):
                        x=np.unique(np.r_[e.faces(n,l)[e.kept(n,l)].ravel(),np.array(q.get('add',{}).get(l,[]),int).ravel()]).astype(int)
                        if len(x):z[x]=z[u][t.query(q['P'][x])[1]]
                for l in range(len(L)):
                    e.lose(n,l,z[e.faces(n,l)].any(1))
                    if l in q.get('add',{}):q['add'][l]=[x for x in q['add'][l] if not z[list(x)].any()]
                if 'hold' in q:q['hold'][z]=False
            print(e.m,'left out, it hung on nothing:',*p[:4])
        finish(e,out)
def go(a):
    try:
        d,m=a;return m,new(f'{d}/{m}.zst',m)
    except Exception:
        import traceback;return a[1],traceback.format_exc()[-300:]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for m,o in p.imap(go,[(sys.argv[1],m) for m in sys.argv[2:]]):
            print(m,'ok' if not o else o)
