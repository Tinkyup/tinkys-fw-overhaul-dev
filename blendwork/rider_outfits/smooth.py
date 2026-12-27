"""The cloth over the hips, in the saddle: laid round the legs it started under the belt with a ridge, and creased where the thigh comes forward. In the riding pose the cloth between the waist and the middle of the thigh
is drawn smooth (its picture and its edges stay), what lies on it moves with it, and the result is brought back to the standing pose.
python3 smooth.py DIR CD_...   works on DIR/CD_xxx.zst in place"""
import sys
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import tview
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def seat(m,path):
    """points of every shape in the saddle, and for each point the turn its joints give it there"""
    from contact import P,tune,armours
    b=tview.rider(m,path);a=next(x for x in ('CD_290','CD_276',*armours(m)) if x in armours(m));tview.TUNE_FOR=tune(a);R=[];sk=b.skin
    def skin(W):
        V=sk(W);T=[]
        for k in range(3):
            v=b.V;b.V=v+np.eye(3)[k]*1e-2
            try:T.append((sk(W)-V)*1e2)
            finally:b.V=v
        R.append(np.stack(T,2));return V
    b.skin=skin;V=tview.mounted(b,m,P,a,'IdleLoop',[.35],settle=60)[0][0];o,r=0,{}
    for n,p,uv,f,at in tview.X.B.bfres_shapes(bytes(b.d)):
        if 'hadow' not in n:r[n]=(V[o:o+len(p)].astype(float),R[-1][o:o+len(p)]);o+=len(p)
    return r
def smooth(m,path,low=.70,high=.99,hold=.02,into=.012,out=.035,only=None):
    from rideredit import Edit
    e=Edit(m,path);S=seat(m,path);D={};n_=0;most=0;T_=[];Y_=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Parts' in n or 'Gradation' in n:continue
        P=q['P'];X,R=S[n];pc=e.pieces(n);f=e.faces(n,0);f=f[e.kept(n,0)];f=f[(f<len(pc)).all(1)];arm=e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb');D[n]=np.zeros_like(X)
        for i in np.unique(pc[f[:,0]]):
            if only is not None and i not in only:continue
            g=f[pc[f[:,0]]==i];v=np.unique(g);p=P[v]
            if len(g)<60 or p[:,1].min()>.72 or p[:,1].max()<.90 or np.ptp(p[:,0])<.12:continue
            b_=(p[:,1]>low)&(p[:,1]<high)
            if not b_.any() or (arm[v][b_]>.3).any() or e.on(n,'Hip|Leg1|Skirt|Spine1|Sk_|Spine2')[v][b_].mean()<.6:continue
            key=np.unique(p.round(5),axis=0,return_inverse=True)[1].ravel();N=key.max()+1;c=np.bincount(key);x=np.stack([np.bincount(key,X[v][:,k])/c for k in range(3)],1);y=np.bincount(key,p[:,1])/c;h=key[np.searchsorted(v,g)];h=h[(h[:,0]!=h[:,1])&(h[:,1]!=h[:,2])&(h[:,0]!=h[:,2])]
            y=np.bincount(key,p[:,1])/c;w=sm(y,low,low+.10)*(1-sm(y,high-.06,high))*sm(np.abs(np.bincount(key,p[:,0])/c),.035,.10);I,J,C=[],[],[];pr=np.stack([np.bincount(key,p[:,k])/c for k in range(3)],1)
            for a,b_,o_ in((0,1,2),(1,2,0),(2,0,1)):   # cotangents of the cloth as it was cut, standing
                u,t=pr[h[:,a]]-pr[h[:,o_]],pr[h[:,b_]]-pr[h[:,o_]];z=np.clip((u*t).sum(1)/np.maximum(np.linalg.norm(np.cross(u,t),axis=1),1e-9),.05,5);I+=[h[:,a],h[:,b_]];J+=[h[:,b_],h[:,a]];C+=[z,z]
            W=coo_matrix((np.concatenate(C),(np.concatenate(I),np.concatenate(J))),(N,N)).tocsr();s=np.asarray(W.sum(1)).ravel();ed=np.sort(np.concatenate([h[:,[0,1]],h[:,[1,2]],h[:,[2,0]]]),1);uq,ct=np.unique(ed,axis=0,return_counts=True);rim=np.zeros(N,bool);rim[uq[ct==1].ravel()]=True
            L=diags(np.where(s>0,1.,0.))-diags(1/np.maximum(s,1e-9))@W;fr=np.where(rim,0,1.);L=diags(fr)@L;al=hold/np.maximum(w,1e-3)**2+np.where(rim,4.,0);al=np.minimum(al,1e4)
            A=(L.T@L+diags(al)).tocsc();z=np.stack([spsolve(A,al*x[:,k]) for k in range(3)],1);d=z-x
            nr=np.zeros((N,3));fn=np.cross(x[h[:,1]]-x[h[:,0]],x[h[:,2]]-x[h[:,0]])
            for k in range(3):np.add.at(nr,h[:,k],fn)
            nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-12);a=(d*nr).sum(1);d+=nr*(np.clip(a,-into,out)-a)[:,None];l=np.linalg.norm(d,axis=1,keepdims=True);d*=np.minimum(1,.05/np.maximum(l,1e-9))
            D[n][v]=d[key];Y_.append((n,v,X[v],nr[key]));n_+=int((l[:,0]>.002).sum());most=max(most,float(np.linalg.norm(d,axis=1).max()));T_.append(np.arange(len(v)));q.setdefault('own_',set()).add(int(i))
    if not Y_:return print(m,'nothing to smooth at the hips')
    for turn in range(3 if len(Y_)>1 else 0):   # a layer under another goes the same way as the one over it
        D0={n:x.copy() for n,x in D.items()}
        for a,(n,v,x,nr) in enumerate(Y_):
            best=np.full(len(v),9.);u=np.zeros((len(v),3))
            for b,(n2,v2,x2,_) in enumerate(Y_):
                if a==b:continue
                d,j=cKDTree(x2).query(x,6);w=np.exp(-(d/.02)**2)+1e-12;w/=w.sum(1,keepdims=True);y=(w[...,None]*x2[j]).sum(1);o=((y-x)*nr).sum(1);k=(o>.0005)&(d[:,0]<best);best[k]=d[k,0];u[k]=(w[...,None]*D0[n2][v2][j]).sum(1)[k]
            t=(1-sm(best,.03,.05))[:,None];D[n][v]=D0[n][v]*(1-t)+u*t
    K_=np.concatenate([y[2][t] for y,t in zip(Y_,T_)]);M_=np.concatenate([D[y[0]][y[1]][t] for y,t in zip(Y_,T_)]);T=cKDTree(K_)
    for n in D:   # what lies on it
        q=e.sh[n];X,R=S[n];pc=e.pieces(n);v=np.flatnonzero(~np.isin(np.r_[pc,np.full(len(X)-len(pc),-1)],list(q.get('own_',())))&(X[:,1]>K_[:,1].min()-.02)&(X[:,1]<K_[:,1].max()+.02))
        if not len(v):continue
        d,j=T.query(X[v],6);w=np.exp(-(d/.02)**2)+1e-12;w/=w.sum(1,keepdims=True);u=(w[...,None]*M_[j]).sum(1)*(1-sm(d[:,0],.02,.045))[:,None];D[n][v]=u
        for i in np.unique(pc[v[v<len(pc)]]):
            x=np.flatnonzero(pc==i)
            if np.ptp(q['P0'][x],axis=0).max()<.12:D[n][x]=D[n][x].mean(0)
    for n,d in D.items():
        q=e.sh[n];R=S[n][1];v=np.flatnonzero(np.linalg.norm(d,axis=1)>2e-4);q['done'][:]=False
        if len(v):q['P'][v]+=np.linalg.solve(R[v]+np.eye(3)*1e-6,d[v][...,None])[...,0];q['done'][v]=True
    print(m,'hips drawn smooth: %d points, most %.3f'%(n_,most));e.save(path)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.starmap(smooth,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
