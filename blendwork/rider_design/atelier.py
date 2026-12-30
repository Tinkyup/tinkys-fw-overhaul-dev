"""Pattern pieces for the designs: what most riding bottoms need, each drawn from the outfit's own fabrics and motifs. A recipe (designs/CD_xxx.py) chooses, places and adds what only that outfit has.

A(g) holds the garment. Painting on trousers: coordinates (direction round the leg, height); on panels: (metres across, height). Every deco is a function of the canvas, made by one of the methods below:
  pants(style, fabric, top, hem, decos)      the breeches; styles in STYLE
  flap(name, shape, at, fabric, ...)         tassets, aprons, hip panels with border lines, emblem and fringe
  knee(kind, fabric, ...), shin(...), cuff(...)   guards, greaves or wraps, bands round the leg
  shoes(donor, ids, dye)                     footwear of the game's own, repainted, for who goes barefoot"""
import os
from kit import *
import re
from kit import _join
from scipy.ndimage import maximum_filter1d,gaussian_filter1d,gaussian_filter
# donor, piece, how far down it reaches
STYLE={'M':dict(tight=('CD_005x',0,0.),regular=('CD_017y',0,.30),straight=('CD_030y',0,.23),gather=('CD_394a',1,.50),baggy=('CD_088y',0,.41),long=('CD_143',1,.16),wide=('CD_124',0,0.),short=('CD_108',1,.60)),'F':dict(tight=('CD_034',3,.22),regular=('CD_017y',0,.29),straight=('CD_030y',0,.23),gather=('CD_394a',1,.50),baggy=('CD_049y',1,.41))}
EASE=dict(tight=.010,regular=.018,straight=.022,gather=.030,baggy=.046,long=.040,wide=.05,short=.03)
LEFT={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45}
def dark(f,k=.40):return tuple(np.clip(np.array(f.col)*k+[4,2,6],0,255))
def DSH(m):n=[k for k in edit(m).sh if 'hadow' not in k and ('_Dress__Mat_Dress' in k or k==m+'__Mat_Dress')];return n[0]
def lum(a):return a[...,0]*.30+a[...,1]*.59+a[...,2]*.11
class OnHem:
    """a canvas in the coordinates of a new hem (metres along it from o0, metres above it) over one in places of the sheet: for borders drawn on a cape whose whole picture was moved (recut)"""
    def __init__(s,c,C,walk,o0,ln,sc):s.c,s.C,s.walk,s.o0,s.ln,s.sc,s.L=c,C,walk,o0,ln,sc,np.linalg.norm(np.diff(C,axis=0),axis=1).sum()
    def at(s,pts,closed=False):
        P=np.asarray(pts,float);P=np.r_[P,P[:1]] if closed else P;q=[]
        for a,b in zip(P[:-1],P[1:]):k=max(1,int(np.ceil(np.abs(b-a)[0]/.02)));q.append(a+(b-a)*(np.arange(k)/k)[:,None])
        q=np.concatenate([*q,P[-1:]]) if not closed else np.concatenate(q);x=(q[:,0]-s.o0)/s.ln*s.L;p,t=s.walk(s.C,x.clip(0,s.L),.05/s.sc);p=p+t*(x-x.clip(0,s.L))[:,None];return p+np.c_[t[:,1],-t[:,0]]*(q[:,1]/s.sc)[:,None]
    def poly(s,*pts):return s.c.poly(*[s.at(p,True) for p in pts])
    def line(s,pts,mm,closed=False):return s.c.line(s.at(np.r_[np.asarray(pts,float),np.asarray(pts,float)[:1]] if closed else pts),mm)
    def __getattr__(s,k):return getattr(s.c,k)
class A:
    def __init__(s,g):
        g.late=[s.settle,s._seat]
        f0=g.fabric
        def fab(x0,y0,x1,y1,size=None,**k):
            k.setdefault('grain',.35 if min(size or 999,x1-x0,y1-y0)<115 else .7);return f0(x0,y0,x1,y1,size=size,**k)   # a small place repeats: its grain would show as a pattern
        g.fabric=fab;s.g=g;s.e=g.e;s.D=g.shape;s.n=0;s.F=g.sex=='F'
    def tone(s,p,t=None):
        """each part its own shade of the vertex colour, by which the game tells parts apart when it draws its lines"""
        s.n+=1;p.c0=(128,t or (28+37*s.n)%220+20,0,255);return p
    # what goes, what stays
    def pc(s,sh=None):return s.e.pieces(sh or s.D)
    def drop(s,ids,sh=None):sh=sh or s.D;s.e.cover(sh,np.flatnonzero(np.isin(s.pc(sh),ids)))
    def recut(s,sh,ids,Y,draw=None,fabric=None,b=.05,inside=None,ppm=1100,name='cape',lining=None,corners=None,mid=0.,zoom=1.,old=None,move=None,edge=None,decor=None,res=900,shape=None,shift=None):
        """shift: for a cape with a sheet of its own: function of places on the sheet -> where on the sheet the picture for them is taken from (an emblem that hung low moves up and gets smaller; what lies round it must be plain). edge: ((x0,y0,x1,y1) of the outfit's trim on its sheet, metres): the new hem is bound with it, where the old trim was a piece of its own. a cape cut off as a tailor would and hemmed anew: what lies above the height Y(points, standing) stays exactly as it is, folds, picture, joints and all, and hangs and flies like the long one; along the cut runs a new
        border b metres wide: draw(canvas) paints it, coordinates (metres along the hem, metres above it), c.len the length of the hem; inside(canvas) the one of the lining. Without draw it is the cape's own old hem, moved up:
        border, corners and all. lining: box or boxes (x0,y0,x1,y1) of the lining on the sheet, where its place in the model does not tell; corners: those of the old hem on the sheet (left, right; of the lining too), where they are round; mid: so far to both sides of its middle the old hem keeps its own width (an emblem); zoom: border and emblem at this size; old: another line across the cloth on the sheet to go by, instead of its hem (below an emblem); move: (dx, dy, zoom, (x, y) that keeps its place but for dx, dy, y above which nothing moves[, radius round that place outside which nothing moves]): the whole picture of the cloth goes up on the sheet, so that an emblem that hung low stays whole"""
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components
        from write import OWN
        g=s.g;e=g.e;o=edit(g.m);n=(sh if sh in o.sh else o.named(sh)[0]);q=o.sh[n];pc=o.pieces(n);Y_=Y if callable(Y) else lambda P:np.full(len(P),float(Y));nb=len(q['bone']);N0=unpack(np.ascontiguousarray(raw(bytes(o.d),o.S[n][0]['_n0'],o.S[n][1],4)))[0];ids=list(np.ravel(ids));home=n.split('__')[-1] not in OWN   # with a sheet of its own: its hem goes on using the old one's place there
        W0=np.zeros((len(q['P0']),nb));[np.add.at(W0,(np.arange(len(W0)),q['I'][:,k]),q['W'][:,k]) for k in range(q['W'].shape[1])];boxes=[] if lining is None else [lining] if np.ndim(lining)==1 else lining;uv=q['uv']*S
        def islands(F,m):
            """the cloth's islands on the sheet, and which are the lining: those that face the body"""
            _,w=np.unique(np.c_[uv.round(1),q['P0'].round(4)*1000],axis=0,return_inverse=True);w=w.ravel();c=connected_components(sp.coo_matrix((np.ones(2*len(F)),(np.r_[w[F[:,0]],w[F[:,1]]],np.r_[w[F[:,1]],w[F[:,2]]])),shape=(m,m)))[1][w];bk=np.zeros(m,bool)
            for k in np.unique(c[F[:,0]]):
                v=np.unique(F[c[F[:,0]]==k])
                if boxes:u=uv[v].mean(0);bk[v]=any(x0<=u[0]<=x1 and y0<=u[1]<=y1 for x0,y0,x1,y1 in boxes)
                else:P=q['P0'][v];r=np.c_[P[:,0],np.zeros(len(v)),P[:,2]-.02];r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-6);bk[v]=np.median((r*N0[v]).sum(1))<0
            return c,bk
        def clip(D,F,h):
            """the part of the triangles with h>=0; new corners on the edges that cross the line"""
            keep=h>=0;c=keep[F].sum(1);out=[F[c==3]];made={};m=len(D);add=[]
            def mid(a,b_):
                nonlocal m
                k=(min(a,b_),max(a,b_))
                if k not in made:t=h[a]/(h[a]-h[b_]);made[k]=m;add.append(D[a]*(1-t)+D[b_]*t);m+=1
                return made[k]
            new=[]
            for f in F[(c==1)|(c==2)]:
                r=np.roll(f,-int(np.flatnonzero(keep[f]==(keep[f].sum()==1))[0]));a,b_,d=(int(x) for x in r);ab,ad=mid(a,b_),mid(a,d)
                new+=[(a,ab,ad)] if keep[a] else [(ab,b_,d),(ab,d,ad)]
            D=np.concatenate([D,np.array(add).reshape(-1,D.shape[1])]);F=np.concatenate([out[0],np.array(new,int).reshape(-1,3)]);return D,F,np.arange(len(D))>=len(h)
        def tidy(D,F):
            u,i=np.unique(F,return_inverse=True);return D[u],i.reshape(-1,3),u
        def border(F):
            ed=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);_,ix,ct=np.unique(np.sort(ed,1),axis=0,return_index=True,return_counts=True);return ed[ix[ct==1]]
        def lines(ed,key):
            """edges -> lines of corners"""
            nx={}
            for a,b_ in ed:nx.setdefault(key(a),[]).append((key(b_),a,b_));nx.setdefault(key(b_),[]).append((key(a),b_,a))
            seen=set();out=[]
            for k0 in sorted(nx,key=lambda k:(len({x[0] for x in nx[k]})!=1,k)):
                if k0 in seen:continue
                seen.add(k0);C=[nx[k0][0][1]];k=k0
                while True:
                    t=next(((k2,b_) for k2,a,b_ in nx[k] if k2 not in seen),None)
                    if t is None:
                        if len(C)>2 and any(k2==k0 for k2,_,_ in nx[k]):C.append(C[0])
                        break
                    seen.add(t[0]);C.append(t[1]);k=t[0]
                if len(C)>1:out.append(C)
            return out
        def walk(C,x,r=0.):
            """points at the distances x along the line C of the sheet, and the direction there"""
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];p=np.stack([np.interp(x,l,C[:,k]) for k in(0,1)],1);w=max(l[-1]*.012,6.,r);t=np.stack([np.interp(np.clip(x+w,0,l[-1]),l,C[:,k])-np.interp(np.clip(x-w,0,l[-1]),l,C[:,k]) for k in(0,1)],1);return p,t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9)
        def oldhem(C,F,comp,isl):
            """the old hem on the sheet that belongs to the new one C (corners of the sheet, in order): the way round the cloth's edge from one end of the cut to the other, without its two sides"""
            f=F[comp[F[:,0]]==isl];w_=np.unique(uv.round(1),axis=0,return_index=True,return_inverse=True);f=w_[1][w_[2].ravel()][f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];L=[uv[l] for l in lines(border(f),lambda i:tuple(uv[i].round(1)))];
            if not L:return None
            L=max(L,key=lambda l:np.ptp(l,axis=0).sum())
            if np.abs(L[0]-L[-1]).max()<2:L=L[:-1]
            a,b_=(int(np.linalg.norm(L-C[k],axis=1).argmin()) for k in(0,-1));r=np.r_[L[a:],L[:a]];j=(b_-a)%len(L);w=[r[:j+1],np.r_[r[j:],r[:1]][::-1]];y=[]
            f0=np.unique(f);from_=cKDTree(uv[f0])
            for x in w:y.append(q['P0'][f0[from_.query(x)[1]],1].mean())
            x=w[int(np.argmin(y))]
            if len(x)<4:return None
            x=np.r_[C[:1],x[1:-1],C[-1:]];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))];h=np.linspace(0,l[-1],201);z=np.stack([np.interp(h,l,x[:,k]) for k in(0,1)],1)
            if corners is not None:c_=np.array(corners,float).reshape(-1,2,2);k_c=min(c_,key=lambda c:np.linalg.norm(z-c[0],axis=1).min()+np.linalg.norm(z-c[1],axis=1).min());a,b_=sorted(int(np.linalg.norm(z-c,axis=1).argmin()) for c in k_c);return z[a:b_+1]
            t=np.degrees(np.arctan2(*(np.gradient(z,axis=0).T[::-1])));t=np.unwrap(t,period=360);w=8;tu=np.abs(np.r_[np.zeros(w),t[2*w:]-t[:-2*w],np.zeros(w)]);a=4+int(tu[4:92].argmax());b_=108+int(tu[108:197].argmax());return z[a:b_+1]
        T=pictures(g.m);k_=T['BC'].shape[1]/S
        def sample(p,t,up,d):
            """the pictures along a line: points p, directions t, the way in up, distances d (pixels of the sheet) -> colour, relief, material"""
            m=(p[None]+up[None]*d[:,None,None]).astype(np.float32)*k_-.5;z=[cv2.remap(T[c].astype(np.float32),m[:,:,0],m[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for c in('BC','NM','MU')];a=z[1][:,:,0]/127.5-1;b_=z[1][:,:,3]/127.5-1;return z[0][:,:,:3],a*t[None,:,0]-b_*t[None,:,1],b_*t[None,:,0]+a*t[None,:,1],z[2]
        wide=lambda sc_:0. if b<.13 else .7*b/zoom/sc_   # a high border: its way in does not turn with every wave of the hem
        def stretch(x,ln,lo,sc_):
            """place along the new hem (length ln) -> along the old one (lo): the corners and, with mid, the middle keep their width, the cloth between gives"""
            z=min(.08/sc_,ln/4,lo/4)
            if mid:h=min(mid/sc_,ln/2-1);z=min(z,(ln/2-h)*.6);z=max(z,1.);return np.interp(x,[0,z,ln/2-h,ln/2+h,ln-z,ln],[0,z/zoom,max(lo/2-h/zoom,z),min(lo/2+h/zoom,lo-z),lo-z/zoom,lo])
            return np.interp(x,[0,z,ln-z,ln],[0,z,lo-z,lo])
        def old_place(R,a,sc_):
            """where the points a (along the hem, above it) lie at the old hem on the sheet"""
            out=np.zeros((len(a),2))
            j=np.abs(a[:,:1]-np.array([[x[0]+x[1]/2 for x in R]])).__sub__(np.array([[x[1]/2 for x in R]])).argmin(1)
            for i,(o0,ln,C,O) in enumerate(R):
                v=j==i
                if not v.any():continue
                O=C if O is None else O;lo=np.linalg.norm(np.diff(O,axis=0),axis=1).sum();ln_=ln/sc_;p,t=walk(O,stretch((a[v,0]-o0)/sc_,ln_,lo,sc_),wide(sc_));out[v]=p+np.c_[t[:,1],-t[:,0]]*((a[v,1]/zoom+.003)/sc_)[:,None]
            return out
        from scipy import ndimage
        shore={}
        def ashore(p,k):
            """places beside the slanting edge of the cloth on the sheet (another thing's picture is there) go to the nearest place on the cloth"""
            if b<.13:return p
            if k not in shore:
                f=o.faces(n,0);f=f[np.isin(pc[f[:,0]],ids)];c,bk=islands(f,len(uv));m=np.zeros((S//2,S//2),np.uint8);[cv2.fillConvexPoly(m,t,1) for t in np.round(uv[f[bk[f[:,0]]==k]]/2).astype(np.int32)];m=cv2.erode(m,np.ones((5,5),np.uint8));shore[k]=ndimage.distance_transform_edt(m==0,return_indices=True)
            d,ij=shore[k];x,y=(p[:,0]/2).astype(int).clip(0,S//2-1),(p[:,1]/2).astype(int).clip(0,S//2-1);q_=p.copy();v=d[y,x]>0;q_[v]=np.c_[ij[1][y,x],ij[0][y,x]][v]*2.+1;return q_
        chains=None;U=[];H=[];move_b=.014
        for l in range(len(o.S[n][2])):
            f=o.faces(n,l);f=f[np.isin(pc[f[:,0]],ids)]
            if not len(f):continue
            comp,bk0=islands(f,len(uv));D0=np.c_[q['P0'],N0,uv,W0,comp.astype(float),bk0.astype(float)];D,F,u=tidy(D0,f);D,F,cutv=clip(D,F,D[:,1]-Y_(D[:,:3])+1e-6);D,F,u=tidy(D,F);cutv=cutv[u];ed=border(F);ed=ed[cutv[ed].all(1)];ci=D[:,-2].round().astype(int);len_=np.bincount(ci[ed[:,0]],np.linalg.norm(D[ed[:,0],:3]-D[ed[:,1],:3],axis=1),minlength=ci.max()+1);tiny=len_[ci]<.06   # a rim keeps its picture
            if chains is None:
                e_=ed[~tiny[ed[:,0]]]
                if len(e_):   # both halves of the cloth share one picture, mirrored: one half draws the line, else it jumped from one to the other and the border broke up (CD_145)
                    M_=D[e_].mean(1);t_=cKDTree(M_[:,6:8]);tw=np.array([any(np.linalg.norm(M_[j,:3]-M_[i,:3])>.12 for j in t_.query_ball_point(M_[i,6:8],14)) for i in range(len(M_))])
                    if tw.mean()>.5:print(g.m,'mirrored picture',round(float(tw.mean()),2));e_=e_[M_[:,0]>=-1e-4]
                chains=[(D[C[0],-1]>.5,D[C],ci[C[0]]) for C in lines(e_,lambda i:(D[i,-1]>.5,)+tuple(D[i,6:8].round(1)))];
                if os.environ.get('DBG'):print('chains',[(c[0],c[2],len(c[1]),round(float(np.linalg.norm(np.diff(c[1][:,:3],axis=0),axis=1).sum()),3),c[1][0,6:8].round(),c[1][-1,6:8].round()) for c in chains],'tiny',{int(k):round(float(len_[k]),3) for k in np.flatnonzero(len_)})
                chains=[c for c in chains if np.linalg.norm(np.diff(c[1][:,:3],axis=0),axis=1).sum()>.03];off={False:0.,True:0.};seg=[];C2=[]
                for bk,C,ic in chains:
                    # the way in from the hem is up on the new picture, without mirroring
                    m=len(C)//2;t=C[min(m+1,len(C)-1),6:8]-C[max(m-1,0),6:8];isl=D[(ci==ic)&~cutv,6:8];w=isl[np.linalg.norm(isl-C[m,6:8],axis=1).argsort()[:12]].mean(0)-C[m,6:8] if len(isl) else np.array([0,-1.])
                    if t[0]*w[1]-t[1]*w[0]>0:C=C[::-1]
                    L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:3],axis=0),axis=1))]
                    for i in range(len(C)-1):seg.append((bk,C[i,6:8],C[i+1,6:8],off[bk]+L_[i],off[bk]+L_[i+1]))
                    C2.append((bk,C,ic,off[bk],L_[-1]));off[bk]+=L_[-1]+.02
                sb=np.array([x[0] for x in seg]);A_=np.array([x[1] for x in seg]);B_=np.array([x[2] for x in seg]);s0=np.array([x[3] for x in seg]);s1=np.array([x[4] for x in seg]);g2=np.linalg.norm(A_-B_,axis=1);sc={k:float((s1-s0)[sb==k].sum()/max(g2[sb==k].sum(),1e-9)) for k in(False,True) if (sb==k).any()};rows=[];s.hems=[]
                def along(uv2,bk):
                    """(place along the hem, distance from it) of points of the sheet"""
                    out=np.zeros((len(uv2),2))
                    for k in(False,True):
                        v=np.flatnonzero(bk==k);z=np.flatnonzero(sb==k)
                        if not len(v):continue
                        if not len(z):out[v]=(0,9.);continue
                        a,d=A_[z],B_[z]-A_[z];w=uv2[v][:,None]-a[None];t=np.clip((w*d).sum(2)/np.maximum((d*d).sum(1),1e-9),0,1);r=np.linalg.norm(w-t[:,:,None]*d,axis=2);j=r.argmin(1);i=np.arange(len(v));out[v,0]=s0[z][j]+(s1-s0)[z][j]*t[i,j];out[v,1]=r[i,j]*sc[k]
                    return out
                for bk,fn in((False,draw),(True,inside or draw)):
                    if not (sb==bk).any():rows.append(None);continue
                    if move and not bk:   # the outside of the cloth gets a picture of its own
                        v=np.unique(F[D[F[:,0],-1]<.5]);q0=D[v,6:8].min(0)-8;q1=D[v,6:8].max(0)+8;kk=min(k_ if res>900 else 1.,res/(q1-q0).max());w,h_=(np.ceil((q1-q0)*kk).astype(int)+1);X0,Y0=g.place(w,h_);P=lambda p,q0=q0,kk=kk:(p-q0)*kk-.5;yy,xx=np.mgrid[0:h_,0:w];px=np.stack([(xx+.5)/kk+q0[0],(yy+.5)/kk+q0[1]],2)
                        dx,dy,zm,c0_,y0_,*r_=move;box_=r_.pop() if len(r_)>1 else None;c0_=np.array(c0_,float);src=c0_+(px-c0_-np.array([dx,dy]))/zm;isl=np.zeros((S//2,S//2),np.uint8);cv2.fillPoly(isl,[t_ for t_ in np.round(uv[f[np.isin(comp[f[:,0]],[x[2] for x in C2 if not x[0]])]]/2).astype(np.int32)],1);isl=cv2.erode(isl,np.ones((9,9),np.uint8));ok=isl[(src[:,:,1]/2).astype(int).clip(0,S//2-1),(src[:,:,0]/2).astype(int).clip(0,S//2-1)]>0;g_=np.argwhere(isl)[:,::-1]*2.;src[~ok]=g_[cKDTree(g_).query(src[~ok])[1]];a=np.clip((px[:,:,1]-y0_)/70,0,1)*(np.clip((r_[0]-np.linalg.norm(px-c0_-np.array([dx,dy]),axis=2))/50,0,1) if r_ else 1);a=(a*a*(3-2*a))
                        def at(m):m=m.astype(np.float32)*k_-.5;return [cv2.remap(T[c].astype(np.float32),m[:,:,0],m[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for c in('BC','NM','MU')]
                        if box_:   # an emblem on plain cloth: lifted off it, the cloth closed behind it, and set down again smaller
                            bx0,by0,bx1,by1=[int(t*k_) for t in box_];T=dict(T);al_m=None;Em_={}
                            for c in('BC','NM','MU'):
                                Gm_=T[c].astype(np.float32).copy();Bm_=Gm_[by0:by1,bx0:bx1].copy();
                                if al_m is None:   # what is cloth under it: the plain colours round it, closed in
                                    k8=cv2.resize(Bm_[:,:,:3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);hot=(k8[:,:,0]>k8[:,:,2]+22)|(k8[:,:,0]>150);hot=cv2.morphologyEx(np.pad(hot.astype(np.uint8),20),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))[20:-20,20:-20];hot=cv2.dilate(hot,np.ones((3,3),np.uint8))
                                    if shape is not None:sm_=np.zeros(Bm_.shape[:2],np.uint8);cv2.fillPoly(sm_,[np.round((np.array(shape,float)*k_-[bx0,by0])*16).astype(np.int32)],255,cv2.LINE_AA,4);hot=cv2.dilate((cv2.resize(sm_,hot.shape[::-1],interpolation=cv2.INTER_AREA)>8).astype(np.uint8),np.ones((3,3),np.uint8));al_m=sm_.astype(np.float32)/255
                                Rm_=np.dstack([gaussian_filter(cv2.resize(cv2.inpaint(cv2.resize(Bm_[:,:,i],hot.shape[::-1],interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8),hot,3,cv2.INPAINT_TELEA).astype(np.float32),Bm_.shape[1::-1],interpolation=cv2.INTER_LINEAR),5) for i in range(Bm_.shape[2])])
                                if al_m is None:al_m=np.clip((np.abs(Bm_[:,:,:3]-Rm_[:,:,:3]).max(2)-34)/26,0,1)
                                hm_=gaussian_filter(cv2.resize(cv2.dilate(hot,np.ones((3,3),np.uint8)).astype(np.float32),Bm_.shape[1::-1]),3)[:,:,None];Gm_[by0:by1,bx0:bx1]=Bm_*(1-hm_)+Rm_*hm_;T[c]=Gm_;sg_=.42/zm;Zm_=np.zeros_like(Gm_);Zm_[by0:by1,bx0:bx1]=Bm_*al_m[:,:,None];Em_[c]=np.dstack([gaussian_filter(Zm_[by0-20:by1+20,bx0-20:bx1+20],(sg_,sg_,0))])
                            A0=np.zeros(T['BC'].shape[:2],np.float32);A0[by0:by1,bx0:bx1]=al_m;A0=gaussian_filter(A0[by0-20:by1+20,bx0-20:bx1+20],.42/zm);m=(src*k_-.5-np.array([bx0-20,by0-20])).astype(np.float32);cut=lambda I:cv2.remap(I,m[:,:,0],m[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
                            a_=cut(A0)[:,:,None];gy=px.copy();t_=np.maximum(px[:,:,1]-box_[1],0);gy[:,:,1]+=.75*t_*t_/(t_+40)*np.clip((230-np.abs(px[:,:,0]-c0_[0]))/60,0,1);z=[i*(1-a_)+cut(Em_[c]) for i,c in zip(at(gy),('BC','NM','MU'))]
                        else:z=[i*(1-a[:,:,None])+j*a[:,:,None] for i,j in zip(at(px),at(src))]
                        c=Canvas(w,h_,P,fabric or g.fabric(*np.r_[A_[sb==bk][0]-30,A_[sb==bk][0]+30].clip(0,S-1).astype(int)),kk/sc[bk]);c.bc[:]=z[0][:,:,:3];c.nx[:]=z[1][:,:,0]/127.5-1;c.ny[:]=z[1][:,:,3]/127.5-1;c.mu[:]=z[2]
                        for k,C,ic,o0,ln in C2:   # its hem
                            if k:continue
                            O=oldhem(C[:,6:8],f,comp,ic)
                            if O is None:continue
                            sd=along(px.reshape(-1,2),np.zeros(w*h_,bool)).reshape(h_,w,2);lo=np.linalg.norm(np.diff(O,axis=0),axis=1).sum();p,t=walk(O,stretch((sd[:,:,0].ravel()-o0)/sc[bk],ln/sc[bk],lo,sc[bk]));m=(p+np.c_[t[:,1],-t[:,0]]*((sd[:,:,1].ravel()+.004)/sc[bk])[:,None]).reshape(h_,w,2);z=at(m);a=np.clip((move_b-sd[:,:,1])/.012,0,1);al=a[:,:,None];c.bc=c.bc*(1-al)+z[0][:,:,:3]*al;c.mu=c.mu*(1-al)+z[2]*al
                        if decor:   # the border drawn anew, on the cloth's own picture: from metres along and above the hem to places on the sheet
                            for k,C,ic,o0,ln in C2:
                                if k==bk:decor(OnHem(c,C[:,6:8],walk,o0,ln,sc[bk]),g,o0,ln)
                        g.lay(c,X0,Y0);rows.append((X0,Y0,P));continue
                    Ln=off[bk]-.02;pp=min(ppm,2030/(Ln+.02));w,h_=int((Ln+.02)*pp),int((b+.014)*pp)+2;X0,Y0=(0,0) if home else g.place(w,h_);P=lambda p,pp=pp:np.stack([(p[:,0]+.01)*pp-.5,(b+.007-p[:,1])*pp-.5],-1);Ln=float(Ln)
                    if not home:c=Canvas(w,h_,P,fabric or g.fabric(*np.r_[A_[sb==bk][0]-30,A_[sb==bk][0]+30].clip(0,S-1).astype(int)),pp);c.len=Ln
                    if home:c=None;rows.append((ic_:=[]));[ic_.append((o0,ln,C[:,6:8],oldhem(C[:,6:8],f,comp,ic))) for k,C,ic,o0,ln in C2 if k==bk];s.hems+=[(bk,x[1],0 if x[3] is None else np.linalg.norm(np.diff(x[3],axis=0),axis=1).sum()*sc[bk]) for x in ic_];continue
                    if fn is None:
                        for k,C,ic,o0,ln in C2:
                            if k!=bk:continue
                            x0,x1=int(round(o0*pp)),min(int(round((o0+ln+.02)*pp)),w);xs=((np.arange(x0,x1)+.5)/pp-.01-o0).clip(0,ln);d=((b+.007)-(np.arange(h_)+.5)/pp);A2=C[:,6:8];p,t=walk(A2,xs/ln*np.linalg.norm(np.diff(A2,axis=0),axis=1).sum(),wide(sc[bk]));up=np.c_[t[:,1],-t[:,0]];new=sample(p,t,up,d/sc[bk]);O=np.array(old,float) if old is not None and not bk else oldhem(A2,f,comp,ic)
                            if O is None or draw=='plain' or decor:layer=new
                            else:
                                lo=np.linalg.norm(np.diff(O,axis=0),axis=1).sum();ln_=ln/sc[bk];p,t=walk(O,stretch(xs/sc[bk],ln_,lo,sc[bk]),wide(sc[bk]));up=np.c_[t[:,1],-t[:,0]];was=sample(p,t,up,(d/zoom+.004).clip(.005)/sc[bk]);a=np.clip((d-b+min(.045,.45*b))/min(.04,.4*b),0,1);a=(a*a*(3-2*a))[:,None];layer=[x*(1-(a if x.ndim<3 else a[:,:,None]))+y*(a if x.ndim<3 else a[:,:,None]) for x,y in zip(was,new)];s.hems.append((bk,ln,lo*sc[bk]))
                            sl=np.s_[:,x0:x1];c.bc[sl],c.nx[sl],c.ny[sl],c.mu[sl]=layer
                        if decor and not bk:
                            for k,C,ic,o0,ln in C2:
                                if k==bk:decor(c,g,o0,ln)   # the border drawn anew on the cape's own cloth: metres along the hem from o0, ln long
                    else:fn(c)
                    if edge:
                        f_=g.fabric(*edge[0],size=60);w_=edge[1];m=c.poly([(-9,-.05),(99,-.05),(99,w_),(-9,w_)]);c.put(m,f_,up=.9,ao=.5,aomm=4);c.ink(c.line([(-9,w_),(99,w_)],1.2),1.,dark(f_))
                    g.lay(c,X0,Y0);rows.append((X0,Y0,P))
            bk=D[:,-1]>.5;h=np.where(tiny,9.,along(D[:,6:8],bk)[:,1]-(np.where(bk,min(b,.05),b) if home else b))   # a high border belongs to the outside alone
            if bk.any() and (~bk).any():   # the lining goes exactly where the outside goes: on joints of its own it came through at the corners
                t=cKDTree(D[~bk,:3]);d_,j_=t.query(D[bk,:3],k=3);w_=1/np.maximum(d_,1e-4);w_/=w_.sum(1,keepdims=True);D[np.flatnonzero(bk)[d_[:,0]<.05],8:-2]=np.einsum('ij,ijk->ik',w_,D[~bk][j_][:,:,8:-2])[d_[:,0]<.05]
            if move:h=np.where(bk,h,-1.)
            def part(D,F,new):
                Dv,Fv,_=tidy(D,F);bk=Dv[:,-1]>.5;uv_=Dv[:,6:8].copy()
                if new:
                    a=along(Dv[:,6:8],bk)
                    for k in(0,1):
                        v=bk==bool(k)
                        if move and not k:
                            uv_[v]=rows[0][2](Dv[v,6:8])+rows[0][:2];continue
                        if shift and home and not k:continue
                        if v.any() and home:uv_[v]=ashore(old_place(rows[k],a[v],sc[bool(k)]),bool(k))
                        elif v.any():uv_[v]=rows[k][2](np.c_[a[v,0],np.minimum(a[v,1],b)])+rows[k][:2]
                if shift and home and (~bk).any():uv_[~bk]=shift(Dv[~bk,6:8])
                N_=Dv[:,3:6]/np.maximum(np.linalg.norm(Dv[:,3:6],axis=1,keepdims=True),1e-9);W=Dv[:,8:-2];return dict(P=Dv[:,:3],N=N_,uv=uv_,F=Fv,W={str(q['bone'][j]):W[:,j] for j in range(nb) if len(W) and W[:,j].max()>.004})
            d1,f1,_=clip(D,F,h);d2,f2,_=clip(D,F,-h);U.append(part(d1,f1,False));low=part(d2,f2,True) if len(f2) else H[-1]
            if l<4 and len(f2) and (sb==True).any() and (sb==False).any():   # the hem is closed: from the edge of the cloth over to its lining
                a=ed[~bk[ed].any(1)&~tiny[ed[:,0]]];z=D[np.unique(ed[bk[ed].all(1)])]
                if len(a) and len(z):
                    i=np.unique(a);j=cKDTree(z[:,:3]).query(D[i,:3])[1];m=dict(zip(i,range(len(i))));k=len(i);far=np.linalg.norm(z[j,:3]-D[i,:3],axis=1);R=np.array([[m[x],m[y]] for x,y in a]);R=R[far[R].max(1)<.05]
                    if len(R):
                        al=along(D[i,6:8],np.zeros(k,bool));uu=shift(D[i,6:8]) if home and shift else old_place(rows[0],np.c_[al[:,0],np.zeros(k)],sc[False]) if home else rows[0][2](D[i,6:8])+rows[0][:2] if move else rows[0][2](np.c_[al[:,0],np.zeros(k)+.001])+rows[0][:2];Wn=np.r_[D[i,8:-2],z[j,8:-2]];f_=np.r_[np.c_[R[:,1],R[:,0],R[:,0]+k],np.c_[R[:,1],R[:,0]+k,R[:,1]+k]];low=_join([low,dict(P=np.r_[D[i,:3],z[j,:3]],N=np.tile([0.,-1.,0.],(2*k,1)),uv=np.r_[uu,uu],F=f_+len(low['P']),W={str(q['bone'][x]):Wn[:,x] for x in range(nb) if Wn[:,x].max()>.004})])
            H.append(low)
        p=Part(name,U,old=True);p.shade=True;r=Part(name+'hem',H);r.shade=True;p.back=r.back=False
        if home:
            for t in(p,r):
                t.home=n
                for x in t.L:x['uv']=x['uv']/S
        g.parts+=[p,r];s.drop(ids,n);return p,r
    def recape(s,pat,H,side=.12,x0=.12,x1=.45,ids=None,skip=(),share=.2,mini=.18,front=None,name='cape',calm=.09,out=0.,apart=(),up=None,**k):
        """calm: joints that lie less than this above the new hem (or below it) no longer turn on their own: a corner that hung on one of them flapped over like folded paper. out: so far the cape goes back from the body below the shoulders, where belt or tunic came through it. recut() for a whole cape: every piece that hangs on the cloth chains pat. H: the hem behind, side: so much lower at the sides (from x0 to x1 metres off the middle), front: the hem before the body, if another.
        Small things sewn on below the cut go with it. ids {shape: pieces} where the chains do not tell"""
        import re
        o=edit(s.g.m);made=[]
        def Y(P):
            y=H-side*np.clip((np.abs(P[:,0])-x0)/(x1-x0),0,1)**1.3
            if up:y=y+up[2]*np.exp(-((P[:,0]-up[0])/up[1])**2)   # up=(x, width, metres): a part that hangs lower than the rest once the arm is raised
            return y if front is None else np.where(P[:,2]>.02,front(P) if callable(front) else front,y)
        for n in [n for n in o.sh if 'hadow' not in n]:
            q=o.sh[n];pc=o.pieces(n);P=q['P0'];w=(q['W']*np.array([bool(re.match(pat,str(x).replace('Jnt_','').replace('Cloth',''))) for x in q['bone']])[q['I']]).sum(1);big=[];gone=[];nn=n.split('__')[0][len(s.g.m)+1:]
            for i in range(pc.max()+1):
                v=pc==i
                if not v.any() or (nn,i) in skip:continue
                if ids is not None:
                    if i in ids.get(nn,()):big.append(i)
                    continue
                if (w[v]>.3).mean()<share:continue
                h=P[v,1]-Y(P[v])
                if h.min()>=0:continue
                if np.ptp(P[v,1])>=mini and h.max()>.05:big.append(i)
                elif np.median(h)<.01:gone.append(i)
            if gone:s.drop(gone,n)
            for z,kk in ((sorted(set(big)-set(apart)),k),(sorted(set(big)&set(apart)),{**k,'b':.004})):   # apart: ribs and thorns on the cloth, only cut off
                if z:made.append(s.recut(n,z,Y,name=name+str(len(made) or ''),**kk))
            if big or gone:print(s.g.m,nn,'cape',big,'gone',gone,'hems (lining, new, old length)',[(x[0],round(x[1],2),round(x[2],2)) for x in getattr(s,'hems',[])])
        return s.cape_like(made,pat,Y,calm,out)
    def cape_like(s,made,pat,Y,calm=.09,out=0.):
        """the ends of a cut cape move with the joint above them (see recape)"""
        import re
        if calm:
            from rideredit import Body
            b=Body(s.g.m);y=Y(b.W0[:,:3,3]);own=np.array([bool(re.match(pat,x.replace('Jnt_','').replace('Cloth',''))) for x in b.name]);up={}
            for j in np.flatnonzero(own&(b.W0[:,1,3]<y+calm)):
                k=j
                while b.par[k]>=0 and own[b.par[k]] and b.W0[k,1,3]<y[k]+calm and b.name[b.par[k]] in s.e.pal:k=b.par[k]   # only a joint that the outfit's own cloth hangs on
                if k!=j:up[b.name[j]]=b.name[k]
        for t in [t for x in made for t in x]:
            for u in {id(l):l for l in t.L}.values():
                if calm:
                    for j in [j for j in u['W'] if j in up]:w=u['W'].pop(j);u['W'][up[j]]=u['W'].get(up[j],0)+w
                if out:P=u['P'];t_=np.clip((1.40-P[:,1])/.30,0,1);P[:,2]-=out*t_*t_*(3-2*t_)*(P[:,2]<0)
        # near the new hem the shares of the joints are evened out over a few centimetres, cloth and lining together: the hem waved in steps where one joint gave way to the next
        if not made:return made
        from scipy.spatial import cKDTree
        U=list({id(l):l for x in made for t in x for l in t.L}.values());Q=[t.L[0] for x in made for t in x];Pq=np.concatenate([np.asarray(l['P'],float) for l in Q]);nm=sorted({b for l in U for b in l['W']});M=np.concatenate([np.stack([np.broadcast_to(np.asarray(l['W'].get(b,0.),float),(len(l['P']),)) for b in nm],1) for l in Q])
        near=Pq[:,1]-Y(Pq)<.20;Pq,M=Pq[near],M[near]
        if len(Pq)>50:
            u,i=np.unique(Pq.round(4),axis=0,return_index=True);Pq,M=Pq[i],M[i];T=cKDTree(Pq)
            for l in U:
                P=np.asarray(l['P'],float);h=P[:,1]-Y(P);t=np.clip((.15-h)/.12,0,1);v=np.flatnonzero(t>0)
                if not len(v):continue
                d,j=T.query(P[v],60,distance_upper_bound=.07);ok=np.isfinite(d);w=np.where(ok,np.exp(-(np.where(ok,d,1)/.030)**2),0);j=np.where(ok,j,0);S_=np.einsum('ij,ijk->ik',w,M[j])/np.maximum(w.sum(1),1e-9)[:,None];o=np.stack([np.broadcast_to(np.asarray(l['W'].get(b,0.),float),(len(P),)) for b in nm],1).copy();tt=(t[v]*t[v]*(3-2*t[v]))[:,None];o[v]=o[v]*(1-tt)+S_*tt
                l['W_']={b:o[:,k] for k,b in enumerate(nm) if o[:,k].max()>.004}
            for l in U:
                if 'W_' in l:l['W']=l.pop('W_')
        return made
    def bits(s,test,sh=None):
        """single feathers, beads and scraps that no piece number tells apart: every connected bit of the mesh as it is now whose points pass test(points) goes"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];u,ix=np.unique(np.c_[q['P0'].round(4),s.pc(sh)],axis=0,return_inverse=True);ix=ix.ravel();F=np.concatenate([s.e.faces(sh,l) for l in range(len(s.e.S[sh][2]))]);F=ix[F[(q['drop'][F]!=9).all(1)]];l=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(u),)*2),False)[1][ix];n=0
        for c in np.unique(l[q['drop']!=9]):
            v=np.flatnonzero(l==c)
            if test(P[v]):s.e.cover(sh,v);n+=1
        s.g._bg=None;return n
    def clear(s,y=.80,low=.64,keep=(),sh=None,far=.15):
        """the long skirt and all that hangs on it goes: pieces that reach below the height y, but not boots and greaves (those end below low and lie on the leg)"""
        sh=sh or s.D;P=s.e.sh[sh]['P0'];pc=s.pc(sh);ids=[]
        for i in range(pc.max()+1):
            k=pc==i
            if i in keep or not k.any() or P[k,1].min()>=y:continue
            p=P[k];ax=[np.interp(p[:,1],s.g.J[:,1],s.g.J[:,j]) for j in(0,2)];r=np.hypot(np.abs(p[:,0])-ax[0],p[:,2]-ax[1])
            if p[:,1].max()>low or np.median(r)>far:ids.append(i)
        s.drop(ids,sh);return ids
    def rise(s,ids,by,y0=.98,band=.08,at=(100.,150.),sh=None):
        """the hem of a short skirt that keeps the game's own shape rises by so much (m) behind, over the back of the saddle: its border as it is, what is too long is taken in between it and the belt (y0)"""
        q=s.e.sh[sh or s.D];P=q['P0'];X=q['P'];v=np.flatnonzero(np.isin(s.pc(sh),ids)&(P[:,1]<y0)) if ids is not None else np.flatnonzero((P[:,1]<y0)&(np.abs(P[:,0])<.35));w=np.clip((np.abs(np.degrees(np.arctan2(P[v,0],P[v,2])))-at[0])/(at[1]-at[0]),0,1);w=w*w*(3-2*w)
        lo=P[v,1].min();t=np.clip((y0-P[v,1])/(y0-lo-band),0,1);X[v,1]+=by*w*t;q['done'][v]=True
    def trim(s,ids,y,front=False,sh=None,back=True):
        """as crop, but only the half behind the body, or before it"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];k=np.isin(s.pc(sh),ids)&(P[:,1]<y)&((P[:,2]>0) if front else (P[:,2]<0));s.e.cover(sh,np.flatnonzero(k));v=np.flatnonzero(k&(q['drop']!=9));q['P'][v,1]=y;q['done'][v]=True;s.g._bg=None
    def find(s,lo,hi,z=None,sh=None):
        """the pieces that lie between two heights; z: 1 before the body, -1 behind it"""
        q=s.e.sh[sh or s.D];pc=s.pc(sh);P=q['P0'];return [i for i in range(pc.max()+1) if P[pc==i,1].min()>=lo and P[pc==i,1].max()<=hi and (z is None or P[pc==i,2].mean()*z>0)]
    def void(s,ids,lo=.60,hi=.98,r=.26,k=36):
        """the black sheet that closes a gown from below (without it one saw into the game's own skirt) goes: the riding shorts are there now"""
        q=s.e.sh[s.D];P=q['P0'];bc=s.g.pic['BC'][:,:,:3];h,w=bc.shape[:2];uv=q['uv']%1.;c=bc[(uv[:,1]*h).astype(int).clip(0,h-1),(uv[:,0]*w).astype(int).clip(0,w-1)].max(1);v=np.flatnonzero(np.isin(s.pc(),ids)&(c<k)&(P[:,1]>lo)&(P[:,1]<hi)&(np.hypot(P[:,0],P[:,2])<r));print('void',len(v));s.e.cover(s.D,v);s.g._bg=None
    def shift(s,ids,dy=0.,dz=0.,like=None,sh=None):
        """small pieces (tassels, beads) move with the cloth they hang from"""
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids));q['P'][v,1]+=dy;q['P'][v,2]+=dz;q['done'][v]=True;s.g._bg=None
        if like:s.e.weld(sh,v,like) if hasattr(s.e,'weld') else None
    def sash(s,ids,y,front=True,tassels=(),top=1.0,gap=.007,sh=None,still=False):
        """an end of cloth that hangs before or behind the body: cut straight at the height y, close to the body, on the hip; its tassels move up to its new edge. Call it after pants()"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);P=q['P'];sg=1 if front else -1;s.g._bg=None
        if y:s.trim(ids,y,front,sh)
        v=np.flatnonzero(np.isin(pc,ids)&(P[:,2]*sg>0)&(P[:,1]<top+.06)&(q['drop']!=9)&(np.abs(P[:,0])<.2));s.close(sh,v,gap,top)
        if len(tassels):
            w=np.flatnonzero(np.isin(pc,list(tassels)));t1=P[w,1].max();new=P[v][P[v,1]<y+.02];P[w,1]+=y-t1+.006;f=s.e.faces(sh,0);u=P[np.intersect1d(np.unique(f),v)];u=u[np.abs(u[:,1]-y)<.006]
            for i in tassels:   # each hangs from the cloth's edge just above it
                k=np.flatnonzero(pc==i);h=P[k][P[k,1]>y-.012];n=u[np.argsort(np.abs(u[:,0]-h[:,0].mean()))[:6]] if len(u) else h
                if len(h):P[k,2]+=np.median(n[:,2])-h[:,2].mean()
            q['done'][w]=True;v=np.r_[v,w]
        if not still:t=np.clip((P[v,1]-top+.03)/.06,0,1);u=v[t<1];s.g.hang(sh,u,{'Jnt_C_Hip':np.ones(len(u))})
        s.g._bg=None
    def close(s,sh,v,gap=.007,top=1.0):
        """vertices below the height top come close to the trousers, straight back or forward, not nearer than gap"""
        P=s.e.sh[sh]['P'];p=P[v];T=np.pad(maximum_filter1d(s.reach(),15,axis=0),((0,0),(2,2)),mode='wrap');j=np.clip((p[:,1]-.6)/.01,0,80);sg=np.where(p[:,2]>=0,1,-1);z=np.abs(p[:,2]);x=np.abs(p[:,0])
        for _ in range(5):t=np.degrees(np.arctan2(p[:,0],sg*z));R=map_coordinates(T,[j,(t%360)/5+2],order=1)+gap;z=np.maximum(np.sqrt(np.maximum(R*R-x*x,0)),.04)
        k=np.clip((top+.05-p[:,1])/.06,0,1);h=np.abs(p[:,2]);need=z-h;b=np.round(p[:,1]/.02).astype(int);b-=b.min();n=b.max()+1;g_=np.full(n,-9.);np.maximum.at(g_,b,need);ok=g_>-9   # all layers move together, as far as the innermost allows
        g_=np.interp(np.arange(n),np.flatnonzero(ok),g_[ok]);g_=gaussian_filter1d(maximum_filter1d(g_,3),1.);dz=np.interp(p[:,1]/.02-np.round(p[:,1]/.02).min(),np.arange(n),g_)*k;pc=s.pc(sh)[v]
        for i in np.unique(pc):   # beads and buckles stay stiff, cloth bends
            m=pc==i
            if np.ptp(p[m,1])<.075:dz[m]=dz[m].max()
        P[v,2]=p[:,2]+sg*dz;s.e.sh[sh]['done'][v]=True
    def reach(s):
        """how far the trousers reach from the middle of the body, by height (from .6, steps of 1 cm) and direction (steps of 5 degrees)"""
        g=(np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)+1/3)/9;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];L=s.L;Q=np.einsum('ij,fjk->fik',g,L['P'][L['F']]).reshape(-1,3);G=np.zeros((81,72));k=(Q[:,1]>.6)&(Q[:,1]<1.4);Q=Q[k];np.maximum.at(G,(np.round((Q[:,1]-.6)/.01).astype(int),np.round(np.degrees(np.arctan2(Q[:,0],Q[:,2]))/5).astype(int)%72),np.hypot(Q[:,0],Q[:,2]))
        for i in range(len(G)-1):   # above its edge the last row
            if G[i+1].max()<.02:G[i+1]=G[i]
        return np.maximum(G,np.maximum(np.roll(G,1,1),np.roll(G,-1,1)))
    def coat(s,i,H,slim=.55,sh=None,follow=1.06,snug=0,over=None,cone=None,**k):
        """cone: from the height top down it widens evenly, by so many metres a metre at most (a coat without a waist seam). over: up to this height it gives way under what lies on it (else up to top). top: what lies above it stays where it is (below the belt, or the cloth would slide up through it). snug: from this height down close all over, not more and more towards the hem. The skirt of a coat or robe ends at the height H with its hem and border, closer to the body, and lies on the thighs"""
        import capeshort;sh=sh or s.D;e=s.e;k.setdefault('top',(.95 if s.F else 1.0) if sh==s.D else 1.36);k.setdefault('cut',sh==s.D);q=e.sh[sh];n=[b for b in q['bone']];arm=np.array([bool(re.search('Arm|Hand|Finger|Thumb|Index|Wrist|Elbow|Sleeve|Sode|Shoulder|Cuff',b)) or bool(re.search('__S[lr]_',b)) and abs(e.X.get(b,(0,))[0])>.25 and e.X[b][1]>.85 for b in n]);free=(q['W']*arm[q['I']]).sum(1).clip(0,1);capeshort.short(e,sh,i,H,free=free,**k);capeshort.weights(e);s.g._bg=None
        s.tops={**getattr(s,'tops',{}),(sh,i):over or k['top']};s.coats=getattr(s,'coats',[])+[(sh,i)];P=q['P'];v=np.flatnonzero((s.pc(sh)==i)&(free<.3)&(P[:,1]<1.25)&(q['drop']!=9));p=P[v];sv=np.where(p[:,0]>=0,1,-1);t=np.clip((1.25-p[:,1])/(1.25-H),0,1);t=np.clip((snug-p[:,1])/.14,0,1) if snug else t;r=np.hypot(p[:,0],p[:,2]);lim=.175+.035*t;r1=np.where(r>lim,lim+(r-lim)*(1-(1-slim)*t),r);P[v,0]*=r1/np.maximum(r,1e-6);P[v,2]*=r1/np.maximum(r,1e-6);q['done'][v]=True
        s.fall(sh,i,v,H,k['top'],cone=cone)
        w=v[P[v,1]<follow]
        if len(w):s.drape(sh,w)
    def drape(s,sh,v,mid=None):
        """cloth over hips and thighs; mid: these vertices are a bead or plate with its middle there, which moves as a whole. settle() goes over them once more when everything is in its place"""
        q=s.e.sh[sh];W=s.g.cloth(q['P'][v] if mid is None else mid[None]);s.g.hang(sh,v,W if mid is None else {b:np.full(len(v),w[0]) for b,w in W.items()});s.hung=getattr(s,'hung',[])+[(sh,v,mid is not None,q['W'][v].copy(),q['I'][v].copy())]
    @staticmethod
    def taut(T):
        """as reach(), but as a cloth drawn round both legs would lie: straight from thigh to thigh"""
        a=np.radians(np.arange(72)*5.);G=T.copy();b=np.stack([np.sin(a),np.cos(a)],1)
        for j in range(len(T)):
            if T[j].max()<.03:continue
            q=np.array(Polygon(b*np.maximum(T[j],1e-3)[:,None]).convex_hull.exterior.coords);n=q[1:]-q[:-1];n=np.stack([n[:,1],-n[:,0]],1);c=(n*q[:-1]).sum(1);n,c=n*np.sign(c)[:,None],np.abs(c);x=b@n.T;G[j]=np.min(np.where(x>1e-9,c/np.maximum(x,1e-9),9.),1)   # how far a ray gets before it leaves the hull
        return np.maximum(G,T)
    def settle(s,near=.003,keep=.4,rise=.6):
        """last step: behind the thighs shortened skirts lie close on the trousers (what stands off there hangs down beside the seat as a spike when the thigh rises), all layers together by the same way, so that none
        comes through another, and all of them move like the place of the trousers under them. near: distance of the innermost, keep: how much of the depth of folds and layers over it stays"""
        if getattr(s,'p',None) is None or not getattr(s,'hung',None):return
        o=getattr(s,'lie',{});near,keep,rise=o.get('near',near),o.get('keep',keep),o.get('rise',rise)   # an outfit's own values: a.lie=dict(rise=...)
        from scipy import ndimage as nd
        T=s.taut(s.reach());s.g.leg=T;s.g._cl=None;M=gaussian_filter(maximum_filter1d(T,3,axis=0),(1,1),mode=('nearest','wrap'));C=np.full((81,72),9.);L=[]
        for sh,v,one,W,I in s.hung:
            q=s.e.sh[sh];v=v[(np.abs(q['W'][v]-W).max(1)<1e-9)&(q['I'][v]==I).all(1)&(q['drop'][v]!=9)]
            if not len(v):continue
            L.append((sh,v,one));m=np.zeros(len(q['P']),bool);m[v]=True;f=s.e.faces(sh,0);f=f[m[f].all(1)]
            if one or not len(f):continue
            u=np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)/6.;u=u[u.sum(1)<=1];X=np.einsum('ij,fjk->fik',np.c_[u,1-u.sum(1)],q['P'][f]).reshape(-1,3);y=np.round((X[:,1]-.6)/.01).astype(int);k=(y>=0)&(y<81);np.minimum.at(C,(y[k],np.round(np.degrees(np.arctan2(X[k,0],X[k,2]))/5).astype(int)%72),np.hypot(X[k,0],X[k,2]))
        g=C<9;D=np.where(g,np.maximum(C-M-near,0),0);w=gaussian_filter(g.astype(float),(1.5,1.5),mode=('nearest','wrap'));D=gaussian_filter(D,(1.5,1.5),mode=('nearest','wrap'))/np.maximum(w,1e-3)
        a=nd.distance_transform_edt(w<.05,return_indices=True)[1];D=gaussian_filter(nd.minimum_filter(D[a[0],a[1]],(5,3),mode=('nearest','wrap')),(1,1),mode=('nearest','wrap'));G=[np.pad(z,((0,0),(2,2)),mode='wrap') for z in(M,D)];S_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
        def hug(p):
            r=np.hypot(p[:,0],p[:,2]);a=np.degrees(np.arctan2(p[:,0],p[:,2]));at=[np.clip((p[:,1]-.6)/.01,0,80),(a%360)/5+2];R,d=[map_coordinates(z,at,order=1) for z in G];R=R+near;k=S_((np.abs(a)-85)/35)*S_((1.0-p[:,1])/.10);x=r-d*k;x=np.where(x>R,R+(x-R)*(1-k*(1-keep)),x);return np.where(R>near+.03,x,r)/np.maximum(r,1e-6)
        for sh,v,one in L:
            q=s.e.sh[sh];P=q['P'][v]
            if one:c=(P.min(0)+P.max(0))/2;t=hug(c[None])[0];q['P'][v]=P+[c[0]*(t-1),0,c[2]*(t-1)];s.g.hang(sh,v,{b:np.full(len(v),w[0]) for b,w in s.g.cloth((c*[t,1,t])[None]).items()})
            else:
                t=hug(P);d=np.abs(np.degrees(np.arctan2(P[:,0],P[:,2])));P=P*np.c_[t,np.ones(len(t)),t];P[:,1]+=np.clip(.92-P[:,1],0,None)*rise*S_((d-95)/35);q['P'][v]=P   # behind, the hem rises a little: it is what one sits on
                s.g.hang(sh,v,s.g.cloth(P))
            q['done'][v]=True
        s.g._bg=None
    def _seat(s):
        """after settle(), only for outfits that ask for it with a.lie=dict(H=...) right after A(g): what hangs down behind (straps, tabards, shawls; not cape and trousers) lies close on the trousers, before the back edge of the saddle, and ends at the height H, no higher than it must (H=.5: only close, nothing gets shorter). SEAT=.. in the environment tries a height. T: from here down. also=[pieces it takes for something else], off=[pieces that stay], front=[pieces before the saddle horn, which end together at the height HF], under=(parts of names: these shapes lie under all others)"""
        o=getattr(s,'lie',{});H,T,far,gap,keep,wide,also,off,front,HF,under=[o.get(k,v) for k,v in dict(H=float(os.environ.get('SEAT',0))or None,T=1.0 if s.F else 1.04,far=.09,gap=.003,keep=.3,wide=30,also=[],off=[],front=[],HF=.86,under=()).items()]
        off_=H is None;H=H or 0.
        if off_ and not front or getattr(s,'p',None) is None and not o:return
        S_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));M=gaussian_filter(maximum_filter1d(s.taut(s.reach()),3,axis=0),(1,1),mode=('nearest','wrap'));M=np.pad(M,((0,0),(2,2)),mode='wrap')
        at=lambda G,y,a:map_coordinates(G,[np.clip((y-.6)/.01,0,80),(a%360)/5+2],order=1);pol=lambda P:(np.degrees(np.arctan2(P[:,0],P[:,2])),np.hypot(P[:,0],P[:,2]));L=[];small=[];tiny=lambda p:np.ptp(p,axis=0).max()<.10
        for n in [n for n in s.e.sh if 'Mat_Dress' in n and 'Shadow' not in n]:
            q=s.e.sh[n];P=q['P'];pc=s.pc(n);a,r=pol(P);ok=(np.arange(len(P))<len(q['P0']))&(q['drop']!=9);low=np.where(np.isin(pc,also) if n==s.D else False,.45,.60);k=S_((np.abs(a)-(150-wide))/wide);d=r-at(M,P[:,1],a)
            for i in np.unique(pc[ok&(P[:,1]<T+.04)&(P[:,1]>.60)&(k>0)]):
                m=ok&(pc==i);w=m&(P[:,1]<T)&(P[:,1]>low)&(k>.5)
                if w.any() and tiny(P[m]) and P[m,1].max()<(.88 if s.F else .94):small.append((float(np.median(d[w])),n,i,m,k,d,a,r,P[w,1].min()));continue
                if not w.any() or not(n==s.D and i in also) and (d[w].max()>far or P[m,1].max()<(.88 if s.F else .94) or P[m,1].min()<.58):continue   # a stocking or a strap round the leg
                L.append((float(np.median(d[w])),n,i,m,k,d,a,r,P[w,1].min()))
        if L and small:   # scales, beads and buckles at the lower edge of such a cloth go with it
            t=cKDTree(np.concatenate([s.e.sh[x[1]]['P'][x[3]] for x in L if not tiny(s.e.sh[x[1]]['P'][x[3]])]or[np.full((1,3),9.)]));L+=[x for x in small if np.median(t.query(s.e.sh[x[1]]['P'][x[3]])[0])<.03]
        def ras(P,n,m):   # how far out a piece reaches behind, by height and direction
            G=np.zeros((81,72));f=s.e.faces(n,0);f=f[m[f].all(1)]
            if len(f):X=np.einsum('ij,fjk->fik',np.c_[u,1-u.sum(1)],P[f]).reshape(-1,3);A,R=pol(X);y=np.round((X[:,1]-.6)/.01).astype(int);j=(y>=0)&(y<81)&(np.abs(A)>90);np.maximum.at(G,(y[j],np.round(A[j]/5).astype(int)%72),R[j])
            return G
        C=M.copy();u=np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)/6.;u=u[u.sum(1)<=1]
        N=len(L);win=np.zeros(N);V=[ras(s.e.sh[x[1]]['P'],x[1],x[3]) for x in L]
        for p_ in range(N):
            for q_ in range(N):
                c=(V[p_]>0)&(V[q_]>0)
                if c.sum()>2:win[p_]+=np.median((V[p_]-V[q_])[c])>0
                elif L[p_][0]>L[q_][0]:win[p_]+=1
            if any(x in L[p_][1] for x in under):win[p_]=-1
        B=[x for x in L if not tiny(s.e.sh[x[1]]['P'][x[3]]) and x[2] not in off];big=min([x[8] for x in B]+[H]);K=[(cKDTree(s.e.sh[x[1]]['P'][x[3]]),x[8]) for x in B]
        ends=lambda lo:max(lo,min(H+.15*(lo-big),T-.03))   # layers of different length stay steps, less high
        owner=lambda p,lo:min([(np.median(t.query(p)[0]),l) for t,l in K if np.median(t.query(p)[0])<.05],default=(9,lo))[1]   # a scale or a bead moves as the cloth it sits on
        def up(y,lo,end):   # the lower part goes up as it is, with its border and points; what is too long goes away above it, under belt and plates
            g=end-lo;l=T-lo
            if g<.004:return y
            c=min(max(g/.85,.75*l),l);return np.where(T-y>c,y+g,T-(T-y)*(1-g/c))
        for _,n,i,m,k,d,a,r,lo in [L[j] for j in np.argsort(win,kind='stable') if not off_]:   # from the innermost layer to the outermost: each stays over those before it
            q=s.e.sh[n];P=q['P']
            if i not in off and lo<T-.05:
                v=np.flatnonzero(m&(P[:,1]<T)&(P[:,1]>(.45 if n==s.D and i in also else .60))&(k>0));end=ends(lo);z=up(P[v,1],lo,end);y=P[v,1]+(z-P[v,1])*k[v];e=d[v]
                if tiny(P[m]):v=np.flatnonzero(m);e=d[v];c=P[v].mean(0);w=owner(P[v],lo);end=up(c[1],w,ends(w))-c[1]+lo;y=P[v,1]+max(end-lo,0)*float(S_(((abs(np.degrees(np.arctan2(c[0],c[2])))-(150-wide))/wide)))   # a scale, a bead or a buckle keeps its shape
                r1=at(M,y,a[v])+np.where(e>gap,gap+(e-gap)*(1-(1-keep)*k[v]*S_((T-y)/.06)*(lo<.95)),e);g_=np.clip(at(C,y,a[v])+.006-r1,0,.03)*(e>0);G_=np.zeros((81,76));np.maximum.at(G_,(np.clip(np.round((y-.6)/.01),0,80).astype(int),np.round(a[v]%360/5).astype(int)%72+2),g_)
                G_[:,:2]=G_[:,72:74];G_[:,74:]=G_[:,2:4];r1+=at(maximum_filter1d(G_,3,axis=0),y,a[v])*k[v]*(e>0)   # cloth and its lining go out together
                if tiny(P[m]):r1=r[v]+np.median(r1-r[v])
                P[v]=np.c_[P[v,0]*r1/np.maximum(r[v],1e-6),y,P[v,2]*r1/np.maximum(r[v],1e-6)];q['done'][v]=True;z=v[k[v]>.3];s.g.hang(n,z,s.g.cloth(P[z]));print('seat',n[-14:],i,len(v),round(lo,3))
            C=np.maximum(C,np.pad(ras(P,n,m),((0,0),(2,2)),mode='wrap'))
        if front:
            q=s.e.sh[s.D];P=q['P'];a,r=pol(P);k=S_((75-np.abs(a))/25);v=np.flatnonzero((np.arange(len(P))<len(q['P0']))&(q['drop']!=9)&np.isin(s.pc(s.D),front)&(P[:,1]<T)&(k>0));lo=P[v][k[v]>.5][:,1].min()
            if lo<HF:P[v,1]+=(up(P[v,1],lo,HF)-P[v,1])*k[v];q['done'][v]=True;print('front',front,round(lo,3))
        s.g._bg=None
    def rehang(s,ids,sh=None,y=1.06):
        """a tunic that keeps its length but hangs on the bones of what was longer is drawn out to twice its length over a bent thigh: below the height y it follows body and legs"""
        sh=sh or s.D;P=s.e.sh[sh]['P'];v=np.flatnonzero(np.isin(s.pc(sh),ids)&(P[:,1]<y));s.drape(sh,v);s.e.sh[sh]['done'][v]=True;s.coats=getattr(s,'coats',[])+[(sh,i) for i in ids]
    def still(s,sh):return getattr(s,'fixed',{}).get(sh,np.zeros(len(s.e.sh[sh]['P']),bool))
    def isles(s,i,boxes,sh=None):
        """the vertices of the islands on the sheet that belong to the piece i (or a list) and lie wholly inside one of the boxes u0,v0,u1,v1 (pixels of the sheet)"""
        from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];n=len(q['P']);f=np.concatenate([s.e.faces(sh,l) for l in range(len(s.e.S[sh][2]))]);E=np.r_[f[:,:2],f[:,1:]];nu,ix=connected_components(csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),directed=False);u=q['uv']*2048;lo=np.full((nu,2),9e4);hi=np.full((nu,2),-9e4);np.minimum.at(lo,ix,u);np.maximum.at(hi,ix,u);ok=np.zeros(nu,bool)
        for b in boxes:ok|=(lo>=np.array(b[:2])-1).all(1)&(hi<=np.array(b[2:])+1).all(1)
        return np.flatnonzero(ok[ix]&np.isin(s.pc(sh),i))
    def gone(s,i,boxes,sh=None):
        """these islands (linings, folds) of a piece are left out"""
        v=s.isles(i,boxes,sh);assert len(v),'no island in the box';s.e.cover(sh or s.D,v);s.g._bg=None
    def fast(s,i,boxes,sh=None,out=.004):
        """plates that belong to the piece i of a skirt (known by their islands on the sheet, each wholly inside one of the boxes u0,v0,u1,v1) keep their place and shape while the cloth under them gets shorter"""
        from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];n=len(q['P']);f=np.concatenate([s.e.faces(sh,l) for l in range(len(s.e.S[sh][2]))]);E=np.r_[f[:,:2],f[:,1:]];nu,ix=connected_components(csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),directed=False);u=q['uv'];lo=np.full((nu,2),9.);hi=np.full((nu,2),-9.);np.minimum.at(lo,ix,u);np.maximum.at(hi,ix,u)
        ok=np.zeros(nu,bool)
        for b in boxes:ok|=(lo>=b[:2]).all(1)&(hi<=b[2:]).all(1)
        v=np.flatnonzero(ok[ix]&(s.pc(sh)==i));P=q['P0'][v].copy();r=np.hypot(P[:,0],P[:,2]);P[:,[0,2]]*=(1+out/np.maximum(r,.02))[:,None];q['P'][v]=P;q['done'][v]=True;s.fixed=getattr(s,'fixed',{});m=s.fixed.setdefault(sh,np.zeros(n,bool));m[v]=True;s.g._bg=None;return v
    def behind(s,i,v,y,sh=None,gap=.005):
        """the cloth of the piece i goes under the plates v (from fast()) that sit on it, above the height y"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];m=s.pc(sh)==i;m[v]=False;w=np.flatnonzero(m&(P[:,1]>y-.05)&(P[:,1]<1.02));f=s.e.faces(sh,0);f=f[np.isin(f[:,0],v)];u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];X=np.einsum('ij,fjk->fik',np.c_[u,1-u.sum(1)],P[f]).reshape(-1,3)
        A=lambda p:np.c_[np.arctan2(p[:,0],p[:,2])*.16,p[:,1]];T=cKDTree(A(X));d,j=T.query(A(P[w]),k=12);R=np.hypot(X[j][...,0],X[j][...,2]).min(1);k=np.clip((.045-d[:,0])/.03,0,1)*np.clip((P[w,1]-y+.05)/.05,0,1);r=np.hypot(P[w,0],P[w,2]);t=1+(np.minimum((R-gap)/np.maximum(r,1e-6),1)-1)*k;P[w,0]*=t;P[w,2]*=t
        h=np.clip(k*1.6,0,1);m=h>.02;W={b:x[m]*(1-h[m]) for b,x in s.g.cloth(P[w]).items()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+h[m];s.g.hang(sh,w[m],W);q['done'][w]=True;s.g._bg=None   # and moves with them, or it comes through when the thighs rise
    def tier(s,i,boxes,low,k=.7,top=1.0,sh=None,gap=.005,tuck=.08,on=None,hip=False,wide=1.):
        """an apron or shawl that lies on the skirt of the same piece i (its islands on the sheet, each wholly inside one of the boxes u0,v0,u1,v1; first the cloth, then its linings) ends at the height low with its own hem and pattern, k times as high as before; what is too long goes up behind the belt, below the height top. It lies on the skirt. Call it after coat(). boxes None: the whole piece; on: it lies on these pieces instead ('legs': on the trousers, call it after pants(); (shape, pieces): on the trousers and these pieces of another shape); hip: it moves with the hip alone, as an apron before the saddle; wide: how much of its width it keeps at the hem"""
        from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];n=len(q['P']);P0=q['P0'];f=np.concatenate([s.e.faces(sh,l) for l in range(len(s.e.S[sh][2]))]);E=np.r_[f[:,:2],f[:,1:]];nu,ix=connected_components(csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),directed=False);u=q['uv'];lo=np.full((nu,2),9.);hi=np.full((nu,2),-9.);np.minimum.at(lo,ix,u);np.maximum.at(hi,ix,u);mine=np.isin(s.pc(sh),i);boxes=boxes or [(-99,-99,9999,9999)];sel=[mine&((lo>=np.array(b[:2])/2048).all(1)&(hi<=np.array(b[2:])/2048).all(1))[ix] for b in boxes];al=np.any(sel,0);y0=P0[al,1].min()
        for m in sel:assert m.any(),'no island in the box'
        wx=np.zeros(nu);np.maximum.at(wx,ix,np.abs(P0[:,0]));wy=np.full(nu,9.);np.minimum.at(wy,ix,P0[:,1]);wing=((wx>.40)&(wy>.60))[ix]   # sleeves are no skirt to lie on
        w=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;w=w[w.sum(1)<=1];w=np.c_[w,1-w.sum(1)];f=s.e.faces(sh,0)
        def reach(P,k,far,f=f):   # how far these faces reach from the middle, by height and direction
            X=np.einsum('ij,fjk->fik',w,P[f[k]]).reshape(-1,3);X=X[(X[:,1]>.55)&(X[:,1]<1.1)];G=np.full((120,72),0. if far else 9.);(np.maximum if far else np.minimum).at(G,(np.clip((X[:,1]*100).astype(int),0,119),(np.degrees(np.arctan2(X[:,0],X[:,2]))%360/5).astype(int)%72),np.hypot(X[:,0],X[:,2]));G[G>8]=0
            for j in range(118,0,-1):   # below the hem the last row
                e_=G[j]<.02;G[j,e_]=G[j+1,e_]
            for j in range(1,120):e_=G[j]<.02;G[j,e_]=G[j-1,e_]
            for j in range(120):
                g_=np.flatnonzero(G[j]>.02)
                if len(g_):G[j]=np.interp(np.arange(72),np.r_[g_-72,g_,g_+72],np.tile(G[j,g_],3))
            if far:G=maximum_filter1d(maximum_filter1d(G,5,axis=1,mode='wrap'),3,axis=0)
            return np.pad(gaussian_filter(G,(1.2,1.5),mode=('nearest','wrap')),((0,0),(2,2)),mode='wrap')
        A=reach(s.L['P'],slice(None),True,s.L['F']) if on=='legs' or isinstance(on,tuple) else reach(q['P'],(mine if on is None else np.isin(s.pc(sh),on))[f[:,0]]&~al[f[:,0]]&(q['drop'][f]!=9).all(1)&~wing[f[:,0]],True);B=reach(P0,al[f[:,0]],False)
        if isinstance(on,tuple):   # (shape, pieces): on the trousers and on these pieces of another shape
            f2=s.e.faces(on[0],0);q2=s.e.sh[on[0]];A=np.maximum(A,reach(q2['P'],np.isin(s.pc(on[0])[f2[:,0]],on[1])&(q2['drop'][f2]!=9).all(1),True,f2))
        for c,m in enumerate(sel):
            v=np.flatnonzero(m&(P0[:,1]<top));y=P0[v,1];h=low+(y-y0)*k;t0=y0+(top-.02-low)/k;h=np.where(h>top-.02,top-.02+.02*np.clip((y-t0)/max(top-t0,1e-3),0,1),h);a=np.arctan2(P0[v,0],P0[v,2]);at=[h*100-.5,np.degrees(a)%360/5-.5+2];R=map_coordinates(A,at,order=1)+gap-.002*(c>0);r0=map_coordinates(B,at,order=1)-.002*(c>0);z=np.clip((top-h)/tuck,0,1);z=z*z*(3-2*z);r=r0*(1-z)+np.maximum(R,r0*(1-z))*z;c0=np.where(np.abs(a)>np.pi/2,np.pi*np.sign(a),0);a=c0+(a-c0)*np.minimum(1,np.hypot(P0[v,0],P0[v,2])/r)*(1-(1-wide)*np.clip((top-h)/(top-low),0,1));q['P'][v]=np.c_[np.sin(a)*r,h,np.cos(a)*r];s.stiff(v,sh) if hip else s.drape(sh,v);q['done'][v]=True
        s.g._bg=None
    def beads(s,ids,on,k=1.,top=1.0,gap=.004,sh=None):
        """beads, blossoms and plates that hung on a wide skirt lie on the shortened one (its pieces on), each moved as a whole; below the height top the chain hangs k times as deep"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);f=s.e.faces(sh,0);f=f[np.isin(pc[f[:,0]],on)&(q['drop'][f]!=9).all(1)];u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];X=np.einsum('ij,fjk->fik',u,q['P'][f]).reshape(-1,3);G=np.zeros((130,72));np.maximum.at(G,((X[:,1]*100).astype(int).clip(0,129),(np.degrees(np.arctan2(X[:,0],X[:,2]))%360/5).astype(int)%72),np.hypot(X[:,0],X[:,2]))
        G=maximum_filter1d(G,3,axis=1,mode='wrap');lo=np.array([np.flatnonzero(G[:,j]>0).min() if (G[:,j]>0).any() else 0 for j in range(72)])
        for i in ids:
            v=np.flatnonzero(pc==i)
            if not len(v):continue
            P=q['P0'][v];c=(P.min(0)+P.max(0))/2;h=c[1] if c[1]>top else top-(top-c[1])*k;a=np.arctan2(c[0],c[2]);j=int(np.degrees(a)%360/5)%72;r=np.hypot(c[0],c[2]);e_=np.array([np.sin(a),0,np.cos(a)])
            if np.ptp(P[:,1])>.08:   # a plate stood out with the slope of the wide skirt: it is set upright
                w=(P-c)@e_;y=P[:,1]-c[1];t=np.arctan((w*y).sum()/max((y*y).sum(),1e-9))*.85;P=P+(w*np.cos(t)-y*np.sin(t)-w)[:,None]*e_;P[:,1]=c[1]+y*np.cos(t)+w*np.sin(t)
            d=(P@e_).min()-r;R=G[max(int(h*100),lo[j]),j]+gap-d if G[:,j].any() else r;R=R if c[1]<top+.02 else max(r,0);R=R if h<top-.04 else R+(r-R)*np.clip((h-top+.04)/.06,0,1)
            n=np.array([np.sin(a)*R,h,np.cos(a)*R]);q['P'][v]=P-c+n;s.drape(sh,v,n);q['done'][v]=True
        s.g._bg=None
    def stiff(s,v,sh=None):
        """these vertices move with the hip alone"""
        s.g.hang(sh or s.D,v,{'Jnt_C_Hip':np.ones(len(v))})
    def frame(s,ids,at,k=.6,turn=0.,sh=None,bone='Jnt_C_Hip',move=(0.,0.,0.)):
        """a stiff ornament of the hips (metal wing, frame) made smaller round the point it hangs from (x of the side it is on, y, z) and turned outward by so many degrees; it moves with the hip as one, so it keeps its shape"""
        q=s.e.sh[sh or s.D];pc=s.pc(sh)
        for i in ids:
            v=np.flatnonzero(pc==i);P=q['P0'][v];sg=np.sign(P[:,0].mean()) or 1;c=np.array([sg*at[0],at[1],at[2]]);d=(P-c)*k;t=np.radians(turn)*sg;m=np.array([sg*move[0],move[1],move[2]])
            q['P'][v]=np.c_[d[:,0]*np.cos(t)-d[:,1]*np.sin(t),d[:,0]*np.sin(t)+d[:,1]*np.cos(t),d[:,2]]+c+m;s.g.hang(sh or s.D,v,{bone:np.ones(len(v))});q['done'][v]=True
        s.g._bg=None
    def part_front(s,i,keep,x,y,sh=None):
        """the short skirt of the piece i opens in front of the saddle between the lines -x and x, below the height y; keep: the plates on it stay"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];k=(s.pc(sh)==i)&(P[:,1]<y)&(P[:,2]>0)&(np.abs(P[:,0])<x);k[keep]=False;c=k&(np.abs(P[:,0])<x*.72);q['drop'][c]=9;v=np.flatnonzero(k&~c&(q['drop']!=9));P[v,0]=np.where(P[v,0]<0,-x,x);q['done'][v]=True;s.g._bg=None
    def above(s,ids,sh=None,gap=.004,over=None,low=.40,top=1.15):
        """the pieces ids (a tassel, a sash's end) lie over everything they reach across, softly lifted; over: only over these pieces"""
        from scipy import ndimage as nd
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];G=np.zeros((160,120));H=np.full((160,120),9.)
        f=s.e.faces(sh,0);f=f[(q['drop'][f]!=9).all(1)]
        def put(h,G,op):X=np.einsum('ij,fjk->fik',u,q['P'][h]).reshape(-1,3);r=np.hypot(X[:,0],X[:,2]);k=(X[:,1]>low)&(X[:,1]<top);op.at(G,(np.clip((X[k,1]*100).astype(int),0,159),(np.degrees(np.arctan2(X[k,0],X[k,2]))%360/3).astype(int)%120),r[k])
        mine=np.isin(pc[f[:,0]],ids);put(f[~mine] if over is None else f[np.isin(pc[f[:,0]],over)],G,np.maximum);put(f[mine],H,np.minimum);d=np.where((G>0)&(H<9),np.maximum(G+gap-H,0),0);d=np.where(d<.06,d,0);d=nd.maximum_filter(d,(3,3),mode=('nearest','wrap'));d=np.maximum(d,nd.gaussian_filter(d,(1.5,1.5),mode=('nearest','wrap')))
        v=np.flatnonzero(np.isin(pc,ids)&(q['P'][:,1]>low)&(q["P"][:,1]<top));P=q['P'];r=np.hypot(P[v,0],P[v,2]);t=1+d[np.clip((P[v,1]*100).astype(int),0,159),(np.degrees(np.arctan2(P[v,0],P[v,2]))%360/3).astype(int)%120]/np.maximum(r,1e-6);P[v,0]*=t;P[v,2]*=t;q['done'][v]=True;s.g._bg=None
    LEGS={'M1':'CD_018','M2':'CD_095','M3':'CD_026y','M4':'CD_042','M5':'CD_029','CD_348a':'CD_348a','F1':'CD_031','F2':'CD_090y','F3':'CD_090y','CD_113w':'CD_114','CD_022x':'CD_022x'}   # outfits whose bare body has whole legs, by body type (113w has a mesh of its own, which it shares with 114)
    def arms(s,donor,where,fill=False):
        """bare arms, shoulders and chest where the outfit has none because a robe hid them: the skin of the same body type from the donor, at the places where(P) says"""
        return s.thighs(donor=donor,where=where,fill=fill)
    def thighs(s,top=.93,donor=None,where=None,fill=False):
        """bare legs up to the hip in the body's own shape and skin: an outfit with a long skirt has them only as far as they were seen. The skin of the same body type from another outfit (one mesh for all, the same places on the skin's picture) fills what is missing; where both have a point, this outfit's own counts"""
        e=s.e;n=next(k for k in e.sh if 'Mat_Body' in k and 'hadow' not in k);q=e.sh[n];kind=s.g.kind;o=edit(donor or s.LEGS.get(s.g.m) or s.LEGS[kind]);on=next(k for k in o.sh if 'Mat_Body' in k and 'hadow' not in k);w=o.sh[on];f=o.faces(on,0);P=w['P0'];c=P[f].mean(1);hand=o.on(on,'Arm|Hand|Finger|Wrist|Thumb|Elbow');f=f[(c[:,1]<top)&(np.abs(c[:,0])<.3)&(hand[f].max(1)<.1)] if where is None else f[np.stack([where(P[f[:,j]]) for j in range(3)]).all(0)]
        if fill:   # only the triangles that neither the outfit nor an earlier donor has
            H=np.concatenate([q['P0'][e.faces(n,0)].mean(1),*[p.L[0]['P'][p.L[0]['F']].mean(1) for p in s.g.parts if p.name=='arm']]);f=f[cKDTree(H).query(P[f].mean(1))[0]>.004]
        elif where is not None:e.cover(n,np.flatnonzero(where(q['P0'])))   # the whole region from the donor, no patchwork at the elbow
        have=np.unique(e.faces(n,0));leg=(q['P0'][have,1]<1.05)&(e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')[have]<.1) if where is None else where(q['P0'][have]);have=have[leg]
        if where is not None:have=np.intersect1d(have,np.unique(e.faces(n,0)))
        if where is None and getattr(s,'newleg',False):e.cover(n,have[q['P0'][have,1]>.15]);have=have[:0]   # an outfit whose own lower leg has another mesh: the leg comes from the body type, no seam at the knee; the foot in its open sandal stays (it was gone: owner, 2026-12-28)
        key=lambda uv,P_:np.c_[uv*400,np.sign(P_[:,0])*(np.abs(P_[:,0])>.004)*30]
        same=np.zeros(len(P),bool);near=np.zeros(len(P),int)
        if len(have):
            u=np.unique(f);dd,j=cKDTree(key(q['uv'][have],q['P0'][have])).query(key(w['uv'][u],P[u]));ok=dd<.8;same[u]=ok;near[u]=have[j]
            tri={tuple(sorted(t)) for t in np.unique(np.c_[q['P0'].round(4)],axis=0,return_inverse=True)[1].ravel()[e.faces(n,0)]};lab=np.unique(q['P0'].round(4),axis=0,return_inverse=True)[1].ravel();done=same[f].all(1)&np.array([tuple(sorted(lab[near[t]])) in tri for t in f])
            T=np.array(list(tri));E_,c_=np.unique(np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1),axis=0,return_counts=True);in_={tuple(e_) for e_ in E_[c_>1]};g_=lab[near[f]];done|=same[f].all(1)&(sum(np.array([tuple(sorted(t[[a,b]])) in in_ for t in g_]).astype(int) for a,b in((0,1),(1,2),(0,2)))>=2)   # the same four points, split along the other diagonal
            f=f[~done] if where is None else f
        # what the outfit's own shoes, stockings and boots cover stays away: only from the lowest height on at which this outfit shows a whole ring of skin, or from the top of its stockings
        lo=s.legfrom if hasattr(s,'legfrom') else (np.percentile(q['P0'][have,1],99) if len(have) and q['P0'][have,1].max()<.75 else .60 if not len(have) else 0.)
        if where is None:f=f[P[f][:,:,1].max(1)>lo-.05]
        if not len(f):return   # its own legs reach far enough
        G=s.wrapped(P[np.unique(f)]) if where is None else np.zeros((2,130),bool);c=P[f].mean(1);y=np.clip((c[:,1]*100).astype(int),0,129);f=f[~G[(c[:,0]>0).astype(int),y]]
        if not len(f):return
        u,ix=np.unique(f,return_inverse=True);F=ix.reshape(-1,3);N=unpack(np.ascontiguousarray(raw(bytes(o.d),o.S[on][0]['_n0'],o.S[on][1],4)))[0][u];X_=np.where(same[u][:,None],q['P0'][near[u]] if len(have) else P[u],P[u])
        # where this outfit's leg is a little slimmer (made for a boot), the new skin runs into it over 6 cm
        if same[u].any() and same[u].sum()<len(u):
            k=same[u];d_,j=cKDTree(P[u][k]).query(P[u][~k],3);h=1/(d_+1e-4);t=(X_[k]-P[u][k])[j];X_[~k]+=(t*h[:,:,None]).sum(1)/h.sum(1)[:,None]*np.clip(1-d_[:,:1]/.06,0,1)
        W={};nm=w['bone']
        for c_ in range(w['W'].shape[1]):
            for k_ in range(len(u)):
                x=w['W'][u[k_],c_]
                if x>0:W.setdefault(str(nm[w['I'][u[k_],c_]]),np.zeros(len(u)))[k_]+=x
        own=np.flatnonzero(same[u])   # at the seam this outfit's own weights and normals: the two meshes stay together in every pose
        if len(own):
            for b in W:W[b][own]=0
            nq=unpack(np.ascontiguousarray(raw(bytes(e.d),e.S[n][0]['_n0'],e.S[n][1],4)))[0];N[own]=nq[near[u[own]]]
            for c_ in range(q['W'].shape[1]):
                for k_ in own:
                    x=q['W'][near[u[k_]],c_]
                    if x>0:W.setdefault(str(q['bone'][q['I'][near[u[k_]],c_]]),np.zeros(len(u)))[k_]+=x
        for b in list(W):
            if b not in e.pal:
                if where is not None:print('  skin: joint missing here',b,round(float(W[b].sum()),1))
                t='Jnt_C_Hip' if not b[4] in 'LR' or 'Hip' in b else 'Jnt_%s_%s'%(b[4],'Leg1' if 'Leg1' in b else 'Leg2');W[t]=W.get(t,np.zeros(len(u)))+W.pop(b)
        for r in (s.g.parts if fill else ()):   # along the seam to an earlier donor's skin: its places, normals and joints
            if r.name=='arm':
                l=r.L[0];d_,j=cKDTree(l['P']).query(X_);k=np.flatnonzero(d_<.002);X_=np.array(X_);X_[k]=l['P'][j[k]];N[k]=l['N'][j[k]]
                for b in set(W)|set(l['W']):W[b]=W.get(b,np.zeros(len(u)));W[b][k]=l['W'].get(b,np.zeros(len(l['P'])))[j[k]]
        p=Part('thigh' if where is None else 'arm',[dict(P=X_,N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),uv=w['uv'][u],F=F,W=W)]*4);p.home=n;p.src=(o,on,u);p.shade=True;s.g.parts.append(p);s.g._bg=None;return p
    def wrapped(s,X,over=2):
        """at which heights (cm) of each leg the outfit's own stockings, boots, greaves or wraps go all the way round it: no new skin there but the last `over` cm under their edge. X: points of the legs"""
        C_=np.zeros((2,130,24),bool);u=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2)/4.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];C=np.zeros((2,130,2));R=np.zeros((2,130))
        for k in(0,1):
            p=X[(X[:,0]>0)==k];y=p[:,1]*100
            for j in range(130):
                m=np.abs(y-j-.5)<2.5
                if m.sum()>5:C[k,j]=(p[m][:,[0,2]].min(0)+p[m][:,[0,2]].max(0))/2;R[k,j]=np.ptp(p[m][:,[0,2]],axis=0).max()/2
        for sh in s.e.sh:
            if 'hadow' in sh or 'Body' in sh or 'Gradation' in sh:continue
            q=s.e.sh[sh];pc=s.pc(sh);P=q['P0'];leg=s.e.on(sh,'Leg|Knee|Foot|Toe');F=s.e.faces(sh,0);F=F[(q['drop'][F]!=9).all(1)]
            for i in range(pc.max()+1):
                m=pc==i
                if not m.any() or leg[m].mean()<.6 or P[m,1].min()>.85:continue
                Q=np.einsum('ij,fjk->fik',u,P[F[pc[F[:,0]]==i]]).reshape(-1,3);j=(Q[:,1]*100).astype(int);z=(j>=0)&(j<130);Q,j=Q[z],j[z];k=(Q[:,0]>0).astype(int);d=Q[:,[0,2]]-C[k,j];r=np.hypot(d[:,0],d[:,1]);z=r<R[k,j]+.03;a=(np.degrees(np.arctan2(d[:,0],d[:,1]))%360/15).astype(int);H=np.zeros((2,130,24),bool);H[k[z],j[z],a[z]]=True;C_|=H
        from scipy.ndimage import binary_closing
        G=np.stack([binary_closing(np.pad(x.mean(1)>.6,9),np.ones(9))[9:-9] for x in C_])   # greaves over a stocking, several plates together; a gap of some centimetres between two of them is covered in the outfit too
        for k in(0,1):   # the uppermost centimetres stay under the edge
            e=G[k].copy()
            for j in range(over):e[:-1]&=e[1:]
            G[k]=e
        return G
    def shorts(s,f,hem=.775,top=1.02,decos=(),res=(1100,640),**k):
        """riding shorts under a skirt, in a cloth of the outfit"""
        s.g.late=[];s.thighs(hem+.05);k.setdefault('ease',lambda y,a,o:.0028+(np.clip(o,.003,.009)-.0028)*np.clip((y-hem-.02)/.06,0,1)+.0035*np.clip((y-top+.07)/.04,0,1))
        for sh in s.e.sh:   # the dark that fills a long skirt from inside
            if 'Gradation' in sh:s.e.cover(sh,np.arange(len(s.e.sh[sh]['P'])))
        p=s.pants('tight',f,top=top,hem=hem,res=res,decos=list(decos),bare=(hem+.045,top-.045),**{'least':.003,'most':.0125,**k});return p   # the skin goes on 4.5 cm under the cloth, as in the game's own outfits: ending at the hem it left a hole as soon as the thigh was raised (owner, 2026-12-28: "why are some thighs dented")
    def briefs(s):
        """what is worn under a skirt goes where trousers take its place: nothing of it can show at the crotch"""
        for sh in s.e.sh:
            if 'hadow' in sh or 'Body' in sh or 'Gradation' in sh:continue
            pc=s.pc(sh);P=s.e.sh[sh]['P0'];ids=[]
            for i in range(pc.max()+1):
                q=P[pc==i]
                if len(q)<300:continue
                a,b=q.min(0),q.max(0)
                if abs(a[0]+b[0])<.03 and .26<b[0]-a[0]<.38 and .79<a[1]<.845 and .95<b[1]<1.10 and .16<b[2]-a[2]<.24:ids.append(i)
            if ids:s.drop(ids,sh)
    def layers(s,gap=.006,reach=.12):
        """shortened skirts that lie over one another in the outfit keep their order: per eighth of the way round, the one that was inside stays inside"""
        g=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;g=g[g.sum(1)<=1];g=np.c_[g,1-g.sum(1)]
        def grid(q,f,P):
            X=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);r=np.hypot(X[:,0],X[:,2]);a=(np.degrees(np.arctan2(X[:,0],X[:,2]))%360/5).astype(int)%72;y=np.clip((X[:,1]*100).astype(int),0,159);k=X[:,1]<1.2;G=np.full((160,72),9.);H=np.zeros((160,72));np.minimum.at(G,(y[k],a[k]),r[k]);np.maximum.at(H,(y[k],a[k]),r[k]);return G,H
        C=[]
        for sh,i in dict.fromkeys(getattr(s,'coats',[])):
            q=s.e.sh[sh];f=s.e.faces(sh,0);f=f[(s.pc(sh)[f[:,0]]==i)&(q['drop'][f]!=9).all(1)];C.append((sh,i,q,f,grid(q,f,q['P0'])))
        for a in range(len(C)):
            for b in range(len(C)):
                if a==b:continue
                (_,_,qo,fo,(Go,Ho)),(sh,i,qi,fi,(Gi,Hi))=C[a],C[b];both=(Go<9)&(Gi<9);S=np.zeros(72,bool)
                for k in range(8):
                    c=both[:,k*9:k*9+9]
                    if c.sum()>12 and np.median(((Go+Ho-Gi-Hi)/2)[:,k*9:k*9+9][c])>.0015:S[k*9:k*9+9]=True
                if not S.any():continue
                G=grid(qo,fo,qo['P'])[0];G=np.min([np.roll(G,x,1) for x in(-1,0,1)],0);G=np.minimum(G,np.minimum(np.pad(G[1:],((0,1),(0,0)),constant_values=9.),np.pad(G[:-1],((1,0),(0,0)),constant_values=9.)))
                v=np.unique(fi);P=qi['P'];r=np.hypot(P[v,0],P[v,2]);d=(np.degrees(np.arctan2(P[v,0],P[v,2]))%360/5).astype(int)%72;y=np.clip((P[v,1]*100).astype(int),0,159);R=G[y,d]-gap;k=S[d]&(G[y,d]<9)&(r>R)&(r<R+reach)&(P[v,1]<min(s.tops.get((sh,i),1.15),1.15)+.02)&~s.still(sh)[v];t=R[k]/np.maximum(r[k],1e-6);P[v[k],0]*=t;P[v[k],2]*=t;qi['done'][v[k]]=True
        s.beneath([(sh,i) for sh,i,*_ in C],reach=getattr(s,'deep',.035));s.g._bg=None
    def beneath(s,coats,gap=.004,reach=.035):
        """what lay over a skirt in the outfit (tabs, plates, pendants, a sash) lies over the shortened one too: the skirt gives way softly under it"""
        from scipy import ndimage as nd
        u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)]
        def grid(P,f,out):
            X=np.einsum('ij,fjk->fik',u,P[f]).reshape(-1,3);r=np.hypot(X[:,0],X[:,2]);a=(np.degrees(np.arctan2(X[:,0],X[:,2]))%360/3).astype(int)%120;y=np.clip((X[:,1]*100).astype(int),0,159);G=np.full((160,120),0. if out else 9.);(np.maximum if out else np.minimum).at(G,(y,a),r);return G
        for sh,i in coats:
            q=s.e.sh[sh];f=s.e.faces(sh,0);f=f[(s.pc(sh)[f[:,0]]==i)&(q['drop'][f]!=9).all(1)]
            if not len(f):continue
            fx=s.still(sh);hard=f[fx[f].all(1)];f=f[~fx[f].any(1)]   # plates of the skirt itself that keep their place (fast)
            was=grid(q['P0'],f,True);v=np.unique(f);P=q['P'];y=np.clip((P[v,1]*100).astype(int),0,159);a=(np.degrees(np.arctan2(P[v,0],P[v,2]))%360/3).astype(int)%120;r=np.hypot(P[v,0],P[v,2]);need=np.zeros((160,120));now=grid(P,f,True)
            for n,o in s.e.sh.items():
                if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
                pc=s.pc(n);F=s.e.faces(n,0);F=F[(o['drop'][F]!=9).all(1)]
                for k in range(pc.max()+1):
                    if (n,k) in coats and not((n,k)==(sh,i) and len(hard)):continue
                    h=hard if (n,k)==(sh,i) else F[pc[F[:,0]]==k]
                    if len(h)<8 or o['P'][h][...,1].max()<.60 or o['P'][h][...,1].min()>1.15:continue
                    g0=grid(o['P0'],h,False);both=(g0<9)&(was>0)
                    if both.sum()<4 or np.median((g0-was)[both])<.0008 or np.median((g0-was)[both])>max(.06,reach):continue
                    g1=nd.minimum_filter(grid(o['P'],h,False),(3,3),mode=('nearest','wrap'));d=now-(g1-gap);need=np.maximum(need,np.where((g1<9)&(now>0)&(d>0)&(d<reach),d,0))
            if need.max()<=0:continue
            need=nd.maximum_filter(need,(3,3),mode=('nearest','wrap'));need=np.maximum(need,nd.gaussian_filter(need,(1.2,1.5),mode=('nearest','wrap')));k=(P[v,1]<min(s.tops.get((sh,i),1.15),1.15)+.02)&~s.still(sh)[v];t=(r-need[y,a])/np.maximum(r,1e-6);t=np.where(k,t,1);P[v,0]*=t;P[v,2]*=t;q['done'][v]=True
    def fall(s,sh,i,v,H,top,give=.030,cone=None):
        """a shortened skirt hangs no wider at any height than the long one did there (its wide lower part has moved up and would stand out as a roll round the hip); give: so much wider at the hem"""
        from scipy import ndimage as nd
        q=s.e.sh[sh];f=s.e.faces(sh,0);f=f[s.pc(sh)[f[:,0]]==i];u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)]
        def grid(P):
            X=np.einsum('ij,fjk->fik',u,P[f]).reshape(-1,3);r=np.hypot(X[:,0],X[:,2]);a=(np.degrees(np.arctan2(X[:,0],X[:,2]))%360/5).astype(int)%72;y=np.clip((X[:,1]*100).astype(int),0,159);G=np.zeros((160,72));np.maximum.at(G,(y,a),r);return G
        A=grid(q['P0']);B=grid(q['P']);y=np.arange(160)/100.+.005;t=np.clip((top-y)/max(top-H,.05),0,1)[:,None];cap=nd.gaussian_filter(nd.maximum_filter(A,(3,5),mode=('nearest','wrap')),(1,1.5),mode=('nearest','wrap'))+.004+give*t**1.5
        if cone:
            f=f[np.isin(f,v).all(1)];B=grid(q['P']);j=int(round(top*100));w=np.max(B[j-1:j+4],0);w=np.where(w>0,w,np.median(w[w>0]));w=nd.gaussian_filter1d(w,2,mode='wrap');cap=np.minimum(cap,w[None]+cone*np.clip(top-y,0,None)[:,None])
        k=np.where((A>0)&(B>cap),cap/np.maximum(B,1e-6),1.);k[(y>top+.02)]=1;k=np.minimum(nd.minimum_filter(k,(3,3),mode=('nearest','wrap')),1);k=nd.gaussian_filter(k,(1.5,1.5),mode=('nearest','wrap'));P=q['P'];a=np.degrees(np.arctan2(P[v,0],P[v,2]))%360/5-.5;w=map_coordinates(np.pad(k,((0,0),(2,2)),mode='wrap'),[P[v,1]*100-.5,a+2],order=1,mode='nearest');P[v,0]*=w;P[v,2]*=w;q['done'][v]=True
    def ready(s,but=(),keep=()):
        """keep: belts and what sits on them, which stay where the outfit has them, over the shortened skirt (the version before had them closer to the body, for its trousers without a skirt). Everything but the shapes' pieces in but {shape: ids} stands as in the rider version before: capes, sleeves, swords and pouches clear of the saddles"""
        for n in s.e.sh:
            if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
            k=next((v for q,v in dict(but).items() if s.e.named(q)[0]==n),());k=[*k,*(keep if n==s.D else ())];ids=[i for i in range(s.pc(n).max()+1) if i not in k]
            if ids:s.g.ready(n,ids)
    # painting on trousers
    def seam(s,a0,a1=None,y0=1.05,y1=.42,ink=(40,34,40),mm=1.1):
        y=np.linspace(y0,y1,30);t=(y0-y)/(y0-y1);a1=a0 if a1 is None else a1;return lambda c:c.groove(c.line(np.c_[a0+(a1-a0)*np.sin(t*np.pi/2),y],mm),.7,ink)
    def stripe(s,a,mm,f,y0=1.05,y1=.42,a1=None,up=1.2,ink=None,edge=None):
        """a band sewn down the leg; edge=(mm, fabric): bound on both sides"""
        y=np.linspace(y0,y1,30);t=(y0-y)/(y0-y1);L=np.c_[a+((a if a1 is None else a1)-a)*np.sin(t*np.pi/2),y]
        def d(c):
            if edge:m=c.line(L,mm+2*edge[0]);c.put(m,edge[1],up=up,ao=.5,aomm=4);c.ink(m,1.1,ink or dark(edge[1]))
            m=c.line(L,mm);c.put(m,f,up=.5 if edge else up,ao=0 if edge else .5,aomm=4);c.ink(m,1.,ink or dark(f))
        return d
    def ring(s,y,mm,f,up=1.4,ink=None):
        def d(c):m=c.line([(-120,y),(300,y)],mm);c.put(m,f,up=up,ao=.5,aomm=4);c.ink(m,1.1,ink or dark(f))
        return d
    def frieze(s,cut_,y0,y1,mu=None,n=None,r=.080,phase=0.,relief=1.,k=1.,mirror=False):
        """a border of the outfit's own cloth runs round the leg: repeated as often as its shape asks; mirror: every other time turned over, so that a picture whose ends differ meets itself"""
        h,w=cut_.shape[:2];deg=(y0-y1)*w/h/r*57.3;n=n or max(1,int(round(360/deg)));u=360/n
        def d(c):
            for i in range(-1,n+1):
                a=-90+phase+u*i
                if a+u>-104 and a<284:x0,x1=(a+u,a) if mirror and i%2 else (a,a+u);c.stamp(cut_,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],mu=mu,relief=relief,k=k)
        return d
    def emblem(s,cut_,a,y,h,mu=None,r=.085,up=.6,relief=1.,k=1.):
        w=h*cut_.shape[1]/cut_.shape[0]/r*57.3/2;return lambda c:c.stamp(cut_,[(a-w,y+h/2),(a+w,y+h/2),(a+w,y-h/2),(a-w,y-h/2)],mu=mu,up=up,relief=relief,k=k)
    def teeth(s,n,y0,y1,yb,f,ink=None,up=.6,phase=0.):
        """a zigzag field: points at y0, valleys at y1, down to yb"""
        z=[(-120+phase+180/n*i,y0 if i%2 else y1) for i in range(int(440/(180/n))+1)]
        def d(c):m=c.poly(z+[(330,yb),(-120,yb)]);c.put(m,f,up=up);c.ink(m,1.3,ink or dark(f))
        return d
    def zig(s,n,y0,y1,mm,f,up=.8,phase=0.):
        z=[(-120+phase+180/n*i,y0 if i%2 else y1) for i in range(int(440/(180/n))+1)]
        def d(c):m=c.line(z,mm);c.put(m,f,up=up);c.ink(m,1.,dark(f))
        return d
    def field(s,pts,f,edge=None,up=.6,ink=None):
        """a piece of other cloth sewn in; pts (direction, height); edge=(mm, fabric)"""
        def d(c):
            m=c.poly(pts);c.put(m,f,up=up,ao=.5,aomm=4);c.ink(m,1.2,ink or dark(f))
            if edge:b=c.line(pts,edge[0],True);c.put(b,edge[1],up=1.,ao=.4,aomm=3);c.ink(b,1.,dark(edge[1]))
        return d
    def lace(s,a,y0,y1,w,rib,bind,ground,n=6,mm=8):
        """an open side, bound, with ribbons crossing over it"""
        W=lambda y:w*(.62+.38*np.sin(np.clip((y-y1)/(y0-y1),0,1)*np.pi))
        def d(c):
            y=np.linspace(y0,y1,40);L,R=np.c_[a-W(y),y],np.c_[a+W(y),y];m=c.poly(np.r_[L,R[::-1]]);c.put(m,ground,up=-1.)
            for q in(L,R):b=c.line(q,6.5);c.put(b,bind,up=1.4,ao=.5,aomm=3);c.ink(b,1.1,dark(bind))
            ys=np.linspace(y0-.015,y1+.012,n+1)
            for i in range(n):
                for k in(1,-1):m=c.line([(a-k*(W(ys[i])+1),ys[i]),(a+k*(W(ys[i+1])+1),ys[i+1])],mm);c.put(m,rib,up=1.3,ao=.6,aomm=3);c.ink(m,1.1,dark(rib))
            for v in ys:m=c.dots([(a-W(v)-1,v),(a+W(v)+1,v)],3.4);c.put(m,bind.dyed(k=1.12),up=1.);c.ink(m,.9,dark(bind))
        return d
    def studs(s,pts,mm,f):
        def d(c):m=c.dots(pts,mm);c.put(m,f,up=2.,ao=.5,aomm=3);c.ink(m,1.,dark(f))
        return d
    def quilt(s,n,y0,y1,ink,a0=-90,a1=270):
        """crossing seams, padded between"""
        def d(c):
            u=(a1-a0)/n
            for i in range(-n,2*n):
                for k in(1,-1):
                    p=np.array([(a0+u*i,y0),(a0+u*i+k*(y0-y1)/.085*57.3*.6,y1)]);t=np.linspace(0,1,40)[:,None];l=p[0]+(p[1]-p[0])*t;l=l[(l[:,0]>a0)&(l[:,0]<a1)]
                    if len(l)>1:c.groove(c.line(l,1.),.9,ink)
        return d
    def pick(s,x0,y0,x1,y1,x=None,y=None):
        """one ornament from the sheet alone, by the outline it has in the outfit's own map: the island round the middle of the rectangle (or round x,y)"""
        if not hasattr(s,'_isl'):
            m=np.zeros((S,S),np.uint8)
            for n,q in s.e.sh.items():
                if 'Body' in n or 'hadow' in n or 'Gradation' in n or n.split('__')[-1] not in('Mat_Dress','Mat_Far'):continue
                f=s.e.faces(n,0);cv2.fillPoly(m,[],1);t=np.round(q['uv'][f]*S*16).astype(np.int32)
                for k in t:cv2.fillConvexPoly(m,k,1,cv2.LINE_8,4)
            s._isl=cv2.connectedComponents(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)))[1]
        l=s._isl[y0:y1,x0:x1];h,w=l.shape;b=l[h//3:h-h//3,w//3:w-w//3] if x is None else l[max(y-y0-6,0):y-y0+7,max(x-x0-6,0):x-x0+7];k=np.bincount(b[b>0]).argmax();m=(l==k).astype(np.float32);ys,xs=np.nonzero(l==k);q=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1);c=s.g.cut(x0,y0,x1,y1);o=(np.array(c)*m[...,None])[q].view(type(c));o.nm=(c.nm*m[...,None])[q];return o
    def lines(s,x0,y0,x1,y1,tol=30,soft=20,at=0):
        """a pattern without its ground: the colour of the rectangle's upper edge (at=0) or of its lower edge (at=1) becomes clear"""
        p=pictures(s.g.m)['BC'][y0:y1,x0:x1,:3];return s.g.cut(x0,y0,x1,y1,key=tuple(np.median((p[-4:] if at else p[:4]).reshape(-1,3),0)),tol=tol,soft=soft)
    def shape(s,poly):
        """an ornament cut out along its outline: poly = its corners on the sheet"""
        q=np.array(poly,float);x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2;m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4);c=s.g.cut(x0,y0,x1,y1);m=(m/255.)[...,None].astype(np.float32);o=(np.array(c)*m).view(type(c));o.nm=c.nm*m;return o
    def vivid(s,x0,y0,x1,y1,th=34,soft=14):
        """an ornament in colour on pale cloth, without the shadows of the cloth: what has colour stays"""
        c=s.g.cut(x0,y0,x1,y1);p=np.asarray(pictures(s.g.m)['BC'][y0:y1,x0:x1,:3],np.float32);m=np.clip((p.max(2)-p.min(2)-th)/soft,0,1)[...,None];o=(np.array(c)*m).view(type(c));o.nm=c.nm*m;return o
    def straight(s,line,up,down):
        """a border that runs in a curve on the sheet, made straight: line = points along it, up and down = how many pixels it reaches above and below the line"""
        q=np.array(line,float);x=np.arange(int(q[0,0]),int(q[-1,0])+1);y=np.interp(x,q[:,0],q[:,1]);k=max(int(np.diff(q[:,0]).min())//3,1);z=np.pad(y,k,mode='edge');y=np.convolve(z,np.ones(2*k+1)/(2*k+1),'valid');r=np.arange(-up,down+1);mx=np.repeat(x[None].astype(np.float32),len(r),0);my=(y[None]+r[:,None]).astype(np.float32)
        c=s.g.cut(0,int(y.min()-up)-2,int(x[-1])+3,int(y.max()+down)+4);my-=int(y.min()-up)-2;o=cv2.remap(np.array(c).astype(np.float32),mx,my,cv2.INTER_LINEAR).view(type(c));o.nm=cv2.remap(np.asarray(c.nm).astype(np.float32),mx,my,cv2.INTER_LINEAR);return o
    @staticmethod
    def turn(c,k=1):
        """a cut turned k quarters clockwise, for what lies on its side on the sheet"""
        n=np.rot90(c.nm,-k).copy();o=np.rot90(np.asarray(c),-k).copy().view(type(c))
        for _ in range(k%4):n=np.dstack([n[...,1],-n[...,0],*[n[...,i] for i in range(2,n.shape[2])]])
        o.nm=n;return o
    def over(s,ids,sh=None):
        """pieces that lie over the panels (belt, buckle, chain), not under them"""
        s.g.belt={**getattr(s.g,'belt',{}),sh or s.D:list(ids)};s.g._bg=None
    def band(s,w0,w1,y0,y1,f,edge=None,up=1.,at=0,out=.009):
        """a strip down a boot; w0, w1: half its width in metres above and below (the shin lies close to the leg's axis, so directions alone would narrow it)"""
        yy=np.linspace(y0,y1,24);w=np.linspace(w0,w1,24);R=np.array([skin(s.g.kind,np.array([v]),np.array([float(at)]))[0] for v in yy])+out;R=np.polyval(np.polyfit(yy,R,2),yy);t=np.degrees(np.arcsin(np.clip(w/R,0,.96)));return s.field(np.r_[np.c_[at-t,yy],np.c_[at+t,yy][::-1]],f,edge,up)
    def grad(s,f,y0,y1,k=1.):
        """another colour from the height y0, full at y1, as cloth dyed in two colours"""
        def d(c):y=c.P(np.array([[0,y0],[0,y1]]))[:,1];t=np.clip((np.arange(c.h)-y[0])/(y[1]-y[0]),0,1);t=t*t*(3-2*t)*k;c.put(np.broadcast_to(t[:,None],(c.h,c.w)).astype(np.float32).copy(),f)
        return d
    def motif(s,cut_,n,y,h,mu=None,r=.085,phase=0.,relief=1.,up=.4):
        """a motif n times round the leg"""
        E=[s.emblem(cut_,-90+phase+360/n*i,y,h,mu,r,up,relief) for i in range(-1,n+1)]
        def d(c):
            for q in E:q(c)
        return d
    def drops(s,f,ink,tan,y0,y1,n=7,edge=None):
        """a border of the kind of CD_047's tunic: tongues of light cloth on a band, a drop with a red outline under each"""
        u=360/n;h=y0-y1
        def d(c):
            m=c.poly([(-125,y0),(305,y0),(305,y1),(-125,y1)]);c.put(m,f,up=.6);c.ink(m,1.2,dark(f))
            for i in range(-1,n+2):
                a=-90+u*i;t=np.linspace(np.pi,2*np.pi,15);w=u*.36
                k=c.poly(np.r_[[(a-w,y0+.002)],np.c_[a+w*np.cos(t),y0-.30*h+.20*h*np.sin(t)],[(a+w,y0+.002)]]);c.put(k,tan,up=.6);c.ink(k,1.,dark(tan))
                b=a+u/2;t=np.linspace(-.25*np.pi,1.25*np.pi,17);q=np.r_[[(b,y1+.62*h)],np.c_[b+u*.13*np.cos(-t),y1+.27*h+.13*h*np.sin(-t)]];k=c.poly(q);c.put(k,tan,up=.8);l=c.line(q,2.6,True);c.put(l,ink,up=.4)
        return d
    def meander(s,n,y0,y1,mm,f,up=.7,phase=0.):
        """a line going up and down in squares"""
        u=360/n;z=[]
        for i in range(-1,n+2):a=-90+phase+u*i;z+=[(a,y1),(a,y0),(a+u/2,y0),(a+u/2,y1)]
        def d(c):m=c.line(z,mm);c.put(m,f,up=up);c.ink(m,1.,dark(f))
        return d
    def patch(s,a,y,w,h,f,ink):
        """a mended place: a square of cloth on its corner, held with stitches"""
        P=np.array([(a,y+h),(a+w,y),(a,y-h),(a-w,y)],float)
        def d(c):
            m=c.poly(P);c.put(m,f,up=.8,ao=.4,aomm=3);c.ink(m,1.2,ink)
            for i in range(4):
                p,q=P[i],P[(i+1)%4]
                for t in(.2,.4,.6,.8):b=p+(q-p)*t;o=(b-np.array([a,y]))*.16;l=c.line([b-o,b+o],1.5);c.ink(l,1.4,ink)
        return d
    def lozenges(s,n,y,h,mm,f,rows=3,phase=0.,up=.6):
        """nested lozenges round the leg, each half as high again inside the other"""
        u=360/n
        def d(c):
            for i in range(-1,n+1):
                a=-90+phase+u*(i+.5)
                for k in range(rows):
                    t=1-k/rows;w=u*.46*t;q=[(a,y+h/2*t),(a+w,y),(a,y-h/2*t),(a-w,y)];m=c.poly(q) if k==rows-1 else c.line(q,mm,True);c.put(m,f,up=up);c.ink(m,.9,dark(f))
        return d
    def pleats(s,n,y0,y1,ink):
        def d(c):
            for i in range(n):a=-90+360*i/n;c.groove(c.line([(a,y0),(a+3,(y0+y1)/2),(a+1,y1+.012*(i%2))],1.5),.55,ink)
        return d
    def flower(s,x,y,r,f,ink=None,n=5,turn=0.,R=.21,up=1.4):
        """a flower with pointed petals; r its half size in metres, R the distance of the cloth from the axis"""
        t=np.radians(turn+np.arange(0,360,3.));u=(t*n/2/np.pi)%1;q=r*(.30+.70*np.sin(np.pi*u)**.8*np.where(u<.5,1,1));k=57.3/R;l=np.c_[x+q*np.sin(t)*k,y+q*np.cos(t)]
        def d(c):
            m=c.poly(l);c.put(m,f,up=up,ao=.5,aomm=4);c.ink(m,1.1,ink or dark(f))
            for i in range(n):a=np.radians(turn+360/n*(i+.5));c.groove(c.line([(x+.2*r*np.sin(a)*k,y+.2*r*np.cos(a)),(x+.7*r*np.sin(a)*k,y+.7*r*np.cos(a))],1.),.6,ink or dark(f))
        return d
    def fringe(s,n,y0,y1,f,ink=None):
        """threads hanging along a hem"""
        def d(c):
            m=c.poly([(-120,y0),(300,y0),(300,y1),(-120,y1)]);c.put(m,f,up=.6);c.ink(m,1.1,ink or dark(f))
            for i in range(n):a=-120+420/n*(i+.5);c.groove(c.line([(a,y0),(a+.6*(i%2),y1)],1.1),.8,ink or dark(f))
        return d
    def shade(s):
        return lambda c:c.shade(np.clip(-c.fold[1],0,1)*.45+np.clip(np.abs(c.fold[0])-.1,0,1)*.35)
    def pants(s,style,f,top=1.09,hem=.42,decos=(),folds=None,least=.004,most=None,tuck=1.0,under=(),gap=.007,bare=None,ease=None,close=None,flare=0,res=(1100,1500)):
        """under: pieces of the outfit (boots, greaves) the legs go into; close: below this height the cloth lies on the skin (open boots, laces over it), or (height, metres off the skin); flare: metres the free hem stands off (over a sock of the outfit)"""
        g=s.g;d,p,r=STYLE[g.sex][style] if isinstance(style,str) else style;assert hem>=r-1e-6,(style,'reaches down to',r);s.style=style=style if isinstance(style,str) else 'baggy';top=top-(0 if g.sex=='M' else .03);most=most or EASE[style]
        def draw(c):
            s.shade()(c)
            for q in decos:q(c)
        k_=1.45 if style=='baggy' and not s.F else 1.;E=ease or (lambda y,a,o:np.clip(o*k_+(.004 if k_>1 else 0),least,most)*np.where(y<hem+.05,(.55 if under else .95)+(.45 if under else .05)*np.clip((y-hem)/.05,0,1),1.)+(0 if under else .003*np.clip((hem+.07-y)/.05,0,1)))
        E0=E
        close,on=close if isinstance(close,tuple) else (close,.0015)
        if close:E=lambda y,a,o:np.where(y<close+.03,on+(np.asarray(E0(y,a,o))-on)*np.clip((y-close)/.03,0,1),E0(y,a,o))
        if flare:E=lambda y,a,o:E0(y,a,o)+flare*np.clip((hem+.07-y)/.05,0,1)
        q=g.trousers(d,p,top,hem,draw,res=res,fabric=f,folds=dict(tight=.35).get(style,.8) if folds is None else folds,ease=E,calm=dict(tight=3,baggy=20).get(style,14));s.tone(q);g.bare(*(bare or (hem+.004,top-.045)))
        s.layers();s.briefs()
        if under:g.inside(q,s.D,list(under),gap=.003)
        for sh,i in getattr(s,'coats',[]):g.inside(q,sh,[i],gap=.010,wide=2)
        g.tuck(q,tuck-(0 if g.sex=='M' else .03),gap);s.p=q;q.hem=hem;s.L=q.L[0];return q
    def legs(s,ids,sh=None,style='tight'):
        """the outfit has trousers or stockings of its own under the skirt: these stay, and the panels lie on them"""
        sh=sh or s.D;s.g.stiff=getattr(s.g,'stiff',set())|{(sh,int(j)) for j in np.ravel(ids)};q=s.e.sh[sh];f=s.e.faces(sh,0);s.p=None;f=f[np.isin(s.pc(sh)[f[:,0]],ids)];u,k=np.unique(f,return_inverse=True);s.L=dict(P=q['P'][u],F=k.reshape(-1,3));s.style=style;s.g._grid(s.L)
    # panels
    @staticmethod
    def outline(kind,w,y0,y1,w1=None):
        """w: half the width above, w1 below"""
        w1=w if w1 is None else w1;t=np.linspace(0,1,14)
        if kind=='point':r=[(w,y0),(w1,y1+w1*.95),(0,y1)]
        elif kind=='square':r=[(w,y0),(w1,y1),(0,y1)]
        elif kind=='round':r=[(w,y0)]+[(w1*np.cos(a),y1+min(w1,(y0-y1)*.8)*(1-np.sin(a))) for a in np.linspace(0,np.pi/2,12)]
        elif kind=='disc':r=[(w*np.sin(q),(y0-w)+w*np.cos(q)) for q in np.linspace(0,np.pi,17)];r[0]=(1e-4,y0);r[-1]=(0,y0-2*w)
        elif kind=='leaf':r=[(max(w*np.sqrt(max(1-x**2.2,0))*(1-.35*x),1e-4)+(w1-w)*np.sin(x*np.pi),y0+(y1-y0)*x) for x in t]
        elif kind=='swallow':r=[(w,y0),(w1,y1),(0,y1+w1*.9)]
        elif kind=='shield':r=[(w,y0),(w1,y0+(y1-y0)*.55)]+[(w1*np.cos(a)**.8,y0+(y1-y0)*(.55+.45*np.sin(a))) for a in np.linspace(.15,np.pi/2,9)]
        elif kind=='spade':r=[(w*.55,y0),(w,y0+(y1-y0)*.45),(w*.92,y0+(y1-y0)*.62),(w*.5,y0+(y1-y0)*.86),(0,y1)]
        elif kind=='step':r=[(w,y0),(w,y0+(y1-y0)*.62),(w*.68,y0+(y1-y0)*.62),(w*.68,y0+(y1-y0)*.82),(w*.34,y0+(y1-y0)*.82),(w*.34,y1),(0,y1)]
        r=np.array(r);return Polygon(np.r_[r,(r*[-1,1])[::-1][(1 if abs(r[-1,0])<1e-9 else 0):]]).buffer(0)
    def border(s,c,o,lines,ink=None):
        """lines [(distance from the edge, width, fabric)] in mm"""
        for d,w,f in lines:
            z=o.buffer(-d/1000,join_style=2) if d else o;m=c.shape(z.difference(z.buffer(-w/1000,join_style=2)));c.put(m,f,up=.6,soft=.6)
            if w>1.6:c.ink(m,.9,ink or dark(f))
        return c
    def flap(s,name,kind,at,f,w,y0,y1,w1=None,lines=(),stamps=(),more=None,fringe=None,**k):
        """stamps [(cut, height, h, material)] on the middle line; more(canvas): what else is painted; fringe=(fabric, length in m)"""
        o=kind if hasattr(kind,'exterior') else s.outline(kind,w,y0,y1,w1)
        def draw(c):
            c.shade(np.broadcast_to(np.clip(1-np.linspace(0,1,c.h)[:,None]*3.5,0,1)*.45,(c.h,c.w)))
            if fringe:
                F,l=fringe;lo=o.bounds[1];m=c.shape(o)*0;z=c.shape(o.difference(o.intersection(Polygon([(-1,lo+l),(1,lo+l),(1,9),(-1,9)]))));c.put(z,F)
                for x in np.arange(-w-.02,w+.02,.0045):c.groove(c.line([(x,lo-.01),(x+.0006,lo+l)],1.1),.8,dark(F))
                b=c.line([(-1,lo+l),(1,lo+l)],3.2);c.put(b,F.dyed(k=1.1),up=1.);c.ink(b,1.,dark(F))
            if more:more(c)
            s.border(c,o,lines)
            for r in stamps:cu,y,h=r[:3];x=h*cu.shape[1]/cu.shape[0]/2;x0=r[4] if len(r)>4 else 0;c.stamp(cu,[(x0-x,y+h/2),(x0+x,y+h/2),(x0+x,y-h/2),(x0-x,y-h/2)],mu=r[3] if len(r)>3 else None,up=.8)
            c.ink(c.shape(o.buffer(-.0008)),1.,dark(f))
        k={'lift':.008,'thick':.0032,**k};q=s.g.panel(name,o,draw,at=at,fabric=f,**k);s.tone(q)
        if s.p is not None and k.get('body') is None and k.get('sink',True):s.g.inside(s.p,q,gap=.0025)
        return q
    @staticmethod
    def vee(c,y,dy,mm,f,w=.2):
        """a pointed band across a panel"""
        m=c.line([(-w,y-dy*w/.06),(0,y+dy*0),(w,y-dy*w/.06)],mm);c.put(m,f,up=.6);c.ink(m,1.,dark(f))
    def barbs(s,f,n=9):
        """the quill and barbs of a feather"""
        def d(c):
            x0,y0,x1,y1=c.outline.bounds;c.groove(c.line([(0,y1),(0,y0+.004)],1.8),.8,dark(f))
            for y in np.linspace(y0+.02,y1,n):
                for k in(1,-1):c.groove(c.line([(0,y-.012),(k*(x1-x0)*.32,y+.010),(k*(x1-x0)*.6,y+.035)],1.),.6,dark(f))
        return d
    def hip(s,name,kind,at,f,w,y0,y1,**k):
        """a tasset: held by the belt, falling softly from it, over the thigh"""
        b=1.065 if not s.F else 1.0;g=s.g;st=[(r[1]-r[2]/2,r[1]+r[2]/2) for r in k.get('stamps',())]
        def W(V):   # every height moves as one and an emblem as a whole: metal and embroidery keep their shape on the raised thigh
            sd=1 if V[:,0].mean()>=0 else -1;y=V[:,1].copy()
            for lo,hi in st[:1]:h=(hi-lo)/2;y=(lo+hi)/2+np.sign(y-(lo+hi)/2)*np.maximum(np.abs(y-(lo+hi)/2)-h,0)
            a_=np.asarray(at(y) if callable(at) else np.full(len(y),float(at)));return g.weights(g.point(np.full(len(y),sd),y,a_,g.under(y,a_)))
        return s.flap(name,kind,at,f,w,y0,y1,**{'lift':max(.012,EASE[s.style]*.5),'belt':b,'slope':.62,'step':.010,**({} if {'rigid','bone','body'}&{*k} else {'W':W}),**k})
    def front(s,f,w,y0,y1,kind='point',at=0,**k):
        """a short apron before the saddle"""
        H=lambda P,b=(1.0 if not s.F else .93):(lambda t:{'Jnt_C_Hip':1-.5*t,'Jnt_C_Spine1':.5*t})(np.clip((P[:,1]-b)/.08,0,1))
        q=s.flap(k.pop('name','front'),kind,at,f,w,y0,y1,**{'lift':.004,'thick':.0035,'body':.99 if not s.F else .92,'side':(1,),'W':H,**k});s.p is None or s.g.inside(s.p,q,gap=.009);return q
    HEM=dict(F=(.71,.820,.845),M=(.69,.840,.86))
    def short(s,H,front,back,flare):
        """a riding skirt as the game's own riders wear it (Catania CD_092: hem .79 at the side, .83 before; Lysander CD_045: .74): it ends on the thigh, before the lap reaches the saddle horn and behind on the seat. To the knee it puffed up over the
        hanging thighs of the armoured horse's riders and went into the saddle (owner, 2026-12-30: "skirt should sit naturally", "if they clip, edit the design"). g.length moves the hem at the side"""
        if callable(H) or getattr(s.g,'anylength',False):return H,front,back,flare
        h,f,b=s.HEM[s.g.sex];h+=getattr(s.g,'length',.045 if s.g.sex=='F' else .03);H=max(H,h);return H,max(f-H,0.),max(b-H,.03),getattr(s.g,'flare',.20)   # straight down from the hip like the game's own: closer below than at the hip it looked blown up (owner, 2026-12-30: "still bulging", Aswan, Tialla, Mu)
    def skirt(s,f,H,front=.05,back=.15,top=1.0,decos=(),name='skirt',wf=32.,wb=48.,over=(),oversh=None,gap=.004,**k):
        """a new short skirt over trousers or shorts: H its length at the side; before the saddle horn it is shorter by front, behind, on the saddle, by back"""
        H,front,back,flare=s.short(H,front,back,k.pop('flare',.12));k['flare']=flare;k.setdefault('swing',.35)
        t=top-(0 if s.g.sex=='M' else .03);hem=lambda a:H+front*np.exp(-(a/wf)**2)+back*np.exp(-((180-a)/wb)**2)
        if not os.environ.get('TUBE') and k.get('shape') is None and not k.get('tube') and max(np.max(H(np.arange(0,181,5.))) if callable(H) else H,0)<.93:   # cut and hung like the game's own riding skirts (gown), never again a tube round the thighs
            if over:s.over(over,oversh);s.g.worn=getattr(s.g,'worn',[])+[(oversh or s.D,i) for i in over]
            n=int(k.pop('pleats',0) or 0);d=k.pop('depth',.005);fo=k.pop('folds',np.arange(0,180.1,360./n) if n else (0,19,37,56,76,97,118,139,160,180));z={x:k[x] for x in('ppm','span','on') if x in k}
            return s.gown(f,top=top,hem=H if callable(H) else hem,folds=fo,amp=k.pop('amp',min(d,.006) if n else .006),lift=max(k.get('lift',.004)-.004,0),decos=decos,name=name,**z)
        k.pop('tube',None);k.pop('folds',None);k.pop('amp',None)
        def draw(c):
            for q in decos:q(c)
        if over:s.over(over,oversh);s.g.worn=getattr(s.g,'worn',[])+[(oversh or s.D,i) for i in over]
        s.g._bg=None;p=s.g.skirt(name,t,hem if not callable(H) else H,draw,f,**k);s.tone(p);s.g._bg=None
        return p   # what lies over it is raised to its surface, smoothly (build.sew): the cloth pressed in under it instead showed a stair-stepped ditch round every ornament (2026-12-28)
    # the riding skirt of the game's own women riders (Catania, CD_092), measured: how far it stands from the axis by height and direction, and how much of it hangs on the hip; the rest hangs on the eight skirt joints, which the game's riding clips lift with the thighs
    RY=(.78,.81,.84,.87,.90,.93,.96,.99,1.02,1.05);RA=(0,20,40,60,80,100,120,140,160,180)
    RR=((.172,.176,.200,.225,.226,.228,.226,.203,.182,.176),(.158,.163,.186,.212,.216,.217,.214,.192,.172,.165),(.147,.150,.166,.194,.204,.206,.200,.178,.160,.153),(.139,.141,.158,.174,.187,.190,.186,.175,.161,.150),(.131,.131,.150,.164,.174,.183,.176,.170,.153,.146),(.124,.125,.140,.156,.170,.173,.172,.162,.146,.139),(.121,.122,.130,.146,.158,.162,.160,.152,.137,.134),(.116,.117,.127,.137,.150,.157,.150,.140,.126,.124),(.109,.114,.120,.129,.137,.138,.135,.128,.114,.113),(.104,.108,.113,.121,.128,.128,.124,.117,.107,.105))
    # the cloth skirt of the game's own man on horseback (Lysander, CD_045), measured the same way: a narrow cone from the belt to the hem that goes with the hip and the thighs. The women's shape made a tenth wider stood off the men's hips
    # like a balloon and closed again at the hem (owner, 2026-12-30: "still rolled up", "resting naturally not poking up")
    MY=(0.74,0.77,0.80,0.83,0.86,0.89,0.92,0.95,0.98,1.01,1.04,1.07,1.10)
    MR=((.133,.139,.159,.190,.197,.203,.190,.174,.159,.150),(.133,.139,.158,.189,.197,.203,.190,.174,.159,.150),(.131,.137,.156,.187,.196,.201,.190,.174,.160,.150),(.129,.135,.154,.184,.194,.199,.190,.174,.160,.151),(.127,.133,.152,.182,.191,.197,.190,.175,.161,.151),(.125,.131,.149,.179,.188,.194,.188,.175,.160,.151),(.123,.129,.147,.175,.184,.189,.185,.172,.158,.149),(.121,.126,.144,.170,.179,.184,.181,.168,.153,.145),(.119,.124,.140,.165,.173,.179,.177,.161,.147,.139),(.117,.122,.137,.160,.167,.172,.170,.152,.138,.131),(.117,.122,.135,.156,.163,.167,.162,.144,.130,.125),(.120,.125,.137,.154,.163,.165,.158,.140,.127,.122),(.117,.122,.133,.149,.158,.159,.150,.132,.119,.115))
    MH=((.16,.19,.17,.11,.05,.06,.14,.27,.37,.40),(.16,.19,.17,.12,.06,.07,.16,.28,.38,.41),(.16,.19,.18,.13,.09,.12,.22,.34,.43,.46),(.17,.19,.19,.16,.15,.20,.31,.43,.51,.53),(.22,.21,.21,.20,.21,.29,.41,.52,.59,.61),(.30,.28,.25,.25,.29,.37,.49,.61,.66,.67),(.45,.41,.36,.34,.37,.44,.55,.67,.71,.72),(.65,.61,.55,.48,.47,.53,.63,.73,.78,.78),(.85,.82,.74,.65,.60,.64,.72,.81,.86,.84),(.95,.93,.88,.80,.75,.77,.83,.89,.92,.91),(.99,.98,.95,.91,.88,.88,.92,.95,.97,.97),(1.00,1.00,.99,.97,.95,.96,.98,.99,.99,.99),(1.00,1.00,1.00,.99,.99,.99,1.00,1.00,1.00,1.00))
    ML=((.46,.64,.73,.72,.71,.69,.61,.49,.38,.29),(.46,.63,.72,.71,.71,.69,.61,.49,.38,.28),(.46,.61,.69,.69,.70,.68,.60,.48,.36,.27),(.44,.59,.65,.66,.68,.65,.56,.45,.33,.24),(.42,.56,.64,.65,.66,.62,.52,.40,.30,.21),(.38,.53,.64,.64,.64,.57,.46,.35,.26,.18),(.30,.45,.57,.60,.59,.52,.41,.30,.22,.15),(.19,.31,.43,.50,.51,.45,.34,.24,.17,.12),(.09,.16,.25,.34,.39,.35,.26,.18,.13,.09),(.03,.07,.12,.20,.25,.23,.17,.11,.07,.05),(.01,.02,.05,.09,.12,.12,.08,.05,.03,.02),(.00,.00,.01,.03,.05,.04,.02,.01,.01,.00),(.00,.00,.00,.01,.01,.01,.00,.00,.00,.00))
    MK=((.00,.02,.07,.16,.23,.24,.21,.15,.09,.05),(.00,.02,.08,.17,.22,.22,.19,.14,.08,.04),(.01,.04,.11,.17,.20,.18,.15,.11,.06,.03),(.01,.06,.14,.17,.16,.13,.10,.07,.04,.02),(.01,.06,.14,.15,.12,.09,.07,.04,.02,.01),(.01,.05,.10,.11,.08,.06,.05,.03,.01,.00),(.00,.02,.05,.06,.04,.04,.05,.03,.01,.00),(.00,.01,.02,.02,.02,.03,.03,.02,.00,.00),(.00,.00,.01,.01,.01,.01,.02,.01,.00,.00),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00))
    MO=((.37,.15,.03,.00,.01,.01,.04,.09,.16,.27),(.37,.15,.03,.00,.01,.01,.04,.09,.16,.26),(.37,.15,.03,.00,.01,.01,.03,.08,.15,.25),(.37,.16,.02,.00,.01,.01,.02,.06,.12,.21),(.35,.16,.02,.00,.00,.00,.01,.03,.10,.18),(.31,.15,.02,.00,.00,.00,.00,.01,.08,.15),(.25,.12,.01,.00,.00,.00,.00,.01,.06,.12),(.16,.07,.01,.00,.00,.00,.00,.01,.04,.10),(.06,.02,.00,.00,.00,.00,.00,.00,.02,.07),(.02,.01,.00,.00,.00,.00,.00,.00,.01,.04),(.01,.00,.00,.00,.00,.00,.00,.00,.00,.01),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00),(.00,.00,.00,.00,.00,.00,.00,.00,.00,.00))
    def ridew(s,P,k=1.,leg=.50,droop=0.):
        """the joints of the game's own riding skirt, by height and direction"""
        if s.g.sex=='M':
            from scipy.interpolate import RectBivariateSpline as RB
            P=np.asarray(P,float);a=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]));y=np.clip(P[:,1],s.MY[0],s.MY[-1]);H,L,K,O=[np.clip(RB(np.array(s.MY),np.array(s.RA,float),np.array(m)).ev(y,a),0,1) for m in(s.MH,s.ML,s.MK,s.MO)];u=.75*np.clip((.97-y)/.16,0,1)*np.clip(a/25,0,1)*np.clip((125-a)/25,0,1);L=L+H*u;H=H*(1-u);z=H+L+K+O;H,L,K,O=H/z,L/z,K/z,O/z
            l=P[:,0]>=0;return {'Jnt_C_Hip':H,'Jnt_L_Leg1Twist':np.where(l,L,O),'Jnt_R_Leg1Twist':np.where(l,O,L),'Jnt_L_Leg1':np.where(l,K,0),'Jnt_R_Leg1':np.where(l,0,K)}
        d=0. if s.g.sex=='F' else .086;P=np.asarray(P,float);y=P[:,1]-d;a=np.degrees(np.arctan2(P[:,0],P[:,2]))%360;h=np.interp(y,[.80,.82,.86,.90,.95,.99],[.31,.34,.40,.58,.82,1.]);h=1-(1-h)*k*(1-droop*np.clip((.92-y)/.12,0,1)*np.clip(1.6-np.minimum(a,360-a)/25,0,1));t=leg*np.clip((.95-y)/.12,0,1)*np.clip((130-np.minimum(a,360-a))/50,0,1)*np.clip(.3+np.minimum(a,360-a)/45,0,1);J=[('A',31),('B',71),('C',109),('D',149),('E',211),('F',251),('G',289),('H',329)];W={'Jnt_C_Hip':h}   # towards the hem the thigh takes some of it along, as with Alexandra's panels (CD_099): or a knee drawn up high comes through
        for sd,b in((1,'Jnt_L_Leg1Twist'),(-1,'Jnt_R_Leg1Twist')):W[b]=(1-h)*t*np.clip(.5+sd*np.sin(np.radians(a))*2.2,0,1)
        for i,(c,x) in enumerate(J):
            p,n=J[i-1][1],J[(i+1)%8][1];u=(a-x+180)%360-180;W['Jnt_C_Skirt%s0'%c]=(1-h)*(1-t)*np.clip(np.where(u<0,1+u/((x-p)%360),1-u/((n-x)%360)),0,1)
        return W
    def rides(s,ids,y0=1.02,sh=None,arm=.05):
        """the outfit's own short skirt keeps its cut and moves like the game's own riding skirt (ridew) below y0: on its walking joints it stood out over the lap like a board (Io)"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];v=np.flatnonzero(np.isin(s.pc(sh),ids)&(P[:,1]<y0)&(s.e.on(sh,'Arm|Hand|Finger|Wrist')<arm)&(s.e.on(sh,'Skirt|Apron')>.02));nm=[str(b) for b in q['bone']];t=np.clip((y0-P[v,1])/.05,0,1);W={b:x*t for b,x in s.ridew(P[v]).items()}
        for c in range(q['W'].shape[1]):
            for b in np.unique(q['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(q['I'][v,c]==b,q['W'][v,c],0)*(1-t)
        s.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4});q['done'][v]=True;s.g._bg=None;return v
    def gown(s,f,H=.80,top=1.0,front=0.,back=0.,folds=(),amp=.010,out=1.,flare=0.,lip=.0,decos=(),name='skirt',span=(0.,180.),lift=0.,swing=1.,leg=.75,early=None,droop=.35,ramp=.12,**k):
        """a riding skirt built and hung like the game's own: it leaves the belt close to the hip, widens in real folds and ends in a free hem above the thigh; it is not wrapped round the leg. folds: the directions of the fold ridges (0 front, 180 behind), amp: how far they stand out at the hem; H, front, back: the hem at the side, and how much higher before and behind; hem=: a function of the direction instead; lip: how far the last 4 cm swing out; early: a narrow panel over the others bends upwards this much higher up, or their edges come through it in the raised lap"""
        from scipy.interpolate import RegularGridInterpolator as RG
        d=0. if s.g.sex=='F' else .086;t=top-(0 if s.g.sex=='M' else .03);hem=k.pop('hem',None) or (lambda a:H+front*np.exp(-(np.asarray(a,float)/32.)**2)+back*np.exp(-((180-np.asarray(a,float))/48.)**2));man=s.g.sex=='M';d=0. if man else d;G=RG((np.array(s.MY if man else s.RY),np.array(s.RA,float)),np.array(s.MR if man else s.RR),bounds_error=False,fill_value=None);m=np.sort(np.asarray(folds,float))
        def wave(a):   # 1 on a ridge, -1 in the valley between two: round ridges, narrow valleys, as cloth hangs
            if not len(m):return np.zeros_like(a)
            z=np.r_[-m[::-1],m,360-m[::-1]] if m[0]>0 else np.r_[-m[:0:-1],m,360-m[::-1]];z=np.unique(np.round(z,3));i=np.clip(np.searchsorted(z,a,side='right')-1,0,len(z)-2);u=(a-z[i])/(z[i+1]-z[i]);return 1-2*np.abs(np.sin(np.pi*u))**1.6
        s.g.foldwave=wave
        def shape(y,a,r0,hh):
            u=np.clip((t-y)/np.maximum(t-hh,.05),0,1);g=G(np.stack([np.clip(y-d,.74,1.05),a],-1));b=np.clip((t-y)/ramp,0,1);b=b*b*(3-2*b);g=g if man else g*(1-.13*np.clip((.95-y+d)/.10,0,1)*np.clip((a-95)/45,0,1))
            r=np.maximum(r0+.003,r0+.003+(g*out-r0-.003)*b);w=wave(a);A=amp*np.clip((u-.10)/.9,0,1)**1.15;r=r+A*w+flare*np.clip(t-.04-y,0,None)+lip*np.clip((hh+.045-y)/.045,0,1)**1.6+lift;return np.maximum(r,r0+.0035+lift+(.007*np.clip(u/.6,0,1) if man else 0))   # his skirt lies on trousers, Lysander's on bare legs
        s.g._bg=None;p=s.g.skirt(name,t,hem,lambda c:[q(c) for q in decos],f,shape=shape,weights=lambda P:s.ridew(P,swing,leg,droop),on=k.pop('on',[]),ppm=k.pop('ppm',560),span=span,**k);p.game=True;p.early=early if early is not None else .020 if span[1]-span[0]<40 else .008*sum(getattr(q,'game',False) for q in s.g.parts[:-1]);p.reweigh=lambda P:s.ridew(P-np.array([0,p.early,0])*s.g.ahead(P)[:,None],swing,leg,droop);s.tone(p);s.g._bg=None;return p
    def foldshade(s,H,top=1.0,k=.55,col=(.60,.54,.46)):
        """the shade in the valleys of the folds, painted as the game paints it: soft, deepest under the belt and running out towards the hem"""
        def d(c):
            x0,x1=c.P(np.array([[0.,H],[180.,H]]))[:,0];y0,y1=c.P(np.array([[0.,top],[0.,H]]))[:,1];a=np.clip((np.arange(c.w)-x0)/(x1-x0)*180,-3,183);w=np.clip(-s.g.foldwave(np.abs(a)),0,1)**1.5;v=np.clip((np.arange(c.h)-y0)/(y1-y0),0,1);m=(w[None]*(np.interp(v,[0,.12,.45,.92,1],[.9,1,.8,.35,.25]))[:,None]).astype(np.float32);c.shade(m*k,col)
        return d
    def rigid(s,ids,sh=None,move=(0,0,0),turn=0.,lean=0.,pivot=None,bone=None,size=1.):
        """a sheath, dagger, bag or plate keeps its shape: all of ids moves as one thing with the hip (bone {joint: share}). turn: degrees its lower end swings backwards, lean: outwards, about pivot (default the middle of its upper end); nothing raises or bends it afterwards"""
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids));P=q['P0'][v].astype(float);top=P[P[:,1]>np.percentile(P[:,1],92)].mean(0) if pivot is None else np.array(pivot,float);d=(P-top)*size;t=np.radians(turn);c,n=np.cos(t),np.sin(t)
        d=np.c_[d[:,0],d[:,1]*c-d[:,2]*n,d[:,2]*c+d[:,1]*n];l=np.radians(lean)*np.sign(P[:,0].mean());c,n=np.cos(l),np.sin(l);d=np.c_[d[:,0]*c-d[:,1]*n,d[:,1]*c+d[:,0]*n,d[:,2]];q['P'][v]=top+d+np.array(move,float)
        s.e.weigh(sh,v,{b:np.full(len(v),float(w)) for b,w in (bone or {'Jnt_C_Hip':1.}).items()});q['done'][v]=True;s.g.loose=[*getattr(s.g,'loose',[]),*[(sh,i) for i in np.ravel(ids)]];s.g.stiff=getattr(s.g,'stiff',set())|{(sh,int(j)) for j in np.ravel(ids)};s.g._bg=None   # stiff: under.py gave the tail of Fortuna's fan to the cape above it, and in the run it was drawn out to spikes
    def evenleg(s,ids,side=1,at=(20,80),top=.82,sh=None):
        """stockings whose picture is dark where the long skirt lay over them (one leg, the backs): everywhere the picture of the strip that was seen, on side (1 left, -1 right) in the directions at (0 front, 90 outside), height by height;
        every piece of the picture (stocking, welt) by itself, those that end below top"""
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids));P=np.asarray(q['P0'][v],float);o=np.argsort(s.g.J[:,1]);e=np.where(P[:,0]>=0,1,-1);x=e*np.abs(np.interp(P[:,1],s.g.J[o,1],s.g.J[o,0]));z=np.interp(P[:,1],s.g.J[o,1],s.g.J[o,2]);d=np.degrees(np.arctan2((P[:,0]-x)*e,P[:,2]-z))
        f=np.concatenate([np.frombuffer(bytes(s.e.d[a:a+2*c]),'<u2').reshape(-1,3).astype(int)+b for a,c,b in s.e.S[sh][2][:1]]);n=len(q['P0']);k=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)[1][v];uv=np.asarray(q['uv'][v],float)
        K=[(i,P[k==i,1].min(),P[k==i,1].max()) for i in np.unique(k)]
        for i,lo,hi in K:
            if hi>top:continue
            like=[j for j,a,b in K if abs(a-lo)<.012 and abs(b-hi)<.012];r=np.flatnonzero((e==side)&(d>=at[0])&(d<=at[1])&np.isin(k,like));m=np.flatnonzero(k==i)
            if not len(r):continue
            w=np.exp(-((P[r,1][None]-P[m,1][:,None])/.008)**2-((d[r]-np.mean(at))/12.)[None]**2)+1e-12*np.exp(-np.abs(P[r,1][None]-P[m,1][:,None])/.01);s.e.paint(sh,v[m],w@uv[r]/w.sum(1,keepdims=True))
    def onleg(s,ids,out=.005,sh=None,skin=True,band=None):
        """band: only between these heights, fading out over 3 cm; bands, plates and garters of the outfit lie on its legwear: moved out from the leg's axis, going with the leg under them"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);P=q['P'];o=np.argsort(s.g.J[:,1])
        for i in ids:
            v=np.flatnonzero(pc==i)
            if not len(v):continue
            x_=q['P0'][v,0];e=np.where(x_>=0,1,-1) if x_.min()<-.03 and x_.max()>.03 else 1 if x_.mean()>=0 else -1;x,z=e*np.abs(np.interp(P[v,1],s.g.J[o,1],s.g.J[o,0])),np.interp(P[v,1],s.g.J[o,1],s.g.J[o,2]);d=np.hypot(P[v,0]-x,P[v,2]-z);o_=out if band is None else out*np.clip(np.minimum(P[v,1]-band[0],band[1]-P[v,1])/.03+1,0,1);t=1+o_/np.maximum(d,.02);P[v,0]=x+(P[v,0]-x)*t;P[v,2]=z+(P[v,2]-z)*t;q['done'][v]=True
        if skin:s.skinned(ids,sh)
        s.g._bg=None
    def point(s,ids,l=.07,sh=None,k=.06):
        """a ribbon that ends chopped runs out in a point: its last l metres narrow to a tip"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);f=s.e.faces(sh,0);f=f[np.isin(pc[f[:,0]],ids)&(q['drop'][f]!=9).all(1)];P=q['P'];ix=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();G=ix[f];c=connected_components(coo_matrix((np.ones(2*len(G)),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(ix.max()+1,)*2),False)[1][ix]
        for i in np.unique(c[f]):
            v=np.unique(f[c[f[:,0]]==i]);p=P[v].astype(float);lo=p[:,1].min()
            if np.ptp(p[:,1])<l*1.5:continue
            w=np.flatnonzero(p[:,1]<lo+l);y=p[w,1];A=np.c_[np.ones(len(w)),y];m=np.stack([A@np.linalg.lstsq(A,p[w,j],rcond=None)[0] for j in(0,2)],1);t=np.clip((y-lo)/l,k,1)**.8;p[w,0]=m[:,0]+(p[w,0]-m[:,0])*t;p[w,2]=m[:,1]+(p[w,2]-m[:,1])*t;P[v]=p;q['done'][v]=True
        s.g._bg=None
    def coat(s,ids,y,to,sh=None,mid=.05,name='coat',back=0.,front=0.,wb=48.,wf=32.,band=.05,strands=None):
        """the outfit's own coat or gown, shortened as one piece of cloth: seams, bands and hem stay its own. y: heights on the long one, to: where they come (both falling); what lies between is drawn up where the cloth is plain.
        back, front: how much higher the hem runs behind (on the saddle) and before; band: its border keeps its width; strands: a fringe below this height (on the long one) is not laid as cloth, its strands hang on.
        Above the first height nothing changes; below it the cloth goes over to hips and thighs and is laid over the seated legs (drape.py)"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);P=q['P'];arm=s.e.on(sh,'Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Clavicle');v=np.flatnonzero(np.isin(pc,ids)&(P[:,1]<y[0]+mid)&(arm<.25)&(q['drop']!=9)&(np.abs(P[:,0])<.36))
        h=P[v,1].astype(float);P[v,1]=np.where(h<y[0],np.interp(h,y[::-1],to[::-1]),h);an=np.abs(np.degrees(np.arctan2(P[v,0],P[v,2])));P[v,1]+=(back*np.exp(-((180-an)/wb)**2)+front*np.exp(-(an/wf)**2))*np.clip((y[0]-P[v,1])/max(y[0]-to[-1]-band,.05),0,1);t=np.clip((y[0]+mid-P[v,1])/(2*mid),0,1);t=t*t*(3-2*t);nm=[str(b) for b in q['bone']];W={}
        for c in range(q['W'].shape[1]):
            for j in np.unique(q['I'][v,c]):W[nm[j]]=W.get(nm[j],0)+np.where(q['I'][v,c]==j,q['W'][v,c],0)*(1-t)
        s.g._cl=None
        for b,w in s.g.cloth(P[v].astype(float)).items():W[b]=W.get(b,0)+w*t
        s.g._cl=None;s.e.weigh(sh,v,{b:w for b,w in W.items() if np.max(w)>1e-4});q['done'][v]=True;s.g.coats=getattr(s.g,'coats',[])+[(sh,v,y[0]+mid-.10,name,None if strands is None else h<strands)];s.g._bg=None
    def own(s,ids,guide,y0,H,low=None,band=.05,mid=None,out=0.,relief=1.,sh=None,wide=None,cut=False,where=None,sew=None,fold=False):
        """the outfit's own skirt, shortened: from the height y0 (the waist, where nothing changes) its cloth goes over, within mid, to the skirt guide (a skirt() with the hem H) and lies on it as it falls in the saddle (drape.wear);
        low: its lowest point on foot; band: border or fringe that keeps its width; out: how far a layer lies over the one below, relief: how deep its folds stay; wide: for a narrow strip before or behind, the radius (.20) at which it keeps its own width;
        sew: as a tailor would: this much below y0 stays as it is, the lower end too, and what lay between goes into the seam where they meet (pressed together evenly, ruffles and patterns came out crushed). low=('hem', up): its hem as it runs, up and down, comes to lie so much above the hem H; fold: what hangs below low is turned up instead"""
        mid=mid or (.07 if wide or sew is not None else .20)   # over .07 the cloth stepped out under the belt like a second garment (Mars, Solel, 2026-12-29)
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];arm=s.e.on(sh,'Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Clavicle');v=np.flatnonzero(np.isin(s.pc(sh),ids)&(P[:,1]<y0)&(arm<.25)&(q['drop']!=9)&(np.abs(P[:,0])<np.where(P[:,1]<.72,.95,np.where(P[:,1]<.96,.45,.30))))   # a wide wrap below; higher up out there are the sleeves
        if where is not None:v=v[np.asarray(where)[v]]   # only these points of a piece that also holds the bodice
        if cut:s.e.cover(sh,v[P[v,1]<low]);v=v[P[v,1]>=low]   # strings and trains: what hangs below low is left off
        # just above the waist the game's own skirt joints hold the cloth: in the saddle they drew the waist down over the thighs. It goes with the hip there
        t=np.flatnonzero(np.isin(s.pc(sh),ids)&(P[:,1]>=y0-mid)&(P[:,1]<y0+.14)&(arm<.25)&(q['drop']!=9)&(np.abs(P[:,0])<.36));nm=np.array([str(b) for b in q['bone']]);cl=np.array(['Cloth' in b for b in nm])
        if len(t):W={b:np.where(q['I'][t]==j,q['W'][t],0).sum(1) for j,b in enumerate(nm) if not cl[j] and (q['I'][t]==j).any()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+(q['W'][t]*cl[q['I'][t]]).sum(1);s.e.weigh(sh,t,{b:x for b,x in W.items() if np.max(x)>1e-4})
        h=H if callable(H) else (lambda a:np.full(np.shape(a),float(H)));L=guide.L[0];X=np.asarray(L['P'],float);a=np.degrees(np.arctan2(X[:,0],X[:,2]));b=h(np.abs(a));guide.angle=a;guide.share=(X[:,1]-b)/(y0-b)
        if isinstance(low,tuple) and low[0]=='half':   # before, the whole length with its border comes up onto the lap; behind, where no border is needed, the cloth is cut whole at low[1] and falls from the belt onto the saddle as on foot
            from drape import hemline
            A_=np.degrees(np.arctan2(P[v,0],P[v,2]));b_=low[1];e_=low[2:] or (70.,120.);ta=np.arange(0,360,3.);u_=P[v,1]<y0;tb=hemline(np.r_[A_[u_],ta],np.r_[P[v,1][u_],np.full(len(ta),9.)])[-len(ta):]
            def low(d,s_,b_=b_,e_=e_,ta=ta,tb=tb):
                h_=np.interp((d*np.where(s_<0,-1,1))%360,ta,tb,period=360);t_=np.clip((d-e_[0])/(e_[1]-e_[0]),0,1);return h_+(np.maximum(b_,h_)-h_)*t_*t_*(3-2*t_)
            fold=True
        s.g.wears=getattr(s.g,'wears',[])+[(sh,v,guide.name,y0,P[v,1].min() if low is None else low,band,mid,h,out,relief,wide,sew,fold)];s.g.loose=[*getattr(s.g,'loose',[]),*[(sh,i) for i in np.ravel(ids)]]
    def bycolour(s,ids,test,sh=None,top=1.02):
        """points of a piece that is several cloths in one: its connected bits below top whose middle colour (r,g,b 0-255) and points pass test(colour, points); for own(where=)"""
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];P=q['P0'];n=len(P);f=s.e.faces(sh,0);f=f[np.isin(s.pc(sh)[f[:,0]],ids)&(P[f][:,:,1]<top).all(1)];l=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),False)[1];b=s.g.pic['BC'];H_,W_=b.shape[:2];c=b[(q['uv'][:,1]*H_).astype(int)%H_,(q['uv'][:,0]*W_).astype(int)%W_,:3].astype(float);m=np.zeros(n,bool);u=np.unique(f)
        for i in np.unique(l[u]):
            v=u[l[u]==i]
            if test(np.median(c[v],0),P[v]):m[v]=True
        return m
    def mine(s,f,*layers,H=.735,front=.02,back=.125,top=1.10,over=(),flare=.16,lift=.004,sh=None,name='skirt',**k):
        """own() in one go: a guide skirt of the cloth f with the hem H, and on it the outfit's own layers, from the innermost out; a layer is a list of pieces, or (pieces, options of own: y0, low, band, mid, out, relief, sh; low='own': it keeps its own length, all of it; up: so much shorter than the skirt)"""
        H,front,back,flare=s.short(H,front,back,flare);front=max(front,.762-H) if not k.pop('lowfront',False) else front   # over the high front of the dragons' and wyverns' saddles (CD_286, CD_295), which came through the front panels as a grey oval (critics, 2026-12-29)
        h=lambda x:H+front*np.exp(-(np.asarray(x,float)/32.)**2)+back*np.exp(-((180-np.asarray(x,float))/48.)**2);p=s.skirt(f,h,top=top,on=[],over=list(over),flare=flare,lift=lift,pleats=0,name=name,**{'ppm':220,**k})
        for i,l in enumerate(layers):
            ids,o=(l[0],dict(l[1])) if isinstance(l,tuple) else (l,{});z=o.pop('sh',sh);y=o.pop('y0',1.0);li=o.pop('lining',True);u=o.pop('up',0.);o={**o,'low':(lambda a_:h(a_))} if o.get('low')=='own' else o;s.own(ids,p,y,(lambda x,u=u:h(x)+u) if u else h,sh=z,**{**dict(band=.06,out=.010*i,relief=1. if len(layers)==1 else .5),**o})
            if li:s.lining(ids,z)
        return p
    def lining(s,ids,sh=None,top=1.0):
        """the inside of an own skirt in the plain cloth of its outside: under the long skirt nobody saw it, it was left dark, and over the seated thighs it looked like a hole"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P0'];f=s.e.faces(sh,0);f=f[np.isin(s.pc(sh)[f[:,0]],ids)];n=np.zeros((len(P),3));m=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
        for k in range(3):np.add.at(n,f[:,k],m)
        k=np.isin(s.pc(sh),ids)&(P[:,1]<top);o=(n*P*[1,0,1]).sum(1);v=np.flatnonzero(k&(o<0));w=np.flatnonzero(k&(o>0))
        if not len(v) or not len(w):return v   # a piece with one side only
        b=s.g.pic['BC'][:,:,:3].astype(np.float32);H_,W_=b.shape[:2];m=cv2.blur(b,(25,25));e=np.sqrt(np.maximum(cv2.blur(b*b,(25,25))-m*m,0)).max(2)
        x=(q['uv'][w,0]*W_).astype(int)%W_;y=(q['uv'][w,1]*H_).astype(int)%H_;c=m[y,x];l=c.mean(1);mid=np.median(c[l>=np.percentile(l,40)],0);z=(e[y,x]+3*np.abs(c-mid).max(1)).argmin();s.e.paint(sh,v,np.tile(q['uv'][w[z]],(len(v),1)));return v
    def shins(s,y):
        """the new bare legs end at the height y, inside the outfit's own boots: the shins came through them"""
        for p in s.g.parts:
            if p.name=='thigh':
                for L in p.L:L['F']=L['F'][~(L['P'][L['F']][:,:,1]<y).all(1)]
    def skinned(s,ids,sh=None):
        """garters and thigh bands move exactly as the skin beside them does"""
        e=s.e;sh=sh or s.D;b=e.sh[next(k for k in e.sh if 'Mat_Body' in k and 'hadow' not in k)];q=e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids));nm=np.array([str(x) for x in b['bone']]);d,i=cKDTree(b['P0']).query(q['P0'][v],k=8);w=1/(d+.004);w/=w.sum(1,keepdims=True);W={}
        for c in range(b['W'].shape[1]):
            for j in np.unique(b['I'][i,c]):W[nm[j]]=W.get(nm[j],0)+(np.where(b['I'][i,c]==j,b['W'][i,c],0)*w).sum(1)
        e.weigh(sh,v,{x:y for x,y in W.items() if y.max()>.02})
    def charm(s,ids,sh=None,move=(0,0,0),group=False,bone=None):
        """drops, beads, pendants and tassels keep the game's own shape: each (or all together, group) hangs as one stiff thing from its upper end and moves with what that end moves with"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);nm=np.array([str(b) for b in q['bone']])
        for i in([list(ids)] if group else [[j] for j in ids]):
            v=np.flatnonzero(np.isin(pc,i))
            if not len(v):continue
            P=q['P0'][v].astype(float);t=P[:,1]>=np.percentile(P[:,1],85);top=q['P'][v][t].mean(0)-P[t].mean(0);W={}
            for c in range(q['W'].shape[1]):
                for b in np.unique(q['I'][v[t],c]):k=q['I'][v[t],c]==b;W[nm[b]]=W.get(nm[b],0)+float((q['W'][v[t],c]*k).mean())
            W={b:w for b,w in(bone or W).items() if w>.04};z=sum(W.values());q['P'][v]=P+top+np.array(move,float);s.e.weigh(sh,v,{b:np.full(len(v),w/z) for b,w in W.items()});q['done'][v]=True;s.g.loose=[*getattr(s.g,'loose',[]),*[(sh,j) for j in i]]
        s.g.stiff=getattr(s.g,'stiff',set())|{(sh,int(j)) for j in np.ravel(ids)};s.g._bg=None
    def stiffen(s,ids,k=.5,bone='Jnt_C_Hip',sh=None):
        """plates that the raised thigh would crumple: a share k of them goes with the hip"""
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids));nm=[str(b) for b in q['bone']];W={bone:np.full(len(v),float(k))}
        for c in range(q['W'].shape[1]):
            for b in np.unique(q['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(q['I'][v,c]==b,q['W'][v,c],0)*(1-k)
        s.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4});q['done'][v]=True;s.g._bg=None
    def ownside(s,ids,sh=None):
        """points of a boot or legging that hang on a joint of the other leg (they stand out as a spike when the legs part) move as their nearest sound neighbour"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);nm=np.array([str(b) for b in q['bone']])
        for i in ids:
            v=np.flatnonzero(pc==i);o='_R_' if q['P0'][v,0].mean()>0 else '_L_';bad=((q['W'][v]>.01)&np.array([o in b for b in nm])[q['I'][v]]).any(1)
            if bad.any() and not bad.all():j=cKDTree(q['P0'][v[~bad]]).query(q['P0'][v[bad]])[1];q['W'][v[bad]]=q['W'][v[~bad]][j];q['I'][v[bad]]=q['I'][v[~bad]][j];q['done'][v]=True;print('  other leg:',i,int(bad.sum()))
    def follow(s,ids,on,sh=None,size=None):
        """beads, studs and buckles sewn on the piece `on`: once everything is in its place each goes, whole, wherever the nearest bit of that piece went, and moves with it (build.follow); size: it also turns with the cloth there, and is made so much smaller or larger"""
        sh=sh or s.D;s.g.follows=[*getattr(s.g,'follows',[]),*[(sh,int(i),on,size) for i in ids]];s.g.loose=[*getattr(s.g,'loose',[]),*[(sh,int(i)) for i in ids]]
    def asis(s,ids,out=.0,parts=(),gap=.004,sh=None,y=None,step=.004,fade=(1.02,1.07)):
        """a belt, plate or draped sash keeps the shape and the joints the game gave it (at most moved out evenly, out metres), and the new parts under it stay inside it: raised to the new cloth place by place a golden plate looked crushed (critics, 2026-12-28)"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);v=np.flatnonzero(np.isin(pc,ids)&((q['P0'][:,1]>y) if y else True));o=edit(s.g.m).sh[sh];P=o['P0'][v].astype(float)
        o_=np.full(len(v),float(out))
        for j in np.ravel(ids):   # a whole bodice moves out at the waist only: moved out over the chest it came through the sash laid over it (Fianna, critics, 2026-12-28)
            k=pc[v]==j
            if k.any() and P[k,1].max()>1.3:o_[k]*=np.clip((fade[1]-P[k,1])/(fade[1]-fade[0]),0,1)
        t=1+o_/np.maximum(np.hypot(P[:,0],P[:,2]),.05);q['P'][v]=P*np.c_[t,t*0+1,t];nm=[str(b) for b in o['bone']];W={}
        for c in range(o['W'].shape[1]):
            for b in np.unique(o['I'][v,c]):W[nm[b]]=W.get(nm[b],0)+np.where(o['I'][v,c]==b,o['W'][v,c],0)
        s.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4});q['done'][v]=True;s.g.loose=[*getattr(s.g,'loose',[]),*[(sh,j) for j in np.ravel(ids)]];s.g.stiff=getattr(s.g,'stiff',set())|{(sh,int(j)) for j in np.ravel(ids)};s.g._bg=None
        for k,p in enumerate(parts):s.under_plate(p,ids,sh,gap+step*(len(parts)-1-k))
        if parts and not any(p.name=='trousers' for p in parts):
            for p in s.g.parts:
                if p.name=='trousers':s.under_plate(p,parts[0],gap=.004)   # shorts below a skirt that a plate presses in   # from the innermost to the outermost: they stay apart
        s.g._bg=None
    def _bend(s,d,k,out,at,D):
        """length and way out at the old depth d (m below the belt): the first hand's breadth leaves the belt at its full length and in the line of the cloth above it, and only then turns out over the lap; bent at once it began with a ledge, like a second piece put on under the belt (critics, 2026-12-29)"""
        e=min(.16,.45*D);u=np.clip(d/e,0,1);h=e*(u**3-u**4/2)+np.clip(d-e,0,None);k2=(k*D-e/2)/max(D-e/2,1e-6)   # h: the part of d that is shortened
        k2=max(k2,.08);a=max(at,.15 if D>.3 else .09);t=np.clip(d/a,0,1);return d-(1-k2)*h,h,out*t*t*(3-2*t)
    def clothof(s,i,lo,hi,sh=None,size=60,k=60):
        """the cloth of piece i between two heights: the evenest place of its own picture there"""
        q=s.e.sh[sh or s.D];v=np.flatnonzero((s.pc(sh)==i)&(q['P0'][:,1]>lo)&(q['P0'][:,1]<hi));uv=q['uv'][v]%1*2048;t=cKDTree(uv).query_ball_point(uv,k*1.5,return_length=True);x,y=uv[np.argmax(t)];return s.g.fabric(int(max(x-k,0)),int(max(y-k,0)),int(min(x+k,2048)),int(min(y+k,2048)),size=size)
    def closed(s,i,lo=.845,hi=1.02,sh=None,f=None):
        """trousers that are open before or between the legs, because an apron or skirt hid the place (owner, 2026-12-30: "the crotch is empty"): the same cloth on the body under them, all round, from the thigh to the waist"""
        return s.pants('tight',f or s.clothof(i,.86,.97,sh),top=hi+(0 if s.g.sex=='M' else .03),hem=lo,least=.0015,most=.003,bare=(lo+.02,hi-.03),folds=.05)
    def lap(s,ids,sh=None,y0=1.0,k=.50,tilt=.30,out=.018,narrow=.25,at=.06,back=False,bone=None,mask=None,on=()):
        """on: groups of pieces (studs, clasps, pendants) that ride on the panel, each moved as a whole, 3 mm before it. mask: only these points (part of a piece). a hanging front panel, sash end or row of tabs lies over the lap whole and as one piece with the hip: below y0 its length is k of what it was, it leans forward by tilt of the old length (0: hangs straight), out metres before the cloth from at metres down, a little narrower at the end. Laid on the skirt place by place such narrow pieces crumpled (Baozi's apron, 2026-12-29). For g.last"""
        if not back and not getattr(s.g,'longlap',False):return s.short_end(ids,sh,y0,out,narrow,bone,mask,on)
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids)&(True if mask is None else mask));X=q['P0'][v].astype(float);d=(y0-X[:,1]).clip(0);sg=-1. if back else 1.;t=np.clip(d/at,0,1);t=t*t*(3-2*t);cx=np.median(X[:,0]) if narrow and len(v) else 0.
        if back or not len(v) or not getattr(s.g,'bend',False):X[:,1]+=(1-k)*d;X[:,2]+=sg*(tilt*k*d+out*t)
        else:l,h,o_=s._bend(d,k,out,at,float(d.max()));X[:,1]+=d-l;X[:,2]+=tilt*k*h*d.max()/max(float(h.max()),1e-6)+o_
        X[:,0]=cx+(X[:,0]-cx)*(1-narrow*np.clip(d/.45,0,1));q['P'][v]=X
        pv=s.pc(sh)[v]
        for j in np.unique(pv) if len(np.unique(pv))>1 else ():   # studs and clasps keep their form
            z=np.flatnonzero(pv==j);Y=q['P0'][v[z]]
            if np.ptp(Y,axis=0).max()<.07:
                P_=np.asarray(q['P0'][v[z]],float);c=P_.mean(0);dc=max(y0-c[1],0);tc=np.clip(dc/at,0,1);tc=tc*tc*(3-2*tc);X[z]=P_+[-(c[0]-cx)*narrow*np.clip(dc/.45,0,1),(1-k)*dc,sg*(tilt*k*dc+(out+.002)*tc)]
        q['P'][v]=X
        for G_ in on:   # or (pieces, size)
            G_,sz=G_ if isinstance(G_,tuple) else (G_,None)
            w=np.flatnonzero(np.isin(s.pc(sh),G_));P_=np.asarray(edit(s.g.m).sh[sh]['P0'][w],float);c=np.r_[P_[:,0].mean(),P_[:,1].max(),0];dc=max(y0-c[1],0);tc=np.clip((y0-P_[:,1].mean())/at,0,1);tc=tc*tc*(3-2*tc);e=np.radians(np.degrees(np.arctan(tilt))*tc);R=P_-[c[0],c[1],P_[:,2].mean()];R=np.c_[R[:,0],R[:,1]*np.cos(e)+R[:,2]*np.sin(e),R[:,2]*np.cos(e)-R[:,1]*np.sin(e)]*(sz or (1 if np.ptp(P_[:,1])<.1 else .75));q['P'][w]=R+[c[0]-(c[0]-cx)*narrow*np.clip(dc/.45,0,1),c[1]+(1-k)*dc,P_[:,2].mean()+sg*(tilt*k*dc+(out+.010)*tc)];s.e.weigh(sh,w,{'Jnt_C_Hip':np.ones(len(w))});q['done'][w]=True
        W={b:np.zeros(len(v)) for b in ('Jnt_C_Hip',)};o=edit(s.g.m).sh[sh];nm=[str(b) for b in o['bone']]
        for c in range(o['W'].shape[1]):
            for b in np.unique(o['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(o['I'][v,c]==b,o['W'][v,c],0)*(1-t)
        if not len(v):return
        W['Jnt_C_Hip']=W['Jnt_C_Hip']+t
        if bone:W={b:np.full(len(v),w) for b,w in bone.items()}
        s.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4});q['done'][v]=True;s.g._bg=None
    END=dict(F=.825,M=.845)
    def short_end(s,ids,sh=None,y0=1.0,out=.012,narrow=0.,bone=None,mask=None,on=(),low=None,k=.80,step=.012):
        """a front tie, sash end or tabard for the saddle: only as long as there is room between belly and saddle horn on every mount (15 cm for women, 12 for men, measured in the game's own clips), hanging straight from the belt with the hip. It keeps its own
        lower end and pattern: its cloth goes up under the belt instead of being pressed together. The longer ends laid forward over the lap stood out like boards on the armoured horse, whose riders lean back, and went into the horn (owner, 2026-12-30)"""
        sh=sh or s.D;q=s.e.sh[sh];v=np.flatnonzero(np.isin(s.pc(sh),ids)&(True if mask is None else mask))
        if not len(v):return
        X=q['P0'][v].astype(float);d=(y0-X[:,1]).clip(0);D=float(d.max());L=max(y0-(low or s.END[s.g.sex]+getattr(s.g,'endlow',0.)),.05);cx=np.median(X[:,0]);k=min(1.,max(k,L/max(D,1e-6))) if D>L else 1.;cut=max(D*k-L,0.);e=d*k-cut;top=(d>0)&(e<0);e=np.where(d>0,np.maximum(e,0),0)
        # what comes up hangs where the panel hung at that height
        t=np.clip(e/.05,0,1);t=t*t*(3-2*t);r=np.argsort(X[:,1]);Yg=np.arange(X[:,1].min()-.01,X[:,1].max()+.02,.01);n_=np.histogram(X[:,1],np.r_[Yg,Yg[-1]+.01])[0];z_=np.histogram(X[:,1],np.r_[Yg,Yg[-1]+.01],weights=X[:,2])[0];ok=n_>0;prof=gaussian_filter1d(np.interp(Yg,Yg[ok],(z_/np.maximum(n_,1))[ok]),2.,mode='nearest');zp=lambda y:np.interp(y,Yg,prof)
        u=d>0;Y=np.where(u,y0-e,X[:,1]);Z=np.where(u,np.minimum(zp(Y),zp(y0)+.02)+(X[:,2]-zp(X[:,1]))*k+min(out,.014)*t-.012*top,X[:,2]);z0=float(zp(y0));X=np.c_[np.where(u,cx+(X[:,0]-cx)*(1-narrow*.3*np.clip(e/.2,0,1)),X[:,0]),Y,Z];q['P'][v]=X
        full=np.zeros(len(q['P']),bool);full[v[top]]=True;s.e.cover(sh,np.flatnonzero(full))
        W={b:np.zeros(len(v)) for b in ('Jnt_C_Hip',)};o=edit(s.g.m).sh[sh];nm=[str(b) for b in o['bone']];h=np.clip(d/.05,0,1)
        for c in range(o['W'].shape[1]):
            for b in np.unique(o['I'][v,c]):W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(o['I'][v,c]==b,o['W'][v,c],0)*(1-h)
        W['Jnt_C_Hip']=W['Jnt_C_Hip']+h;s.e.weigh(sh,v,{b:w for b,w in W.items() if w.max()>1e-4});q['done'][v]=True
        for G_ in on:
            G_,sz=G_ if isinstance(G_,tuple) else (G_,None);w=np.flatnonzero(np.isin(s.pc(sh),G_));P_=np.asarray(edit(s.g.m).sh[sh]['P0'][w],float);c=P_.mean(0);e_=max(y0-c[1],0)*k-cut
            if y0>c[1] and e_<.012:s.drop([*np.ravel(G_)],sh);continue
            q['P'][w]=(P_-c)*(sz or 1.)+[cx+(c[0]-cx)*(1-narrow*.2),y0-e_ if y0>c[1] else c[1],z0+min(out,.014)+.05*max(e_,0)+.004+(np.ptp(P_[:,2])/2 if np.ptp(P_[:,2])<.05 else .01)];s.e.weigh(sh,w,{'Jnt_C_Hip':np.ones(len(w))});q['done'][w]=True
        s.g._bg=None
    def cords(s,ids,ends,low,z=-.155,x=None,sh=None):
        """cords with tassels that trail far behind on foot: cut at the height low and hanging straight down behind the seat from where they leave the knot, each with its own tassel (ends: the pieces of the tassel, one list per cord; None: found). They lay stiffly in the air over the horse's back (Ursula, 2026-12-30)"""
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);o=edit(s.g.m).sh[sh]
        for k,(i,E) in enumerate(zip(ids,ends)):
            v=np.flatnonzero(pc==i);P=np.asarray(o['P0'][v],float);y0=float(P[:,1].max());Y=np.arange(P[:,1].min(),y0+.01,.01);b=np.clip(((P[:,1]-Y[0])/.01).astype(int),0,len(Y)-1);n=np.bincount(b,minlength=len(Y));c=np.array([gaussian_filter1d(np.interp(Y,Y[n>0],(np.bincount(b,P[:,a],len(Y))/np.maximum(n,1))[n>0]),2.) for a in(0,2)]).T
            f=lambda y,a:np.interp(y,Y,c[:,a]);t=np.clip((y0-.02-P[:,1])/.06,0,1);t=t*t*(3-2*t);z0=np.minimum(f(P[:,1],1),z)
            # where the cord already hangs behind the seat it keeps its place; from there on it falls straight
            zc=np.maximum(f(P[:,1],1),z);xc=f(P[:,1],0);xe=xc if x is None else xc+(np.sign(c[:,0].mean())*x-xc)*t
            X=np.c_[P[:,0]-xc+xe,P[:,1],zc+(P[:,2]-f(P[:,1],1))*.7];q['P'][v]=X;s.e.weigh(sh,v,{'Jnt_C_Hip':np.ones(len(v))});q['done'][v]=True
            s.e.cover(sh,v[P[:,1]<low]);e_=P[P[:,1]<Y[0]+.02].mean(0)
            if E is None:   # every piece at the cord's lower end, on its own side
                ce=np.array([[*[o['P0'][pc==j_].mean(0)[a_] for a_ in range(3)],np.ptp(o['P0'][pc==j_],0).max()] if (pc==j_).any() else [9,9,9,9] for j_ in range(int(pc.max())+1)]);E=[j_ for j_ in range(len(ce)) if j_ not in ids and ce[j_,3]<.2 and np.linalg.norm(ce[j_,:3]-e_)<.14 and ce[j_,1]<e_[1]+.03 and ce[j_,0]*e_[0]>=0]
            w=np.flatnonzero(np.isin(pc,E));T=np.asarray(o['P0'][w],float);top=T[T[:,1]>T[:,1].max()-.01].mean(0);j=np.abs(P[:,1]-low)<.012
            q['P'][w]=T-top+np.r_[X[j].mean(0)[0],low+.004,X[j].mean(0)[2]];s.e.weigh(sh,w,{'Jnt_C_Hip':np.ones(len(w))});q['done'][w]=True
        s.g._bg=None
    def forward(s,nums=None,y0=1.0,k=.5,tilt=.42,out=.018,narrow=0.,at=.06,lo=24.,hi=56.,step=.004,back=False):
        """the middle of an own skirt (the parts drape.wear made, all or those numbered nums) hangs whole over the lap as lap() lays a panel, and passes evenly, between lo and hi degrees from the front, into the cloth on the thighs: laid on the
        raised lap the whole length was pressed into a hand's breadth there and aprons and drapery came out crushed (Mikaela, Mu, Gilchris; critics, 2026-12-29). To be called in build(); build.make carries it out right after drape.wear,
        so that what follow() sews on goes along"""
        if not getattr(s.g,'longlap',False) and not os.environ.get('FWD'):return   # laid in the game's own poses (drape.SEATS) the skirt's front falls by itself
        s.g.fronts=[*getattr(s.g,'fronts',[]),lambda:s._forward(nums,y0,k,tilt,out,narrow,at,lo,hi,step,back)]
    def _forward(s,nums,y0,k,tilt,out,narrow,at,lo,hi,step,back):
        from drape import turned
        j=0;sg=-1. if back else 1.
        for p in s.g.parts:
            if not p.name.startswith('own ') or (nums is not None and int(p.name[4:]) not in nums):continue
            for L in p.L:
                if 'O' not in L or not len(L['F']):continue
                O=np.asarray(L['O'],float);P=np.asarray(L['P'],float);w=np.clip((hi-np.abs(np.degrees(np.arctan2(O[:,0],sg*O[:,2]))))/(hi-lo),0,1);w=w*w*(3-2*w)*(O[:,1]<y0)
                # where the cloth is turned up at the hem, the hem runs evenly from its full length before to that line at the sides
                e=L['lw']-(L['lw']-O[:,1].min())*w;Y=np.maximum(O[:,1],e);F=np.asarray(L['F']);L['F']=F[~(O[F][:,:,1]<e[F]-1e-4).all(1)]
                d=(y0-Y).clip(0);t=np.clip(d/at,0,1);t=t*t*(3-2*t);X=O.copy();D_=max(float((d*(w>.5)).max()),.05);l,h,o_=(d*k,d,(out+step*j)*t) if back or not getattr(s.g,'bend',False) else s._bend(d,k,out+step*j,at,D_);X[:,1]=Y+d-l;X[:,2]+=sg*(tilt*k*(d if h is d else h*D_/max(float(s._bend(np.array([D_]),k,0,at,D_)[1][0]),1e-6))+o_);X[:,0]*=1-narrow*np.clip(d/.45,0,1)
                X[:,2]-=sg*.0035*t*L['inner'];Q=P*(1-w[:,None])+X*w[:,None]   # the inside of the cloth 3 mm behind its outside: in one another they showed as specks
                W={b:np.broadcast_to(np.asarray(x,float),(len(P),))*(1-w*t) for b,x in L['W'].items()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+w*t;L['N']=turned(O,Q,L['N0'],L['F']);L['P']=Q;L['W']=W
            j+=1
        s.g._bg=None
    def firm(s,lo=.86,hi=.92,names=('own',)):
        """the laid cloth just under the belt goes with the hip alone: with a share of the raised thigh it rose over the belt (Goliath, 2026-12-29). For g.last"""
        for p in s.g.parts:
            if not p.name.startswith(tuple(names)):continue
            for L in {id(l):l for l in p.L}.values():
                y=np.asarray(L['P'],float)[:,1];t=np.clip((y-lo)/(hi-lo),0,1);t=t*t*(3-2*t);W={b:np.broadcast_to(np.asarray(w,float),(len(y),))*(1-t) for b,w in L['W'].items()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+t;L['W']=W
    def under_plate(s,p,ids,sh=None,gap=.004,slope=.35):
        """the new cloth p goes in under a belt or plate and comes out again below it in a soft curve, measured from the middle of the body (measured from each leg, as kit.inside does, a skirt tore open at its middle behind)"""
        sh=sh or s.D
        if isinstance(ids,Part):q=ids.L[0];f=q['F']
        else:q=s.e.sh[sh];f=s.e.faces(sh,0);f=f[np.isin(s.pc(sh)[f[:,0]],ids)];f=f[(q['drop'][f]!=9).all(1)]
        if not len(f):return
        g=(np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)+1/3)/9;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];X=np.einsum('ij,fjk->fik',g,q['P'][f]).reshape(-1,3)
        if not isinstance(ids,Part):_,r,b=s.g.polar(X);X=X[r>skin(s.g.kind,X[:,1],b)-.004]   # what of a plate or bodice lies inside the body does not count
        r=np.hypot(X[:,0],X[:,2]);a=np.degrees(np.arctan2(X[:,0],X[:,2]))%360;G=np.full((160,90),9.);np.minimum.at(G,(np.clip((X[:,1]/.01).astype(int),0,159),(a/4).astype(int)%90),r)
        for n in range(16):   # one cell wider as it is, then rising gently away from the plate's edge
            c=.01*slope*(n>0);V=np.pad(G,((1,1),(0,0)),constant_values=9.);G=np.minimum.reduce([G,np.roll(G,1,1)+c,np.roll(G,-1,1)+c,V[2:]+c,V[:-2]+c])
        E=np.where(G>5,.40,G);E=gaussian_filter(np.minimum(E,.40),1.,mode=('nearest','wrap'))-gap
        for L in {id(l):l for l in p.L}.values():
            P=L['P'];o=P.copy();r=np.maximum(np.hypot(P[:,0],P[:,2]),1e-6);a=np.degrees(np.arctan2(P[:,0],P[:,2]))%360/4-.5;y=np.clip(P[:,1]/.01-.5,0,158);i=y.astype(int);j=np.floor(a).astype(int);u=y-i;w=a-j;j0,j1=j%90,(j+1)%90
            R=(E[i,j0]*(1-w)+E[i,j1]*w)*(1-u)+(E[i+1,j0]*(1-w)+E[i+1,j1]*w)*u;t=np.minimum(1,np.maximum(R,.05)/r);P[:,0]*=t;P[:,2]*=t
            if p.back:s.g._thick(L,o)
        if p.name=='trousers':s.g._grid(p.L[0])
    def loose(s,i,keep,sh=None):
        """of a piece made of separate bits (a row of flaps) only those stay whose middle keep(direction -180..180 with the left side positive, height) wants"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);f=s.e.faces(sh,0);f=f[pc[f[:,0]]==i];P=q['P'];n=len(P);ix=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();G=ix[f];l=connected_components(coo_matrix((np.ones(2*len(G)),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(ix.max()+1,)*2),False)[1][ix];gone=[]
        for c in np.unique(l[f]):
            v=np.flatnonzero((l==c)&(pc==i));m=P[v].mean(0)
            if not keep(np.degrees(np.arctan2(m[0],m[2])),m[1]):gone+=list(v)
        s.e.cover(sh,np.array(gone,int));return len(np.unique(l[f])),len(gone)
    def waist(s,parts,y0=1.03,y1=1.11,k=.85,bone=None):
        """the top of a new skirt goes along with the back, so that it does not open under a belt that hangs on the spine"""
        bone=bone or next(b for b in s.e.pal if re.fullmatch('Jnt_C_Spine1?',b))
        for p in parts:
            for x in {id(l):l for l in p.L}.values():
                W=x['W'];t=np.clip((x['P'][:,1]-y0)/(y1-y0),0,1)*k
                for b in W:W[b]=W[b]*(1-t)
                W[bone]=W.get(bone,0)+t
    def robe(s,f,cloth,edge,ring,chain,H,lap=14.,slit=(82.,98.),over=(),top=1.05,ink=(60,50,40),front=.05,back=.125,flare=.17,drops=True,tie=None,rings=.075):
        """a long robe of four bordered panels over a pale skirt, short: the panels with their woven edge, the ringed emblem and the tassels, open before and at the sides where the pale cloth with its row of rings shows"""
        side=lambda x:H+front*np.exp(-(np.asarray(x)/32.)**2)+back*np.exp(-((180-np.asarray(x))/48.)**2);D=[]
        d=[s.pleats(30,1.0,H+.03,dark(cloth))]+([s.frieze(chain,H+.040,H+.012,r=.20)] if chain is not None else [])
        s.skirt(cloth,lambda x:side(x),top=top,name='under',on=[],over=[],flare=flare,lift=.003,level=True,pleats=30,depth=.004,decos=d)
        for k,(a0,a1) in enumerate(((lap,slit[0]),(slit[1],180.-lap*.8))):
            def draw(c,a0=a0,a1=a1):
                x=np.linspace(a0-3,a1+3,80);b=side(x)+.022;w=5.2
                m=c.poly(np.r_[np.c_[x,b+.034],np.c_[x,b-.04][::-1]]);c.put(m,edge,up=.6);c.ink(c.line(np.c_[x,b+.034],1.2),1.,ink);c.ink(c.line(np.c_[x,b+.008],.9),.8,ink)
                for q0,q1 in((a0-4,a0+w),(a1-w,a1+4)):m=c.poly([(q0,1.3),(q1,1.3),(q1,.5),(q0,.5)])*(1 if True else 0);c.put(m,edge,up=.6)
                for q in(a0+w,a1-w):c.ink(c.line([(q,1.3),(q,float(side(q))+.056)],1.2),1.,ink)
                for t in np.arange(a0-2,a1+3,1.5):y=float(side(t))+.022;c.groove(c.line([(t,y+.007),(t+.15,y-.02)],1.3),.9,ink)
                if ring is not None:s.emblem(ring,(a0+a1)/2,float(side((a0+a1)/2))+.056+rings/2,rings,r=.20,up=.7)(c)
            s.skirt(f,lambda x:side(x)+.022,top=top,name='panel %d'%k,span=(a0,a1),on=[],over=list(over) if k==0 else [],flare=flare,lift=.012,level=True,pleats=0,decos=[draw])
    def tab(s,f,cut_,c,lo,w=12.5,top=1.02,point=.030,lift=.013,flare=.10,name=None,on=(),side=(1,-1),r=.17,cloth=None,decos=(),**k):
        """a hanging tab or loincloth of the outfit, before (c=0) or behind (c=180): cut_ its picture, drawn whole between top and lo; w its half width in degrees, point how much its middle hangs lower"""
        t=top-(0 if s.g.sex=='M' else .03);d=([s.emblem(cut_,c,(t+lo)/2,t-lo,r=r)] if cut_ is not None else [])+list(decos);return s.skirt(f,lambda x:lo+point*np.abs(x-c)/w,top=top,on=list(on),name=name or('skirt front' if c==0 else 'skirt back'),span=(0.,w) if c==0 else (c-w,c+0. if c==180 else c+w),flare=flare,lift=lift,level=True,side=side,decos=d,**k)
    def knee(s,kind,f,w=.054,y0=None,y1=None,lines=None,stamps=(),more=None,dome=.010,lift=.004,gem=None,at=2,flare=None):
        """a guard for the knee. gem=(fabric, height, half size)"""
        c0=.545 if not s.F else .520;y0=y0 or c0+.085;y1=y1 or c0-.105;o=kind if hasattr(kind,'exterior') else s.outline(kind,w,y0,y1)
        def draw(c):
            r=lines if lines is not None else [(0,4.,f.dyed(k=1.10))];s.border(c,o,r)
            if more:more(c)
            for r in stamps:cu,y,h=r[:3];x=h*cu.shape[1]/cu.shape[0]/2;c.stamp(cu,[(-x,y+h/2),(x,y+h/2),(x,y-h/2),(-x,y-h/2)],mu=r[3] if len(r)>3 else f.mu,up=.8,relief=1.3)
            if gem:G,y,h=gem;m=c.poly([(0,y+h),(h*.66,y),(0,y-h),(-h*.66,y)]);b=c.poly([(0,y+h*1.4),(h*.95,y),(0,y-h*1.4),(-h*.95,y)]);c.put(b,f.dyed(k=1.12),up=1.2);c.ink(b,1.1,dark(f));c.put(m,G,up=1.4);c.ink(m,1.1,dark(G));c.light(c.poly([(-h*.1,y+h*.7),(h*.25,y+h*.15),(-h*.35,y+h*.05)]),.45)
            c.ink(c.shape(o.buffer(-.001)),1.2,dark(f))
        def W(V):   # its middle goes with the kneecap, its top leans with the thigh, its point with the shin
            j=s.g.J[1][1]+.015;t=(V[:,1]-j+.01)/.075;u=np.clip(t,0,1);u=u*u*(3-2*u)*.96;d=np.clip(-t,0,1)*.62;e='L' if V[:,0].mean()>=0 else 'R';h=next(x for x in('Jnt_%s_Leg1'%e,'Jnt_%s_Leg1Twist'%e) if x in s.e.pal);return {h:u,'Jnt_%s_Leg2'%e:d,'Jnt_%s_Knee'%e:1-u-d}
        return s.tone(s.g.panel('knee',o,draw,at=at,lift=lift,thick=.006,dome=dome,round_=.005,fabric=f,W=W,flare=flare),255)
    def tube(s,name,f,y0,y1,decos=(),out=.0085,res=(900,600),bone=None,over=True):
        """a greave, cuff, wrap or garter close round the leg"""
        E=out if callable(out) else (lambda y,a,o:np.full(len(y),out))
        def draw(c):
            for q in decos:q(c)
        q=s.g.trousers('CD_005x',0,y0,y1,draw,fabric=f,folds=0.,ease=E,res=res);q.name=name;s.tone(q)
        if bone:s.g.bind(q,bone)
        if over and s.p is not None:s.g.inside(s.p,q,gap=.003)
        return q
    def strap(s,y,h,f,decos=(),gap=.002,name='strap'):
        """a belt round the leg over the trousers, pulled into them a little"""
        def out(yy,a,o):
            a=np.asarray(a);R=np.stack([s.g.under(np.full(np.shape(a),y),a+k) for k in np.arange(-15,16,5)]).mean(0);return R-skin(s.g.kind,yy,a)+gap
        q=s.tube(name,f,y+h/2,y-h/2,decos,out=out,over=False)
        for L in s.p.L:
            sd,r,a=s.g.polar(L['P']);k=np.clip(1.6-np.abs(L['P'][:,1]-y)/h,0,1);R=skin(s.g.kind,L['P'][:,1],a)+out(L['P'][:,1],a,0)-.003;t=np.where(k>0,1-k*np.clip(1-R/np.maximum(r,1e-6),0,1),1);cx,cz=s.g.axis(L['P'][:,1]);L['P'][:,0]=sd*(cx+(L['P'][:,0]*sd-cx)*t);L['P'][:,2]=cz+(L['P'][:,2]-cz)*t
        s.g._grid(s.p.L[0]);return q
    def wraps(s,ink,n=8,y0=.55,y1=.30):
        """cloth wound round the leg"""
        def d(c):
            for i,y in enumerate(np.linspace(y0,y1,n+1)):x=np.linspace(-120,300,60);l=np.c_[x,y+(1 if i%2 else -1)*.012*np.sin(np.radians(x+20))-.006];c.groove(c.line(l,1.3),1.,ink);c.shade(gaussian_filter(np.roll(c.line(l,5),int(c.mm(4)),0),c.mm(3))*.5)
        return d
    def cross(s,f,y0,y1,n=4,mm=8):
        """ribbons wound crosswise"""
        def d(c):
            v=np.linspace(y0,y1,n+1)
            for a,b in zip(v,v[1:]):
                for k in(1,-1):x=np.linspace(-215,215,80);m=c.line(np.c_[90+x,(a+b)/2+k*(a-b)/2*np.cos(np.radians(x))],mm);c.put(m,f,up=1.3,ao=.6,aomm=3);c.ink(m,1.1,dark(f))
        return d
    # footwear
    @staticmethod
    def dye(base,trims=(),k=1.,ref=None,nm=1):
        """colours of the outfit on a borrowed picture: base for all, trims [((r,g,b) there, tolerance, fabric)]; light and dark stay as painted"""
        def d(R,cm):
            a=R[0][:,:,:3].astype(np.float32);l=lum(a);M=[(base,np.ones(l.shape))]
            for c,t,f in trims:M.append((f,np.clip((t-np.linalg.norm(a-np.array(c,np.float32),axis=2))/12+.5,0,1)))
            o=np.zeros_like(a);mu=R[2].astype(np.float32)
            for i,(f,m) in enumerate(M):
                w=m>.5
                for _,m2 in M[i+1:]:w&=m2<.5
                r=ref if ref and i==0 else np.percentile(l[w],60) if w.any() else 128;c=np.clip(f.col[None,None]*np.clip(l/max(r,1),.12,1.35)[:,:,None]*k,0,255);o=o*(1-m[:,:,None])+c*m[:,:,None];mu=mu*(1-m[:,:,None])+np.array(f.mu,np.float32)*m[:,:,None]
            q=R[0].copy();q[:,:,:3]=o.clip(0,255);n=R[1] if nm==1 else (127+(R[1].astype(np.float32)-127)*nm).clip(0,255).astype(np.uint8);return [q,n,mu.clip(0,255).astype(np.uint8)]
        return d
    BOOT={'tall':('CD_106',[1,2],.44),'soft':('CD_108',[8,9],.21),'ankle':('CD_051',[5,6],.16),'corded':('CD_051',[5,6,28,29,37,38,40,41],.16),'plate':('CD_047y',[15,16],.17),'low':('CD_032',[6,7],.12),'work':('CD_131',[2,3,6,7,8,9],.23),
        'Ftall':('CD_041',[11,12],.45),'Fsoft':('CD_049y',[5,6],.35),'Flow':('CD_091',[6,7],.26),'Fcuff':('CD_145',[4,5,15,16],.28),'Fcourt':('CD_002x',[7,8,9,10],.48),'Fband':('CD_309b',[3,4,7,8,11,12],.19)}
    def boots(s,base,top=.42,decos=(),trims=(),foot='soft',out=.009,k=1.,cuff=None,shaft=None,strap=None):
        """a tall boot: a foot of the game's own and a shaft; cuff=(fabric, height, decos): turned over at the top; shaft: its cloth, if not the foot's; strap: fabric of the strap over the seam at the ankle (of itself the cuff's)"""
        h=s.BOOT[foot][2];lo=max(h-.06,.10) if not s.F else max(h-.07,.13);q=s.shoes(foot,base,trims,k,top=lo+.022 if h>.2 else None);s.g.bare(-.2,top-.012);over=h>.2
        t=s.tube('shaft',shaft or base,top,lo,decos,out=lambda y,a,o:np.where(y<h+.01,.0095 if over else .004,out*np.clip(.45+(y-h)/.05,.45,1) if not over else out),over=False);s.g.inside(q,t,gap=.0025) if over else s.g.inside(t,q,gap=.0025);r=[q,t]
        if cuff:f,hc,dc=cuff;c=s.tube('cuff',f,top+.004,top-hc,dc,out=out+.005,over=False);r.append(c)
        if over and strap is not False:f=strap or (cuff[0] if cuff else base.dyed(k=.75));r.append(s.tube('strap',f,lo+.018,lo-.012,[s.ring(lo+.0145,1.6,f.dyed(k=.55)),s.ring(lo-.0085,1.6,f.dyed(k=.55))],out=lambda y,a,o:.0135+.0015*np.sin(np.clip((y-lo+.012)/.03,0,1)*np.pi),over=False,res=(900,60)))
        if getattr(s,'p',None) is not None:
            for x in r[1:]:s.g.inside(s.p,x,gap=.003)
        return r
    def shoes(s,kind,base,trims=(),k=1.,top=None,over=True,**kw):
        """boots of the game's own, repainted in the outfit's leather, for who goes barefoot. top: they end at this height"""
        donor,ids,h=s.BOOT[kind];h=min(h,top or 9);top=top or (h if kind=='soft' else None)
        if top:kw['move']=lambda P:np.c_[P[:,0],np.where(P[:,1]>top,top+.03*(P[:,1]-top),P[:,1]),P[:,2]]
        s.g.bare(-.2,h-.03);q=s.g.borrow(donor,ids,s.dye(base,trims,k,nm=.4 if kind=='Flow' else 1),**{'shape':DSH(donor),'name':'shoe',**kw});q.top=h;return s.tone(q)
