"""The very last step of an outfit whose skirt is laid round the legs: what lies on top on the normal outfit lies on top here too. Pressed together behind the hip and bent over the thigh, a sash and
the tunic under it, or a belt and its discs, came through each other in patches, because their meshes differ.
1. Studs, buckles and discs sit on what they are sewn to, at least as far outside it as on the normal outfit.
2. Faces about the hip that nobody sees on the normal outfit, because cloth or leather lies on them all over, go where that cover is still there: then they cannot come through it.
python3 order.py DIR CD_...   works on DIR/CD_xxx.zst in place"""
import sys
import numpy as np
from scipy.spatial import cKDTree
from wrap import upper,ARM
g3=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3]);g3=g3*.94+.02
def nrm(P,f):
    c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);return c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-12)
def cloud(P,f,step=.004):
    """points all over the faces, some 4 mm apart, with the face each belongs to"""
    a=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)/2;k=np.clip(np.ceil(a/step**2),1,400).astype(int);i=np.repeat(np.arange(len(f)),k);r=np.random.default_rng(1);u=r.random((len(i),2));x=u.sum(1)>1;u[x]=1-u[x]
    p=P[f[i]];return p[:,0]+(p[:,1]-p[:,0])*u[:,:1]+(p[:,2]-p[:,0])*u[:,1:],i
def layers(P,want,N,id_,Sp,Sn,Sid,reach,side=.006,who=False):
    """for points P (normals N, of piece id_): how far outside them the farthest other piece lies (first result) and how far inside the nearest one, both nan if there is none. want: only that piece; who: which piece the nearest outer one is"""
    K=cKDTree(Sp);out=np.full(len(P),np.inf);inn=-out;w_=np.full(len(P),-1)
    for a in range(0,len(P),4000):
        L=K.query_ball_point(P[a:a+4000],np.hypot(reach,side));k=np.fromiter(map(len,L),int,len(L))
        if not k.sum():continue
        l=np.concatenate([x for x in L if x]).astype(int);i=np.repeat(np.arange(a,a+len(L)),k);z=(Sid[l]!=id_[i] if want is None else Sid[l]==want[i])&((Sn[l]*N[i]).sum(1)>.3);l,i=l[z],i[z]
        d=Sp[l]-P[i];t=(d*N[i]).sum(1);z=((d-t[:,None]*N[i])**2).sum(1)<side*side;l,i,t=l[z],i[z],t[z];o=t>=.0002;np.minimum.at(out,i[o],t[o]);np.maximum.at(inn,i[~o],t[~o])
        if who:z=o&(t==out[i]);w_[i[z]]=l[z]
    out[np.isinf(out)]=np.nan;inn[np.isinf(inn)]=np.nan
    return (out,np.where(w_>=0,Sid[w_],-1)) if who else (out,inn)
def order(m,path,y0=.80,y1=1.17,say=True,reach=.02,skip=(),skin=False):
    from rideredit import Edit
    A,E=Edit(m),Edit(m,path);c=h=0
    names=[n for n in A.sh if 'hadow' not in n and 'Gradation' not in n and 'Body' not in n];num={}
    for l in range(max(len(A.S[n][2]) for n in names)):
        D=[]
        for n in names:
            if l>=len(A.S[n][2]):continue
            P,Q=A.sh[n]['P0'],E.sh[n]['P0'];f,g=A.faces(n,l),E.faces(n,l);k=(f==g).all(1)&(P[f][:,:,1].min(1)<y1)&(P[f][:,:,1].max(1)>y0)&(np.abs(P[f][:,:,0]).max(1)<.36)&(upper(A,n)[f].max(1)<.5)&(np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)>1e-9)
            i=np.flatnonzero(k);pc=A.pieces(n)
            if len(i):D.append((n,i,f[i],np.array([num.setdefault((n,int(x)),len(num)) for x in pc[f[i][:,0]]])))
        if not D:continue
        back={v:k for k,v in num.items()};size={v:np.ptp(A.sh[n]['P0'][A.pieces(n)[:len(A.sh[n]['P0'])]==x],axis=0).max() for (n,x),v in num.items()}
        def world(e):   # what is drawn
            S=[(cloud(e.sh[n]['P0'],f[z]),nrm(e.sh[n]['P0'],f[z]),d[z]) for n,i,f,d in D for z in [e.kept(n,l)[i]] if z.any()];return np.concatenate([s[0][0] for s in S]),np.concatenate([s[1][s[0][1]] for s in S]),np.concatenate([s[2][s[0][1]] for s in S])
        S0,S1=world(A),world(E)
        if l==0:move={}
        for n,i,f,d in D:   # 1
            P,Q=A.sh[n]['P0'],E.sh[n]['P0']
            for x in np.unique(d):
                if size[x]>.13:continue
                if l>0:
                    if x in move:v=np.unique(f[d==x]);Q[v]+=move[x];E.sh[n]['P'][v]=Q[v];E.sh[n]['done'][v]=True
                    continue
                k=f[d==x];p,j=cloud(P,k,.003)
                w=np.full(len(p),x);N0=nrm(P,k)[j];o,b=layers(p,None,N0,w,*S0,.02);s=np.isfinite(b)&~np.isfinite(o)
                if s.sum()<8:continue
                b0=-np.median(b[s])
                # the same points on the rider version
                r=np.random.default_rng(1);A_=np.linalg.norm(np.cross(P[k[:,1]]-P[k[:,0]],P[k[:,2]]-P[k[:,0]]),axis=1)/2;t=np.clip(np.ceil(A_/.003**2),1,400).astype(int);z=np.repeat(np.arange(len(k)),t);uu=r.random((len(z),2));y=uu.sum(1)>1;uu[y]=1-uu[y];q=Q[k[z]];q=q[:,0]+(q[:,1]-q[:,0])*uu[:,:1]+(q[:,2]-q[:,0])*uu[:,1:];N1=nrm(Q,k)[z]
                o,b1=layers(q[s],None,N1[s],w[s],*S1,.03);off=np.where(np.isfinite(o),-o,np.where(np.isfinite(b1),-b1,np.nan));off=off[np.isfinite(off)]
                if len(off)<5:continue
                o,b1=layers(p[s],None,N0[s],w[s],*S0,.03);was=np.where(np.isfinite(o),-o,np.where(np.isfinite(b1),-b1,np.nan));was=was[np.isfinite(was)]   # by the same measure: beads touch each other, and links go through each other
                need=min(b0,.004,np.percentile(was,15) if len(was)>4 else 9)-np.percentile(off,15)
                if need>.0005:
                    e_=N1[s].mean(0);e_/=max(np.linalg.norm(e_),1e-9);dv=e_*min(need,.03);move[x]=dv;kk=np.unique(k);Q[kk]+=dv;E.sh[n]['P'][kk]=Q[kk];E.sh[n]['done'][kk]=True;c+=1
        bd=[]   # the skin under cloth: goes like it, covers nothing
        for n in [x for x in A.sh if 'Body' in x and 'hadow' not in x and l<len(A.S[x][2])]:
            P=A.sh[n]['P0'];f,g=A.faces(n,l),E.faces(n,l);i=np.flatnonzero((f==g).all(1)&(P[f][:,:,1].min(1)<y1+.15)&(P[f][:,:,1].max(1)>y0)&(np.abs(P[f][:,:,0]).max(1)<.36)&(A.on(n,ARM)[f].max(1)<.1))
            if len(i):num.setdefault((n,0),len(num));bd.append((n,i,f[i],np.full(len(i),num[n,0])))
        if skin:size.update({num[n,0]:9. for n,*_ in bd})   # the skin at the waist is pressed under the cloth like a shirt, not cut out: black holes showed over a belt
        back={v:k for k,v in num.items()}
        S1=world(E)
        for n,i,f,d in D+bd:   # 2
            if n in skip:continue
            P,Q=A.sh[n]['P0'],E.sh[n]['P0'];N0,N1=nrm(P,f),nrm(Q,f);kp=E.kept(n,l)[i]
            ok=np.ones(len(f),bool);C=np.full((len(g3),len(f)),-1);O=np.full((len(g3),len(f)),np.nan);up=~ok;nd=np.zeros(len(f))   # up: comes through somewhere, by how much
            for a in range(len(g3)):
                v=np.flatnonzero(ok&kp)
                if not len(v):break
                p=np.einsum('j,fjk->fk',g3[a],P[f[v]]);o,C[a,v]=layers(p,None,N0[v],d[v],*S0,reach,who=True);O[a,v]=o;ok[v]&=np.isfinite(o)
            for a in range(len(g3)):
                v=np.flatnonzero(ok&kp)
                if not len(v):break
                p=np.einsum('j,fjk->fk',g3[a],Q[f[v]]);o,b=layers(p,C[a,v],N1[v],d[v],*S1,reach);ok[v]&=np.isfinite(o)|(b>-.012);up[v]|=~np.isfinite(o)|(o<.0015)&(np.abs(o-O[a,v])>.0007);nd[v]=np.maximum(nd[v],np.where(np.isfinite(o),.0015-o,.0015-np.nan_to_num(b)))   # as close to it as on the normal outfit: nothing to do
            ok&=kp&up
            for t in np.unique(d[ok]):   # a tassel or a bead half under something: whole
                if size.get(t,9)<=.13 and (ok&(d==t)).sum()<.8*(kp&(d==t)).sum():ok[d==t]=False
            big=ok&(P[f][:,:,1].max(1)>.95)&np.array([size.get(t,0)>.3 for t in d])&(l==0)   # the shirt under a belt: pressed under it, not cut out; a slit showed above the belt
            if big.any():
                w=np.zeros(len(Q));dv=np.zeros_like(Q);k_=np.unique(Q.round(5),axis=0,return_inverse=True)[1].ravel()
                for a in range(3):np.maximum.at(w,f[big][:,a],np.clip(nd[big],0,.014));np.add.at(dv,f[big][:,a],N1[big])
                W_=np.zeros(k_.max()+1);np.maximum.at(W_,k_,w);D_=np.zeros((k_.max()+1,3));np.add.at(D_,k_,dv);D_/=np.maximum(np.linalg.norm(D_,axis=1,keepdims=True),1e-9);v=np.flatnonzero((W_[k_]>0)&(np.r_[A.pieces(n),np.full(len(Q)-len(A.pieces(n)),-1)]>=0));Q[v]-=D_[k_[v]]*W_[k_[v]][:,None];E.sh[n]['P'][v]=Q[v];E.sh[n]['done'][v]=True;c+=1
                if say:print(m,'pressed under what lies on it',n[len(m)+1:],int(big.sum()),'faces, most %.3f'%nd[big].max())
            ok&=~((P[f][:,:,1].max(1)>.95)&np.array([size.get(t,0)>.3 for t in d]))
            ok&=~((P[f][:,:,1].min(1)>1.03)&np.array([size.get(t,0)>.13 for t in d]))   # a belt behind a bow: up here nothing bends, and a hole in it shows the dress
            if ok.any():
                x=np.zeros(len(A.faces(n,l)),bool);x[i[ok]]=True;E.lose(n,l,x);h+=int(ok.sum())
                if l==0 and say:print(m,'under other cloth, gone',n[len(m)+1:],{back[t][1]:'%d of %d'%((d[ok]==t).sum(),(d==t).sum()) for t in np.unique(d[ok])})
    if say:print(m,'ornaments put back on top:',c,'covered faces gone, all levels:',h)
    if c or h:E.save(path)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.starmap(order,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
