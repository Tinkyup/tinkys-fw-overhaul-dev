"""Nothing floats while it rides: python3 floating.py MODELS_DIR CD_... takes the pieces of a rider version as they hang in the saddle (contact.py keeps the simulated poses) and
lists those further than FAR from everything that is joined to the body, where the normal outfit had something to hold them"""
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import contact as K
FAR=.02
ARMS=[a for a in('CD_290','CD_276','CD_284','CD_286')]
def gaps(path,m,sim,arms=ARMS):
    """{piece (its box in the bind pose): the widest gap in a pose, and where}"""
    b=K.rider(m,path);f=b.F[K.faces(b)];V=b.V;ix=np.unique(V.round(4),axis=0,return_inverse=True)[1].ravel();g=ix[f];n=ix.max()+1
    c=connected_components(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(n,n)))[1][g[:,0]];c=np.unique(c,return_inverse=True)[1];N=c.max()+1
    e=np.max([np.linalg.norm(V[f[:,i]]-V[f[:,i-1]],axis=1) for i in range(3)],0);k=np.clip(np.ceil(e/.012).astype(int),1,10);T=[];C=[];W=[]
    for q in np.unique(k):
        w=k==q;a=(np.stack(np.meshgrid(*[np.arange(q+1)]*2),-1).reshape(-1,2))/q;a=a[a.sum(1)<=1+1e-9];a=np.c_[a,1-a.sum(1)];T.append(np.repeat(f[w],len(a),0));W.append(np.tile(a,(w.sum(),1)));C.append(np.repeat(c[w],len(a)))
    T,W,C=np.concatenate(T),np.concatenate(W),np.concatenate(C);o={}
    lo=np.full((N,3),9.);hi=-lo;np.minimum.at(lo,c,V[f].min(1));np.maximum.at(hi,c,V[f].max(1))
    for arm in arms:
        if arm not in K.armours(m):continue
        x=[y for y in K.simulate(sim,m,arm) if y[1] is not None]
        for y in x[:1]+x[4:8:3]+x[13:14]:
            P=K.posed(b,y[2]);S=np.einsum('ij,ijk->ik',W,P[T]);_,i=np.unique(np.c_[np.floor(S/.004).astype(int),C],axis=0,return_index=True);S,D=S[i],C[i];d,j=cKDTree(S).query(S,k=24,distance_upper_bound=.010);z=np.isfinite(d);a=np.repeat(D,24).reshape(-1,24)[z];q=D[j[z]]
            L=connected_components(coo_matrix((np.ones(len(a)),(a,q)),shape=(N,N)))[1];main=np.bincount(L[D]).argmax();r=L[D]==main
            if r.all():continue
            dd=cKDTree(S[r]).query(S[~r])[0]
            for u in np.unique(L[D[~r]]):
                h=L[D[~r]]==u;t=dd[h].min()
                for w in np.unique(D[~r][h]):
                    if t>o.get(int(w),(0,))[0]:o[int(w)]=(float(t),arm,y[0],y[1])
    return [(lo[w],hi[w],int((c==w).sum()))+v for w,v in o.items()]
def go(a):
    d,m=a
    try:
        b=K.rider(m,None);r=[x for x in gaps(f'{d}/{m}.zst',m,b) if x[3]>FAR]
        if not r:return m,[]
        n=gaps(None,m,b);return m,[x for x in r if x[3]>max([y[3] for y in n if np.abs(y[0]-x[0]).max()<.03 and np.abs(y[1]-x[1]).max()<.03] or [0])+.008]
    except Exception:
        import traceback;return m,traceback.format_exc()[-400:]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for m,o in p.imap(go,[(sys.argv[1],m) for m in sys.argv[2:]]):
            if isinstance(o,str):print(m,o);continue
            for x in sorted(o,key=lambda x:-x[3]):print(m,x[0].round(2).tolist(),x[1].round(2).tolist(),'faces',x[2],'gap %.3f'%x[3],*x[4:],flush=True)
