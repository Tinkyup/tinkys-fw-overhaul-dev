"""No coarse cloth (owner, 2026-12-28: "NO LOW POLY CLOTHS ARE ALLOWED"): refine(buf,f,A,start,names,l) divides, in the vertex list of one shape at one detail level, every edge of cloth and legs that is
longer than STEP and curved or bending. New points lie on the round surface that the two ends' normals describe (Phong tessellation); picture place, colour and joints are the mean of the ends, and the
shares of the cloth joints are then evened out along the mesh, so that a skirt or cape bends in a curve and not from board to board."""
import re
import numpy as np
from rideredit import unpack
STEP=(.016,.028)
CAPE=re.compile('__M[a-z]?_|Cape|Mant');CLOTH=re.compile('Cloth|Cape|Mant|Skirt|Mafl|Sash|Belt|Ribbon');LEG=re.compile('Hip|Leg|Knee|Spine1');ARM=re.compile('Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Head|Neck|Foot|Toe')
def _seams(P,N,f,own):
    """the points of the outfit's own mesh that lie on or under another panel (edge to edge, overlapping flaps and pleats, trimmings)"""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    f=f[(f<own).all(1)];r=np.zeros(len(P),bool)
    if not len(f):return r
    key,ix=np.unique(P[:own].round(5),axis=0,return_inverse=True);ix=ix.ravel();n=len(key);w=ix[f];E=np.concatenate([w[:,[0,1]],w[:,[1,2]]]);comp=connected_components(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)))[1]
    u=np.array([[i,j,6-i-j] for i in range(7) for j in range(7-i)])/6.;T=P[f];big=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);u1=np.array([[1,1,1]])/3.
    X=[];C=[];M=[];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])/np.maximum(big,1e-12)[:,None]
    for k,b in((big>8e-5,u),(big<=8e-5,u1)):X.append(np.einsum('ij,fjk->fik',b,T[k]).reshape(-1,3));C.append(np.repeat(comp[w[k,0]],len(b)));M.append(np.repeat(nn[k],len(b),0))
    X,C,M=map(np.concatenate,(X,C,M));v=np.unique(f);d,j=cKDTree(X).query(P[v],40,distance_upper_bound=.012);hit=np.isfinite(d);j=np.where(hit,j,0);dv=X[j]-P[v][:,None];h=np.abs((dv*N[v][:,None]).sum(2));lat=np.sqrt(np.maximum((dv**2).sum(2)-h*h,0));o=(M[j]*N[v][:,None]).sum(2);hit&=((C[j]!=comp[ix[v]][:,None])&(np.abs(o)>.5))|((h>.0012)&(lat<.0035)&(o>.5));r[v]=hit.any(1);a=np.zeros(n,bool);np.logical_or.at(a,ix,r[:own]);r[:own]=a[ix];return r
def refine(buf,f,A,start,pal,l,uread,upack,wpack,pack,limit=60000,rest=None,own=None):
    if l>1 or not len(f) or '_w0' not in A:return buf,f
    fld=lambda k:A[k][1]-start;n0=len(buf);P=buf[:,fld('_p0'):fld('_p0')+12].copy().view('<f4').astype(float).reshape(n0,3)
    from write import W_
    wf=A['_w0'][0];wn,wt=W_[wf];sz=np.dtype(wt).itemsize*wn;w=buf[:,fld('_w0'):fld('_w0')+sz].copy().view(wt).astype(float).reshape(n0,wn);w/=np.maximum(w.sum(1,keepdims=True),1e-9);nI=4 if A['_i0'][0]==0x30b else 2;I=buf[:,fld('_i0'):fld('_i0')+nI].astype(int)
    if wn!=nI:return buf,f
    nm=[str(x) for x in pal];used=np.unique(I[w>0]);J={b:i for i,b in enumerate(used)};D=np.zeros((n0,len(used)))
    for k in range(wn):
        z=w[:,k]>0;np.add.at(D,(np.flatnonzero(z),[J[b] for b in I[z,k]]),w[z,k])
    is_=lambda r:D[:,[bool(r.search(nm[b])) for b in used]].sum(1)
    N=unpack(np.ascontiguousarray(buf[:,fld('_n0'):fld('_n0')+4]))[0];T,s=unpack(np.ascontiguousarray(buf[:,fld('_t0'):fld('_t0')+4]));fu=A['_u0'][0];ul=upack(fu,np.zeros((1,2))).shape[1];uv=uread(fu,buf[:,fld('_u0'):fld('_u0')+8]);cloth=is_(CLOTH);cloth=cloth-2*is_(CAPE);soft=np.clip(cloth+is_(LEG),0,1)-is_(ARM)   # a cape hangs on a grid of joints: it keeps the game's own mesh and shares, which fold it cleanly
    col=buf[:,fld('_c0'):fld('_c0')+4].astype(float)
    src=np.arange(n0);step=STEP[l];mob=soft>.5
    hip_=[J[b] for b in used if nm[b].endswith('C_Hip')]
    if hip_:mob=mob&(D[:,hip_[0]]<.999)   # what hangs on the hip alone is a sheath, a plate, a belt: it keeps the game's own shape
    seam=_seams(P,N,f,n0 if own is None else own)
    for turn in range(3):
        key,ix=np.unique(P.round(5),axis=0,return_inverse=True);ix=ix.ravel();M=np.zeros((len(key),3));np.add.at(M,ix,N);one=np.bincount(ix);
        E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);a,b=ix[E[:,0]],ix[E[:,1]];lo,hi=np.minimum(a,b),np.maximum(a,b);code=lo*len(key)+hi;L=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
        bend=(np.abs(D[E[:,0]]-D[E[:,1]]).sum(1)>.06)|((N[E[:,0]]*N[E[:,1]]).sum(1)<.995)
        few=((D[E[:,0]]>.004)|(D[E[:,1]]>.004)).sum(1)<=wn   # a point between needs all the joints of both ends: with some left out it jumped off the cloth in dashes and steps (capes on a grid of joints)
        want=(L>step)&bend&mob[E[:,0]]&mob[E[:,1]]&few;cut=np.unique(code[want])
        if not len(cut):break
        c=np.isin(code,cut);m=len(f);e01,e12,e20=c[:m],c[m:2*m],c[2*m:]
        half=E[c];h=np.sort(half,1);u,inv=np.unique(h,axis=0,return_inverse=True);inv=inv.ravel()
        if len(P)+len(u)>limit:break
        id_=np.full(3*m,-1);id_[np.flatnonzero(c)]=len(P)+inv;q=id_.reshape(3,m)
        i,j=u[:,0],u[:,1];mid=(P[i]+P[j])/2;nn=M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9);ni,nj=nn[ix[i]],nn[ix[j]];back=lambda x,p,n_:x-((x-p)*n_).sum(1,keepdims=True)*n_
        d=.75*((back(mid,P[i],ni)+back(mid,P[j],nj))/2-mid);ok=((ni*nj).sum(1)>.35)[:,None];ln=np.linalg.norm(P[i]-P[j],axis=1,keepdims=True);d=np.where(ok,d*np.minimum(1,.12*ln/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9)),0)
        sm=seam[i]&seam[j];d[sm]=0;seam=np.r_[seam,sm]
        P=np.r_[P,mid+d];x=N[i]+N[j];x=np.where(np.linalg.norm(x,axis=1,keepdims=True)<.2,N[i],x);N=np.r_[N,x/np.linalg.norm(x,axis=1,keepdims=True)];x=T[i]+T[j];x=np.where(np.linalg.norm(x,axis=1,keepdims=True)<.2,T[i],x);T=np.r_[T,x/np.linalg.norm(x,axis=1,keepdims=True)];s=np.r_[s,s[i]]
        uv=np.r_[uv,(uv[i]+uv[j])/2];D=np.r_[D,(D[i]+D[j])/2];col=np.r_[col,(col[i]+col[j])/2];mob=np.r_[mob,mob[i]&mob[j]];cloth=np.r_[cloth,(cloth[i]+cloth[j])/2];src=np.r_[src,src[i]]
        A0,B0,C0=f.T;p,r,t=q;out=[]
        for k in range(8):
            g=(e01*1+e12*2+e20*4)==k
            if not g.any():continue
            a,b,c_,p_,r_,t_=A0[g],B0[g],C0[g],p[g],r[g],t[g]
            out+={0:[(a,b,c_)],1:[(a,p_,c_),(p_,b,c_)],2:[(b,r_,a),(r_,c_,a)],4:[(c_,t_,b),(t_,a,b)],3:[(a,p_,r_),(p_,b,r_),(a,r_,c_)],6:[(b,r_,t_),(r_,c_,t_),(b,t_,a)],5:[(c_,t_,p_),(t_,a,p_),(c_,p_,b)],7:[(a,p_,t_),(p_,b,r_),(t_,r_,c_),(p_,r_,t_)]}[k]
        f=np.concatenate([np.stack(x,1) for x in out])
    if len(P)==n0:return buf,f
    key,ix=np.unique(P.round(5),axis=0,return_inverse=True);ix=ix.ravel();K=len(key);E=np.unique(np.sort(np.concatenate([ix[f[:,[0,1]]],ix[f[:,[1,2]]],ix[f[:,[2,0]]]]),1),axis=0);E=E[E[:,0]!=E[:,1]];S=np.zeros((K,D.shape[1]));np.add.at(S,ix,D);S/=np.bincount(ix)[:,None];cl=np.zeros(K);np.maximum.at(cl,ix,cloth);cl=np.clip((cl-.35)/.3,0,1)[:,None]*.5
    if seam.any():   # where two panels lie on one another, both keep the game's own shares: evened out each by itself the seam opened over the thigh (CD_027y)
        from scipy.spatial import cKDTree
        cl=cl*np.clip(cKDTree(P[seam]).query(key)[0]/.02,0,1)[:,None]
    for r in range(4 if l==0 else 2):
        X=np.zeros_like(S);n=np.zeros(K)
        for a,b in((0,1),(1,0)):np.add.at(X,E[:,a],S[E[:,b]]);np.add.at(n,E[:,a],1)
        S=np.where(n[:,None]>0,S*(1-cl)+X/np.maximum(n,1)[:,None]*cl,S)
    # cloth and its lining, a few millimetres apart, go together: evened out each by itself they cut through one another in dashes and steps
    from scipy.spatial import cKDTree
    Mn=np.zeros((K,3));np.add.at(Mn,ix,N);Mn/=np.maximum(np.linalg.norm(Mn,axis=1,keepdims=True),1e-9);z=np.flatnonzero(cl[:,0]>0)
    if len(z)>20:
        d_,j_=cKDTree(key[z]).query(key[z],16,distance_upper_bound=.009);hit=np.isfinite(d_);jj=np.where(hit,j_,0);opp=hit&((Mn[z][:,None]*Mn[z][jj]).sum(2)<-.5);g_=np.where(opp,1/(np.where(hit,d_,1)+.002)**2,0);tot=g_.sum(1)
        for r in range(3):
            Z=S[z];Y=np.zeros_like(Z)
            for k in range(16):Y+=Z[jj[:,k]]*g_[:,k][:,None]
            S[z]=np.where(tot[:,None]>0,.5*Z+.5*Y/np.maximum(tot,1e-9)[:,None],Z)
    S0=np.zeros_like(S);np.add.at(S0,ix,D);S0/=np.bincount(ix)[:,None];cov=np.sort(S,1)[:,::-1][:,:wn].sum(1);m_=np.clip((cov-.90)/.08,0,1)[:,None];S=S*m_+S0*(1-m_)   # evened out only where the vertex can hold the joints
    D=np.where(cl[ix]>0,S[ix],D);o=np.argsort(-D,1);w=np.take_along_axis(D,o,1);soft_=(cl[ix]>0).ravel()
    if w.shape[1]>wn:w[:,:wn]=np.where(soft_[:,None],np.maximum(w[:,:wn]-w[:,wn:wn+1],0),w[:,:wn])   # less the first joint left out: no jump where the choice of joints changes
    o,w=o[:,:wn],w[:,:wn]
    if w.shape[1]<wn:w=np.pad(w,((0,0),(0,wn-w.shape[1])));o=np.pad(o,((0,0),(0,wn-o.shape[1])))
    w=np.where(w<.004,0,w);w/=w.sum(1,keepdims=True);I=np.where(w>0,used[o],0);R=buf[src].copy()
    def put(k,a):R[:,fld(k):fld(k)+a.shape[1]]=a
    put('_p0',P.astype('<f4').view('u1').reshape(len(P),-1));put('_u0',upack(fu,uv));put('_n0',pack(N,np.ones(len(P))).view('u1').reshape(-1,4));put('_t0',pack(T,s).view('u1').reshape(-1,4));put('_c0',np.round(col).astype('u1'));put('_w0',wpack(wf,w));put('_i0',I[:,:nI].astype('u1'))
    keep=np.arange(n0);R[keep[~(cl[ix[keep],0]>0)]]=buf[keep[~(cl[ix[keep],0]>0)]]   # the old points stay as they were, bit for bit, where nothing was evened out
    return R,f
