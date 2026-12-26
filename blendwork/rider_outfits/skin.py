"""The outfit's own pattern on its riding trousers (owner, 2026-12-24: "some are too similar to others and too simple - design with the original outfit elements in mind").

skin(e, sel) looks at the skirt from outside, all round and from hem to hip, and notes for every place which part of the texture is seen there. The plain trousers
that ride.underlay makes then take their texture places from it: front of the skirt = front of the legs, hem = hem. Each part of the texture that hangs together (a
chart) has its own smooth map; where one part ends and another begins, or a panel (paint) lies, the faces are cut along the edge, so that borders and layers stay sharp."""
import numpy as np
from scipy.ndimage import binary_erosion,label,gaussian_filter,gaussian_filter1d,maximum_filter,distance_transform_edt
from scipy.sparse.csgraph import connected_components
import scipy.sparse as sp
NA,NV=60,96
class Skin:
    def __init__(s,e,sel,top=.94,skip=(),only=None,small=.13,vmap=None,amap=None,blur=1.8,close=True,mirror=0,least=.004,fold=True,paint=()):
        """skip: [(shape, pieces)] that are not on the trousers, only: the same, nothing else is; fold: the middle of the front, with its panel, runs down the front of each leg, and the middle of the back down its back; paint: panels laid on top, see panels(); least: share of the whole a part must have; mirror: both legs like this side (1 = the unit's left); blur: (up and down, round the leg) how far the edges between layers are evened out; small: pieces smaller than this are ornaments and stay out;
        vmap: (places along the trousers 0 hem..1 top, places along the skirt); amap: (angles on the trousers, angles on the skirt), 0 front..180 back"""
        if amap is None and fold:amap=([0,45,135,180],[45,0,180,135])   # on the trousers 45 is the front of the leg, 90 its outside and 135 its back
        s.vmap,s.amap,s.close=vmap,amap,close;s.hip=(2,3);s.paint=list(paint);mats={}
        for n,v in sel.items():mats[n.split('__')[-1]]=mats.get(n.split('__')[-1],0)+np.ptp(e.sh[n]['P0'][v],axis=0).prod()*len(v)
        s.mat=max(mats,key=mats.get);Q=[];N_=[];off=0
        for n,v in sel.items():
            if n.split('__')[-1]!=s.mat:continue
            q=e.sh[n];P=q['P0'];pc=e.pieces(n);ok=np.zeros(len(P),bool);ok[v]=True
            for a,k in skip:
                if n in e.named(a):ok&=~np.isin(pc,k)
            if only is not None:ok&=np.any([np.isin(pc,k) if n in e.named(a) else np.zeros(len(P),bool) for a,k in only],0)
            f=e.faces(n,0);f=f[ok[f].all(1)&(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])]
            if not len(f):continue
            ext=np.array([np.ptp(P[pc==i],axis=0).max() if (pc==i).any() else 0 for i in range(pc.max()+1)]);f=f[ext[pc[f[:,0]]]>small]
            c=connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(P),)*2))[1]
            Q.append((P[f],q['uv'][f],c[f[:,0]]+off));N_+=[(i+off,n,pc[f[c[f[:,0]]==i][0,0]]) for i in np.unique(c[f[:,0]])];off+=c.max()+1
        s.of={int(i):(n,int(p)) for i,n,p in N_};T=np.concatenate([a for a,_,_ in Q]);UV=np.concatenate([b for _,b,_ in Q]);C=np.concatenate([c for *_,c in Q]);u_,C=np.unique(C,return_inverse=True);s.of={i:s.of[int(x)] for i,x in enumerate(u_)}
        yb=np.arange(T[...,1].min(),top+.03,.03);z=[np.nan]*len(yb);Z=T.mean(1)
        for i,a in enumerate(yb):
            k=np.abs(Z[:,1]-a)<.05
            if k.sum()>8:z[i]=(np.percentile(Z[k,2],2)+np.percentile(Z[k,2],98))/2
        z=np.array(z);g=~np.isnan(z);z=gaussian_filter1d(np.interp(yb,yb[g],z[g]),2,mode='nearest')
        S=[];n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.max([np.linalg.norm(T[:,i]-T[:,(i+1)%3],axis=1) for i in range(3)],0);m=np.clip((l/.006).astype(int)+1,2,40)
        for k in np.unique(m):
            b=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;b=b[b.sum(1)<1];b=np.c_[b,1-b.sum(1)];w=np.flatnonzero(m==k)
            S.append((np.einsum('ij,fjk->fik',b,T[w]).reshape(-1,3),np.einsum('ij,fjk->fik',b,UV[w]).reshape(-1,2),np.repeat(C[w],len(b)),np.repeat(n_[w],len(b),0)))
        s.uvT,s.uvC=UV,C;s.near={}
        p,uv,c,n=[np.concatenate([x[i] for x in S]) for i in range(4)];dz=p[:,2]-np.interp(p[:,1],yb,z);k=(p[:,1]<top)&((n[:,0]*p[:,0]+n[:,2]*dz)>0);p,uv,c,dz=p[k],uv[k],c[k],dz[k]
        a=np.degrees(np.arctan2(np.abs(p[:,0]),dz));r=np.hypot(p[:,0],dz);s.F={}
        for sd in(1,-1):
            k=p[:,0]*sd>=0
            if k.sum()<200:continue
            A,Y,R,V_,K=a[k],p[k,1],r[k],uv[k],c[k];ia=np.clip((A/180*NA).astype(int),0,NA-1)
            h=np.array([np.percentile(Y[ia==i],.2) if (ia==i).sum()>20 else np.nan for i in range(NA)]);lo=np.nanpercentile(h,20);h=np.where((h>lo+.25*(top-lo)),np.nan,h);g=~np.isnan(h);h=gaussian_filter1d(np.interp(np.arange(NA),np.flatnonzero(g),h[g]),2,mode='nearest')
            v=(Y-np.interp(A/180*NA-.5,np.arange(NA),h))/(top-np.interp(A/180*NA-.5,np.arange(NA),h));iv=(v*NV).astype(int);g=(iv>=0)&(iv<NV);A,R,V_,K,v,ia,iv=[x[g] for x in(A,R,V_,K,v,ia,iv)]
            if s.close:   # slits count for nothing: the cloth on both sides of them meets
                O=np.zeros((NV,NA));O[iv,ia]=1;O=np.where(maximum_filter(O,(3,3))>0,1.,.02);O=gaussian_filter1d(O,3,axis=0,mode='nearest');U=np.c_[np.zeros(NV),np.cumsum(O,1)];U/=U[:,-1:];x=A/180*NA;A=180*(U[iv,ia]+(U[iv,ia+1]-U[iv,ia])*(x-ia));ia=np.clip((A/180*NA).astype(int),0,NA-1)
            cell=iv*NA+ia;M=np.zeros(NA*NV);np.maximum.at(M,cell,R);vis=R>M[cell]-.006;L=np.full(NA*NV,-1);o=np.argsort(R);L[cell[o]]=K[o];L=L.reshape(NV,NA)
            cnt=np.bincount(L[L>=0]);keep=np.flatnonzero(cnt>=NA*NV*least);L[~np.isin(L,keep)]=-1;i=distance_transform_edt(L<0,return_distances=False,return_indices=True);L=L[tuple(i)]
            for q in keep:   # scraps go to what lies round them
                g,m=label(L==q);z=np.bincount(g.ravel());L[np.isin(g,np.flatnonzero(z<NA*NV*.006))]=-1
            if (L>=0).any():i=distance_transform_edt(L<0,return_distances=False,return_indices=True);L=L[tuple(i)]
            sc=np.stack([gaussian_filter((L==q).astype(float),blur if isinstance(blur,tuple) else (blur,blur),mode='nearest') for q in keep]);G=[]
            gv,ga=np.meshgrid((np.arange(NV)+.5)/NV,(np.arange(NA)+.5)/NA,indexing='ij')
            for q in keep:
                w=(K==q)&vis
                if w.sum()<30:w=K==q
                X=lambda v,a:np.stack([np.ones_like(v),v,a,v*a],-1);b=np.linalg.lstsq(X(v[w],A[w]/180),V_[w],rcond=None)[0];res=V_[w]-X(v[w],A[w]/180)@b;N=np.bincount(cell[w],minlength=NA*NV).reshape(NV,NA).astype(float);E=[np.bincount(cell[w],res[:,i],NA*NV).reshape(NV,NA) for i in(0,1)]
                m_=np.where(N>0,1.,0);E=[x/np.maximum(N,1) for x in E];num=[0,0];den=0
                for sg,wt in((.8,1.),(2.,1e-3),(6,1e-6),(20,1e-9)):
                    den=den+wt*gaussian_filter(m_,sg,mode='nearest');num=[n_+wt*gaussian_filter(x*m_,sg,mode='nearest') for n_,x in zip(num,E)]
                G.append(X(gv,ga)@b+np.stack([n_/np.maximum(den,1e-30) for n_ in num],-1))
            s.F[sd]=(sc,np.stack(G),L,keep)
        if mirror:s.F[-mirror]=s.F[mirror]
        for sd in(1,-1):
            if sd not in s.F:s.F[sd]=s.F.get(-sd) or (np.zeros((1,NV,NA)),np.zeros((1,NV,NA,2)),np.zeros((NV,NA),int),np.array([0]))   # nothing seen at all: a panel (paint) has to cover it
    def inside(s,c,uv,R=512):
        """texture places of the chart c that lie beside what it covers go to the nearest place on it"""
        if c not in s.near:
            from PIL import Image,ImageDraw
            im=Image.new('1',(R,R));d=ImageDraw.Draw(im)
            for t in s.uvT[s.uvC==c]:d.polygon([(x*R-.5,y*R-.5) for x,y in t],fill=1)
            m=binary_erosion(np.asarray(im),iterations=1);m=m if m.sum()>30 else np.asarray(im);s.near[c]=(m,distance_transform_edt(~m,return_distances=False,return_indices=True))
        m,i=s.near[c];y,x=np.clip((uv[:,1]*R).astype(int),0,R-1),np.clip((uv[:,0]*R).astype(int),0,R-1);o=~m[y,x];r=uv.copy();r[o]=np.stack([(i[1][y[o],x[o]]+.5)/R,(i[0][y[o],x[o]]+.5)/R],1);return r
    def place(s,v,a):
        """trousers (0 hem..1 top, 0 front..180 back) -> cells"""
        v0=v
        if s.vmap:v=np.interp(v,*s.vmap)
        if s.amap:h=np.clip((v0-s.hip[0])/(s.hip[1]-s.hip[0]),0,1);a=np.interp(a,*s.amap)*(1-h)+a*h   # above the crotch the seat goes round the body like the skirt
        return np.clip(v*NV-.5,0,NV-1.001),np.clip(a/180*NA-.5,0,NA-1.001)
    def panels(s,sd):
        """panels with straight edges, cut out of the outfit's own texture: (leg 1, -1 or 0 both, corners of a convex shape [(angle 0..180: 45 front, 90 outside, 135 back; height 0..1)],
        its picture: the rectangle x0 y0 x1 y1 of the texture, or the texture places of its top left, top right and bottom left corner). Later ones lie on top. On the right leg the picture is mirrored
        -> [(corners (height, angle), counterclockwise, function that gives the texture places)]"""
        r=[]
        for sd_,C,T in s.paint:
            if sd_ not in(0,sd):continue
            P=np.array(C,float);lo,hi=P.min(0),P.max(0);P=P.clip([0,0],[180,1]);T=((T[0],T[1]),(T[2],T[1]),(T[0],T[3])) if np.ndim(T[0])==0 else T;T=np.array(T,float);Q=P[:,::-1]*[.75,.0045]
            if sum(Q[k][0]*Q[(k+1)%len(Q)][1]-Q[(k+1)%len(Q)][0]*Q[k][1] for k in range(len(Q)))<0:P=P[::-1]
            r.append((P[:,::-1],lambda v,a,T=T,lo=lo,hi=hi:T[0]+((a-lo[0])/(hi[0]-lo[0]))[:,None]*(T[1]-T[0])+((hi[1]-v)/(hi[1]-lo[1]))[:,None]*(T[2]-T[0])))
        return r
    def at(s,sd,v,a):
        """(scores of the charts, their texture places) there"""
        sc,G,_,_=s.F[sd];y,x=s.place(np.asarray(v,float),np.asarray(a,float));i,j=y.astype(int),x.astype(int);p,q=(y-i)[None],(x-j)[None]
        f=lambda M,p,q:M[:,i,j]*(1-p)*(1-q)+M[:,i+1,j]*p*(1-q)+M[:,i,j+1]*(1-p)*q+M[:,i+1,j+1]*p*q
        return f(sc,p,q),f(G,p[...,None],q[...,None])
def split(poly,p,q):
    """a convex polygon [(height, angle, {point: share})] on both sides of the line p -> q: (left, right)"""
    d=[(q[0]-p[0])*(x[1]-p[1])-(q[1]-p[1])*(x[0]-p[0]) for x in poly];e=1e-7;L,R=[],[]
    for k,x in enumerate(poly):
        y=poly[(k+1)%len(poly)];a,b=d[k],d[(k+1)%len(poly)]
        if a>=-e:L.append(x)
        if a<=e:R.append(x)
        if (a>e and b<-e) or (a<-e and b>e):
            t=a/(a-b);w={i:c*(1-t) for i,c in x[2].items()}
            for i,c in y[2].items():w[i]=w.get(i,0)+c*t
            z=(x[0]+(y[0]-x[0])*t,x[1]+(y[1]-x[1])*t,w);L.append(z);R.append(z)
    ok=lambda P:len(P)>2 and max(d_ for d_ in map(abs,[d[k] for k in range(len(poly))]))>0
    ar=lambda P:abs(sum(P[k][0]*P[(k+1)%len(P)][1]-P[(k+1)%len(P)][0]*P[k][1] for k in range(len(P))))>1e-6 if len(P)>2 else False
    return (L if ar(L) else None),(R if ar(R) else None)
def mesh(skin,sd,v,a,F):
    """grid points (v, a) of one leg and its faces F -> ((points as grid points (n, m) and their shares (n, m)), their chart, their uv, faces): faces are cut where another chart or a panel begins"""
    v,a=np.asarray(v,float),np.asarray(a,float);pan=skin.panels(sd);nb=len(skin.F[sd][3]);out=[]
    whole=max([k for k,(C,_) in enumerate(pan) if len(C)==4 and C[:,0].min()<=0 and C[:,0].max()>=1 and C[:,1].min()<=0 and C[:,1].max()>=180],default=-1)
    g=lambda i:(v[i],a[i],{int(i):1.})
    if whole>=0:out=[(nb+whole,[g(i) for i in f]) for f in F]   # nothing below it is seen
    else:
        sc,G=skin.at(sd,v,a);lab=sc.argmax(0)
        def mid(i,j,c,d):
            x,y=sc[c,i]-sc[d,i],sc[c,j]-sc[d,j];t=float(np.clip(x/(x-y),.02,.98)) if x-y!=0 else .5;return v[i]+(v[j]-v[i])*t,a[i]+(a[j]-a[i])*t,{int(i):1-t,int(j):t}
        for f in F:
            c=lab[f];u=np.unique(c)
            if len(u)==1:out.append((c[0],[g(i) for i in f]));continue
            if len(u)==3:   # three parts meet: the weakest of them gives way
                w=min(u,key=lambda q:sc[q,f].sum());k0=next(k for k in range(3) if c[k]==w);r=[q for q in u if q!=w];c=c.copy();c[k0]=r[int(np.argmax([sc[q,f[k0]] for q in r]))]
            o=next(k for k in range(3) if (c==c[k]).sum()==1);i,j,k=f[o],f[(o+1)%3],f[(o+2)%3];p,q=c[o],c[(o+1)%3];x,y=mid(*sorted((i,j)),p,q) if i<j else mid(j,i,p,q),mid(i,k,p,q) if i<k else mid(k,i,p,q)
            out.append((p,[g(i),x,y]));out.append((q,[x,g(j),g(k),y]))
    for z,(C,_) in enumerate(pan):
        if z<=whole:continue
        new=[];lo,hi=C.min(0),C.max(0)
        for c,P in out:
            q=[x[:2] for x in P];m0,m1=min(x[0] for x in q),max(x[0] for x in q);n0,n1=min(x[1] for x in q),max(x[1] for x in q)
            if m1<=lo[0]+1e-6 or m0>=hi[0]-1e-6 or n1<=lo[1]+1e-6 or n0>=hi[1]-1e-6:new.append((c,P));continue
            rest=P;off=[]
            for k in range(len(C)):
                L,R=split(rest,C[k],C[(k+1)%len(C)])
                if R:off.append((c,R))
                rest=L
                if not L:break
            if rest:new+=off;new.append((nb+z,rest))
            else:new.append((c,P))
        out=new
    # where a corner of one piece lies on the edge of its neighbour the neighbour gets it too: else the seam opens when the leg bends
    at_={(round(x[0],5),round(x[1],3)):x for _,P in out for x in P};K=np.array(list(at_));A=list(at_.values());E=np.array([[(P[k][0],P[k][1]*.006),(P[(k+1)%len(P)][0],P[(k+1)%len(P)][1]*.006)] for _,P in out for k in range(len(P))]);K=K*[1,.006];n_=0;full=[]
    for c,P in out:
        Q=[]
        for x in P:
            p,q=E[n_];n_+=1;d=q-p;l=np.hypot(*d);Q.append(x)
            if l>1e-6:t=(K-p)@d/l;h=np.flatnonzero((np.abs((K[:,0]-p[0])*d[1]-(K[:,1]-p[1])*d[0])/l<2e-5)&(t>1e-4)&(t<l-1e-4));Q+=[A[i] for i in h[np.argsort(t[h])]]
        full.append((c,Q))
    out=full;pts={};faces=[]
    for c,P in out:
        k=[pts.setdefault((round(x[0],5),round(x[1],3),int(c)),(len(pts),x)) for x in P];k=[x[0] for x in k]
        xy={i:(x[0],x[1]*.006) for i,x in zip(k,P)};k=[i for n,i in enumerate(k) if i!=k[n-1]]
        while len(k)>2:   # the smallest real corner goes first
            B=[abs((xy[k[n]][0]-xy[k[n-1]][0])*(xy[k[(n+1)%len(k)]][1]-xy[k[n-1]][1])-(xy[k[n]][1]-xy[k[n-1]][1])*(xy[k[(n+1)%len(k)]][0]-xy[k[n-1]][0])) for n in range(len(k))];r=[n for n in range(len(k)) if B[n]>1e-7]
            if not r:break
            n=min(r,key=lambda n:B[n]);t=(k[n-1],k[n],k[(n+1)%len(k)]);k.pop(n)
            if len(set(t))==3:faces.append(t)
    m=max(len(x[2]) for _,x in pts.values());m=max(m,2);I=np.zeros((len(pts),m),int);W=np.zeros((len(pts),m));c=np.zeros(len(pts),int);pv=np.zeros((len(pts),2))
    for (_,_,c_),(n,x) in pts.items():
        c[n]=c_;pv[n]=x[:2]
        for k,(i,w) in enumerate(x[2].items()):I[n,k]=i;W[n,k]=w
        I[n,len(x[2]):]=I[n,0]
    uv=np.zeros((len(pts),2))
    for q in np.unique(c):
        k=c==q
        uv[k]=skin.inside(skin.F[sd][3][q],(G[q][I[k]]*W[k][...,None]).sum(1)) if q<nb else pan[q-nb][1](pv[k,0],pv[k,1])
    return (I,W),c,uv,np.array(faces)
