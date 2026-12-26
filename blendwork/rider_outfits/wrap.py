"""The lower half of an outfit for the saddle, made of the outfit's own skirt (owner, 2026-12-26: "THE LOWER BODY SHOULD MATCH THE UPPER BODY IN DESIGN AND QUALITY"): every layer that hangs
round both legs is laid round each leg, like a divided riding skirt, with its own vertices, picture, folds, trim and ornaments; nothing is cut and no new cloth is made. Above the hip it stays as it is.
A point keeps its direction round the body (0 in front, 180 behind) as one round the leg: the middle in front becomes the inside of the leg, the side stays the side. Its distance is the leg of this body
type with what the outfit wears there, plus the room the skirt has, plus what this layer lay outside the innermost one. Weights: hipref, the bending of the game's own mounted outfits."""
import numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.spatial import cKDTree
import hipref
from legfit import skin,polar,axis,B,THICK
ARM='Arm|Hand|Finger|Wrist|Elbow|Thumb|Clavicle'
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
G=(np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)+1/3)/7;G=G[G.sum(1)<1];G=np.c_[G,1-G.sum(1)]
BETWEEN={}   # faces that went because they hung between the legs
from numba import njit
from rideredit import vnormals
@njit(cache=True)
def _seen(Q,F,H,Wd):
    zb=np.full((H,Wd),-1.);id_=np.full((H,Wd),-1)
    for t in range(len(F)):
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        if max(x0,x1,x2)-min(x0,x1,x2)>Wd/4:continue
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:zb[y,x]=z;id_[y,x]=t
    return id_
def seen(Q,f):
    """which faces one sees from outside, all round the body: Q direction (-180..180), height, distance"""
    H,W=500,1440;q=np.c_[(Q[:,0]+180)/360*W,Q[:,1]/1.*H,Q[:,2]];i=_seen(q,f,H,W);o=np.zeros(len(f),bool);o[i[i>=0]]=True;x=q[f][:,:,0];return o|(np.ptp(x,axis=1)>W/4)
def points(P,f):return np.einsum('ij,fjk->fik',G,P[f]).reshape(-1,3)
def fill(R,bad,s=(1,1)):
    """a table (height, direction) smoothed, its empty places from their neighbours"""
    k=(R!=bad).astype(float);v=np.where(k>0,R,0);out=np.full(R.shape,np.nan)
    for z in(1,2,4,9,20):
        a=gaussian_filter(v,(s[0]*z,s[1]*z),mode='nearest');b=gaussian_filter(k,(s[0]*z,s[1]*z),mode='nearest');out=np.where(np.isnan(out)&(b>.02),a/np.maximum(b,1e-9),out)
    return np.where(np.isnan(out),np.nanmedian(out),out)
def upper(e,n):
    """share of each vertex on what hangs from the shoulders, arms or neck (capes, sleeves, scarves)"""
    import re
    b=e.b
    if not hasattr(e,'_up'):
        e._up=set()
        for i,x in enumerate(b.name):
            j=i
            while j>=0 and not re.search(r'_(Hip|Spine\d?|Neck|Head|Clavicle|Shoulder|Arm\d|Hand|Leg\d|Foot|Toe|Breast)$',b.name[j]):j=b.par[j]
            if j>=0 and j!=i and re.search('Spine[2-9]|Neck|Head|Clavicle|Shoulder|Arm|Hand|Breast',b.name[j]):e._up.add(x)
    q=e.sh[n];return (q['W']*np.array([str(x) in e._up for x in q['bone']])[q['I']]).sum(1)
def worn(e,skip):
    """how far what the outfit wears on the leg itself (boots, stockings, guards: not the vertices skip) reaches from the leg's line, by side, height (2 cm) and direction (10 degrees)"""
    R=np.zeros((2,60,36))
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[e.kept(n,0)];l=e.on(n,'Leg|Foot|Knee|Toe|Thigh');k=(l>.6)&~skip[n];f=f[k[f].all(1)]
        if not len(f):continue
        p=points(P,f);p=p[(p[:,1]>.12)&(p[:,1]<.95)];sd,_,_,r,a=polar(e,p);np.maximum.at(R,((sd<0).astype(int),(p[:,1]/.02).astype(int).clip(0,59),(a/10).astype(int)%36),np.where(r<.2,r,0))
    R=np.maximum(R,np.maximum(np.roll(R,1,2),np.roll(R,-1,2)));return np.maximum(R,np.maximum(np.roll(R,1,1),np.roll(R,-1,1)))
def legtop(e,skip):
    """up to which height each leg is really there (skin, stockings, boots: not the vertices skip): many outfits have none under a long skirt"""
    g=np.zeros((2,45,12),bool)
    for n,q in e.sh.items():
        if 'hadow' in n or 'Gradation' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[e.kept(n,0)];k=(e.on(n,'Leg|Foot|Toe|Knee|Thigh|Hip')>.5)&~skip[n];f=f[k[f].all(1)]
        if not len(f):continue
        p=points(P,f);p=p[(p[:,1]<.9)&(p[:,1]>0)&(np.abs(p[:,0])>.01)];sd,_,_,r,a=polar(e,p);k=r<.16;g[(sd[k]<0).astype(int),(p[k,1]/.02).astype(int),(a[k]/30).astype(int)%12]=True
    o=[]
    for c in g.sum(2)>=8:
        t=5
        while t<45 and c[t]:t+=1
        o.append(t*.02)
    return min(o)
def linings(e,HID,nin):
    """the inside of a skirt that is open at the back or in front: seen through the opening, so it comes back there"""
    from scipy.ndimage import maximum_filter
    for l in range(4):
        for sd in(1,-1):
            F_=[];Q_=[];w_=[];o_=0
            for n in {n for n,_ in HID}:
                if l>=len(e.S[n][2]):continue
                q=e.sh[n];P=q['P'];s0,_,_,r,a=polar(e,P);f=e.faces(n,l);Q=np.c_[(a+90)%360-180,P[:,1],r];me=s0[f].sum(1)*sd>0;Q_.append(Q);F_.append(f[e.kept(n,l)&me&(P[f][:,:,1].max(1)<.93)]+o_);w_.append((n,f,Q,me));o_+=len(P)
            if not F_:continue
            Q=np.concatenate(Q_);i1=_seen(np.c_[(Q[:,0]+180)*4,Q[:,1]*500,Q[:,2]],np.concatenate(F_),500,1440);op=(i1<0)[:, ::8];ys=np.flatnonzero((i1>=0).any(1))
            if not len(ys):continue
            op[:ys[0]]=False;op=np.concatenate([op]*3,1);op=maximum_filter(op,(9,81))[:,180:360];c_=0   # 81 columns of 2 degrees
            for n,f,Q,me in w_:
                h=HID.get((n,l))
                if h is None:continue
                i=np.flatnonzero(h&me&nin[n][f].all(1));m=Q[f[i]].mean(1);far=np.ptp(Q[f[i]][:,:,0],axis=1)>180;m[far,0]=179;x=np.zeros(len(f),bool);x[i]=op[(m[:,1]*500).astype(int).clip(0,499),(((m[:,0]+360)%360)/2).astype(int)%180];c_+=x.sum()
                if x.any():e.sh[n]['xf'][l]=e.sh[n]['xf'][l]&~x;HID[n,l]=h&~x
            if l==0:print(e.m,'holes: linings back',sd,int(c_))
def holes(e,HID):
    """cloth that was hidden under another layer comes back where the leg would show through a hole now"""
    for l in range(4):
        for sd in(1,-1):
            F_=[];Q_=[];C_=[];w_=[];o_=0
            for n in {n for n,_ in HID}:
                if l>=len(e.S[n][2]):continue
                q=e.sh[n];P=q['P'];s0,_,_,r,a=polar(e,P);f=e.faces(n,l);c=HID.get((n,l),np.zeros(len(f),bool));sg=np.where(q['P0'][:,0]>=0,1,-1);c=c&((np.abs(sg[f].sum(1))==3)|(P[f][:,:,1].min(1)>.845))
                i=np.flatnonzero((e.kept(n,l)|c)&(s0[f].sum(1)*sd>0)&(P[f][:,:,1].max(1)<.93)&(np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)>1e-9));Q_.append(np.c_[(a+90)%360-180,P[:,1],r]);F_.append(f[i]+o_);C_.append(c[i]);w_.append((n,i));o_+=len(P)
            if not F_:continue
            f=np.concatenate(F_);c=np.concatenate(C_);Q=np.concatenate(Q_)
            if not c.any():continue
            Q=np.c_[(Q[:,0]+180)*4,Q[:,1]*500,Q[:,2]];i1=_seen(Q,f[~c],500,1440);i2=_seen(Q,f,500,1440);g=np.bincount(i2[(i1<0)&(i2>=0)],minlength=len(f))>2;g&=c;k=0
            for n,i in w_:
                x=np.zeros(len(e.faces(n,l)),bool);x[i]=g[k:k+len(i)];k+=len(i)
                if x.any():e.sh[n]['xf'][l]=e.sh[n]['xf'][l]&~x
            if l==0:print(e.m,'holes closed',sd,int(g.sum()))
def ears(e,skip,turns=8):
    """what the taken faces leave hanging: points and slivers along a new edge go, so that the edge is even; edges the outfit had itself stay"""
    for n,k in skip.items():
        if not k.any():continue
        P=e.sh[n]['P0'];key=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel()
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);x=key[f];N=int(key.max())+1;E=np.sort(np.stack([x[:,[0,1]],x[:,[1,2]],x[:,[2,0]]],1),2);E=E[:,:,0].astype(np.int64)*N+E[:,:,1];u,i=np.unique(E,return_inverse=True);i=i.reshape(-1,3);first=np.bincount(i.ravel(),minlength=len(u))
            can=k[f].all(1)&(e.sh[n]['P'][f][:,:,1].max(1)<.86);c=0
            for _ in range(turns):
                a=e.kept(n,l);h=np.bincount(i[a].ravel(),minlength=len(u));one=h[i]==1;new=one&(first[i]>1);g=a&can&(one.sum(1)>=2)&new.any(1)
                if not g.any():break
                e.lose(n,l,g);c+=g.sum()
            if l==0 and c:print(e.m,'points and slivers gone',n,c)
def _cover(b,y,f,r=.09):
    """cloth on a flat map round a leg or the body (3 mm a point, two turns wide), and the same without what is narrower than 2*TH"""
    H,W=334,int(2*np.pi*r/.024)*8;q=np.c_[(b%360)/360*W,y/.003,np.zeros(len(b))];x=q[f][:,:,0];far=np.ptp(x,axis=1)>W/2;C=np.zeros((H,2*W),bool)
    for s in(0,W):
        x=q[f][:,:,0]+s;x=np.where((far[:,None])&(x-s<W/2),x+W,x);z=np.stack([x,q[f][:,:,1],np.zeros(x.shape)],2).reshape(-1,3);C|=_seen(z,np.arange(len(z)).reshape(-1,3),H,2*W)>=0
    C[:,:W//4]|=C[:,W:W+W//4];C[:,2*W-W//4:]|=C[:,W-W//4:W]
    return C,W
def _thin(b,y,f,th,r=.09,isle=.006):
    """share of each face that lies in cloth narrower than 2*th"""
    from scipy.ndimage import distance_transform_edt as edt,label
    if not len(f):return np.zeros(0)
    C,W=_cover(b,y,f,r);i=edt(C)>th/.003;O=edt(~i)<=th/.003+1
    bb=(b%360)[f];bb=np.where((np.ptp(bb,axis=1)[:,None]>180)&(bb<180),bb+360,bb);x=np.einsum('ij,fj->fi',G,bb)/360*W;v=np.einsum('ij,fj->fi',G,y[f])/.003;x=np.where(x<W/2,x+W,x)
    if isle:   # and what lies alone, smaller than isle (m2)
        L,N=label(C,np.ones((3,3)));z=np.bincount(L.ravel())*9e-6;z[0]=0;O&=~((L>0)&(z[L]<isle))
    return 1-O[v.astype(int).clip(0,C.shape[0]-1),x.astype(int).clip(0,2*W-1)].mean(1)
def strips(e,skip,th=.014):
    """narrow strips and scraps that the outfit did not have: what is left of a layer whose other faces went, or a last bit of a train below the hem"""
    for l in range(4):
        c=[0,0]
        for sd in(1,-1):
            F_=[];T0=[];w_=[];o_=0;B=[];Y=[];B0=[];Y0=[];A_=[]
            for n,k in skip.items():
                if l>=len(e.S[n][2]) or not k.any():continue
                q=e.sh[n];P=q['P'];P0=q['P0'];s0,_,_,r,a=polar(e,P);f=e.faces(n,l);z=k[f].all(1)&(s0[f].sum(1)*sd>0);w_.append((n,np.flatnonzero(z)));F_.append(f[z]+o_);A_.append(e.kept(n,l)[z]);B.append(a);Y.append(P[:,1]);B0.append(np.degrees(np.arctan2(P0[:,0],P0[:,2])));Y0.append(P0[:,1]);o_+=len(P)
            if not F_:continue
            F=np.concatenate(F_);A=np.concatenate(A_);B,Y,B0,Y0=[np.concatenate(x) for x in(B,Y,B0,Y0)];pc=np.concatenate([e.pieces(n)[e.faces(n,l)[i][:,0]]+1000*j for j,(n,i) in enumerate(w_)])
            g=np.zeros(len(F),bool)
            for _ in range(3):
                a=np.flatnonzero(A&~g)
                if not len(a):break
                h=np.zeros(len(F));h[a]=_thin(B,Y,F[a],th);h0=_thin(B0,Y0,F,th,.15);x=(h>.5)&(h0<.3)&(Y[F].max(1)<.86);c[0]+=x.sum()
                for i in np.unique(pc[a]):
                    j=a[pc[a]==i];o=np.flatnonzero(pc==i);h=np.zeros(len(F));h[j]=_thin(B,Y,F[j],th);h0=np.zeros(len(F));h0[o]=_thin(B0,Y0,F[o],th,.15);z=(h>.5)&(h0<.3)&(Y[F].max(1)<.86);c[1]+=(z&~x).sum();x|=z
                if not (x&~g).any():break
                g|=x
            k=0
            for n,i in w_:
                x=np.zeros(len(e.faces(n,l)),bool);x[i]=g[k:k+len(i)];k+=len(i)
                if x.any():e.lose(n,l,x)
        if l==0 and sum(c):print(e.m,'narrow strips and slivers gone',*c)
def shape(e,V,level,close):
    """before it is laid round the legs: level {shape: {piece: y}}: a skirt that is much longer behind (or in front) ends at the height y all round, its picture and trim move along;
    close {shape: {piece: y}}: a skirt open behind goes all round below y. Works on P0; returns what was there"""
    old={}
    for a_,x_ in {**level,**close}.items():
        for n in e.named(a_):old[n]=e.sh[n]['P0'].copy()
    ang=lambda P:(np.where(P[:,0]>=0,1,-1),np.hypot(P[:,0],P[:,2]),np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2])))
    for a_,x_ in close.items():
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);f=e.faces(n,0)
            for i,y1 in x_.items():
                v=np.flatnonzero((pc==i)&(q['P0'][:,1]<y1));p=points(q['P0'],f[pc[f[:,0]]==i]);s0,_,a=ang(p);P=q['P0'][v];s1,r1,a1=ang(P);g=1-sm(P[:,1],y1-.15,y1)
                for s in(1,-1):
                    A=np.full(60,-1.);k=(s0==s)&(p[:,1]<y1)
                    if not k.any():continue
                    np.maximum.at(A,(p[k,1]/.02).astype(int).clip(0,59),a[k]);j=np.flatnonzero(A>0);A=gaussian_filter1d(np.interp(np.arange(60),j,A[j]),1.5);w=s1==s;t=a1[w]*(1+(180/np.maximum(np.interp(P[w,1]/.02-.5,np.arange(60),A),60)-1)*g[w]);t=np.minimum(t,180);P[w,0]=s*r1[w]*np.sin(np.radians(t));P[w,2]=r1[w]*np.cos(np.radians(t))
                P0=q['P0'].copy();P0[v]=P;q['P0']=P0
    for a_,x_ in level.items():
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);f=e.faces(n,0)
            for i,y1 in x_.items():
                y1,ids=y1 if isinstance(y1,tuple) else (y1,[i]);top=.82;v=np.flatnonzero(np.isin(pc,ids)&(q['P0'][:,1]<top));F_=f[np.isin(pc[f[:,0]],ids)]
                for turn in range(1):
                    p=points(q['P0'],F_);s0,_,a=ang(p);P=q['P0'][v];s1,_,a1=ang(P)
                    for s in(1,-1):
                        L=np.full(60,9.);k=s0==s
                        if not k.any():continue
                        np.minimum.at(L,(a[k]/3).astype(int).clip(0,59),p[k,1]);j=np.flatnonzero(L<9);L=np.interp(np.arange(60),j,L[j]);L=gaussian_filter1d(L,1,mode='nearest');w=s1==s;l=np.interp(a1[w]/3-.5,np.arange(60),L);P[w,1]=np.where(l<top-.05,top-(top-P[w,1])*np.clip((top-y1)/np.maximum(top-l,.05),.2,1.8 if turn==0 else 1.15),P[w,1])
                    P0=q['P0'].copy();P0[v]=P;q['P0']=P0
    return old
def arched(e,ids,cloth=None,h=.80,inner=.055,outer=.17,trim=.05,top=1.0,lift={},rise={},flat=False,deep=False,out={},around=False,relax=0):
    """a skirt that stays as it is, ids {shape: pieces}: only the middle of its front, where the pommel came through, rises to the height h in an arch that runs out over the thighs. The hem and
    its trim keep their width, the cloth above gives way; all layers move by the same way, so none comes through another. Small things on it (what is not in cloth {shape: pieces}) keep their
    shape: those that end above that height stay where they are, a lower one goes up as one (rise: these always do). lift {shape: pieces}: an apron of few points over
    cloth of many comes forward a little where the front rises, since its faces can't follow the arch as closely. flat: a panel that rises
    as a whole and keeps the line of its hem. deep: the cloth takes the depth it had at its new height ('z': only that, it keeps its joints). out {shape: {piece: how much}}: a tassel comes forward. around: the sides and the back rise too, a long skirt becomes a shorter one; h: the height, or [(degrees from the front, height)]"""
    ids={n:[i_ for i_ in i if i_ not in getattr(e,'still',{}).get(n,[])] for n,i in ids.items()}
    for a,b in out.items():
        for n in e.named(a):
            for i,z in b.items():v=np.flatnonzero(e.pieces(n)==i);e.sh[n]['P'][v,2]+=z;e.sh[n]['done'][v]=True
    X=[];V={};n_=0;part=lambda x,n:[i_ for a,b in x.items() if n in e.named(a) for i_ in b]
    for n,i in ids.items():
        q=e.sh[n];f=e.faces(n,0);f=f[np.isin(e.pieces(n)[f[:,0]],i)]
        if len(f) and (cloth is None or n in cloth):X.append(points(q['P0'],f[np.isin(e.pieces(n)[f[:,0]],i if cloth is None else cloth[n])]))
    if not X:return
    tops=top if isinstance(top,list) else [(0,top),(180,top)];top=max(t for _,t in tops)   # the cloth gives way below that height, which may differ by direction
    p=np.concatenate(X);p=p[((p[:,2]>0)&(np.abs(p[:,0])<.24)|around)&(p[:,1]<top)];w=.02;L=np.full(12,9.);co=lambda p:np.abs(np.arctan2(p[:,0],p[:,2]))/np.pi*12 if around else np.abs(p[:,0])/w
    if not len(p):return
    np.minimum.at(L,co(p).astype(int).clip(0,11),p[:,1]);j=np.flatnonzero(L<9);L=gaussian_filter1d(np.interp(np.arange(12),j,L[j]),1,mode='nearest');L=L*0+L.min() if flat else L
    for n,i in ids.items():
        q=e.sh[n];P=q['P0'];v=np.flatnonzero(np.isin(e.pieces(n)[:len(P)],i)&(P[:,1]<top)&((P[:,2]>-.02)|around)&(np.abs(P[:,0])<outer))
        if not len(v):continue
        x=np.abs(P[v,0]);y=P[v,1];l=np.interp(co(P[v])-.5,np.arange(12),L);g=(1-sm(x,inner,outer))*(1. if around else sm(P[v,2],-.02,.04));H_=np.interp(np.abs(np.degrees(np.arctan2(P[v,0],P[v,2]))),*zip(*h)) if isinstance(h,list) else h;up=np.maximum(H_-l,0)*g;tp=np.interp(np.abs(np.degrees(np.arctan2(P[v,0],P[v,2]))),*zip(*tops));t=np.minimum(trim,(tp-l)*.4);u=np.clip((y-l-t)/np.maximum(tp-l-t,.02),0,1)
        d=up*(1-u)
        pc=e.pieces(n)[v]
        for j_ in np.unique(pc) if cloth is not None else []:
            k=pc==j_
            if j_ in cloth.get(n,[]) or np.ptp(P[e.pieces(n)[:len(P)]==j_],axis=0).max()>.16:continue
            d[k]=0 if y[k].min()>np.max(H_)-.03 and j_ not in part(rise,n) else d[k].mean()
        z=np.isin(pc,part(lift,n));q['P'][v[z],2]+=.016*np.minimum(d[z]/.05,1)*(1-sm(y[z]+d[z],.86,.93))
        if flat or deep:   # as deep as the cloth was at its new height, and it swings like the cloth there; a small thing as one
            c=np.isin(pc,cloth.get(n,[])) if cloth is not None and not flat else np.ones(len(v),bool);S=v[c] if c.any() else v;k_=min(60 if around else 6,len(S));an=np.arctan2(P[:,0],P[:,2]);ra=np.hypot(P[:,0],P[:,2]);kx=lambda i:np.c_[.25*np.sin(an[i]),.25*np.cos(an[i])] if around else P[i,0];T=cKDTree(np.c_[kx(S),P[S,1]]);M=np.zeros((len(v),len(q['bone'])));Z=[]
            for a in(y,y+d):
                t,o=T.query(np.c_[kx(v),a],k=k_);t=1/np.maximum(t.reshape(len(v),k_),4e-2 if around else 2e-2 if flat else 4e-3)**2;t/=t.sum(1,keepdims=True);o=o.reshape(len(v),k_);Z.append(((ra if around else P[:,2])[S[o]]*t).sum(1))
            for r in range(k_):np.add.at(M,(np.arange(len(v))[:,None],q['I'][S[o[:,r]]]),q['W'][S[o[:,r]]]*t[:,[r]])
            dz=Z[1]-Z[0];b=d>1e-3
            if flat:o=np.argsort(y);zp=lambda t:np.interp(t,y[o],gaussian_filter1d(P[v[o],2],max(2,len(o)/16),mode='nearest'));dz=zp(y+d)-zp(y)   # its folds stay with it
            for j_ in np.unique(pc[~c]):
                k=pc==j_
                if np.ptp(P[e.pieces(n)[:len(P)]==j_],axis=0).max()<=.16:dz[k]=dz[k].mean();M[k]=M[k].mean(0)
            if around:q['P'][v,0]+=dz*np.sin(an[v]);q['P'][v,2]+=dz*np.cos(an[v])
            else:q['P'][v,2]+=dz
            if deep!='z':o=np.argsort(-M,1)[:,:q['W'].shape[1]];t=np.take_along_axis(M,o,1);t=t/t.sum(1,keepdims=True);W=np.zeros((len(v),len(q['bone'])));np.add.at(W,(np.arange(len(v))[:,None],q['I'][v]),q['W'][v]);m_=np.zeros_like(W);np.put_along_axis(m_,o,t,1);b=np.minimum(d/.04,1)[:,None];M=W*(1-b)+m_*b;o=np.argsort(-M,1)[:,:q['W'].shape[1]];t=np.take_along_axis(M,o,1);q['W'][v]=t/t.sum(1,keepdims=True);q['I'][v]=np.where(t>0,o,0)
        z=d>1e-4;q['P'][v[z],1]+=d[z];q['done'][v[z]]=True;n_+=z.sum()
        if around and relax:   # squeezed cloth keeps every fold of its full length and crumples: they are drawn smooth, the more the shorter it became. The hem and the slits keep their line
            c=np.isin(pc,cloth.get(n,[])) if cloth is not None else np.ones(len(v),bool);r=np.zeros(len(P));r[v]=np.where(c&(u<1),np.clip(d/.12,0,1)*sm(u,0.,.12),0);old=q['P'].copy();smooth(e,n,i,r,relax)
            S=v[c];T=cKDTree(old[S])
            for j_ in np.unique(pc[~c]):k=v[pc==j_];t,o=T.query(old[k],k=6);t=1/np.maximum(t,2e-3)**2;m_=((q['P']-old)[S[o]]*(t/t.sum(1,keepdims=True))[...,None]).sum(1);q['P'][k]+=m_.mean(0) if np.ptp(P[k],axis=0).max()<=.16 else m_
    print(e.m,'front rises in an arch to',h,'from',round(float(L[:4].min()),2),n_,'points')
def smooth(e,n,ids,r,turns):
    """the points of the pieces ids of shape n drawn towards the middle of their neighbours, each by its share r. A point on an open edge only follows the edge"""
    q=e.sh[n];f=e.faces(n,0);f=f[np.isin(e.pieces(n)[f[:,0]],ids)&(r[f].max(1)>0)]
    if not len(f):return
    v,o=np.unique(f,return_inverse=True);k=np.unique(np.c_[e.pieces(n)[v],(q['P0'][v]/2e-5).round()],axis=0,return_inverse=True)[1].ravel();g=k[o.reshape(-1,3)];m=k.max()+1
    E=np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);E,t=np.unique(E[E[:,0]!=E[:,1]],axis=0,return_counts=True);edge=np.zeros(m,bool);edge[E[t==1]]=True
    c=np.bincount(k,minlength=m);P=np.stack([np.bincount(k,q['P'][v,a],m)/c for a in range(3)],1);R=np.bincount(k,r[v],m)/c;old=P.copy()
    w=np.stack([np.where((t>1)&edge[E[:,0]],0.,1.),np.where((t>1)&edge[E[:,1]],0.,1.)],1)
    for _ in range(turns):
        N=np.zeros((m,3));s=np.zeros(m)
        for a,b in((0,1),(1,0)):np.add.at(N,E[:,a],P[E[:,b]]*w[:,[a]]);np.add.at(s,E[:,a],w[:,a])
        P+=((N/np.maximum(s,1e-9)[:,None]-P)*(R*(s>0))[:,None])*.6
    q['P'][v]+=(P-old)[k]
def notbehind(e,V,sel,old,y1=None,least=.46):
    """a short skirt, coat or flap that ends above the knee at the side but hangs lower behind: a rider sits on that part, and laid round the leg its corners stuck out under the thigh in loose
    strips. Behind the side it ends where the side does; its trim moves along. y1: that height, where the outfit needs another one than its own side has"""
    ang=lambda P:(np.where(P[:,0]>=0,1,-1),np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2])));top=.84;Q_=[];T=[]
    for n in V:
        q=e.sh[n];pc=e.pieces(n);f=e.faces(n,0)
        for i in sel[n]:
            g=f[pc[f[:,0]]==i]
            if len(g):p=points(q['P0'],g);Q_.append(np.c_[p[:,1],ang(p)[0],ang(p)[1],np.full(len(p),len(T))]);T.append((n,i))
    if not Q_:return
    Q_=np.concatenate(Q_);done={}
    for s in(1,-1):
        k=(Q_[:,1]==s)&(Q_[:,2]>55)&(Q_[:,2]<100)
        if y1 is None:
            L=np.full(9,9.);np.minimum.at(L,((Q_[k,2]-55)/5).astype(int).clip(0,8),Q_[k,0]);L=L[L<9]
            if len(L)<4:continue
            h=float(np.median(L))-.015
        else:h=y1
        if not least<h<.80:continue
        for j,(n,i) in enumerate(T):
            z=(Q_[:,3]==j)&(Q_[:,1]==s)&(Q_[:,2]>95)
            if not z.any() or Q_[z,0].min()>h-.02:continue
            q=e.sh[n];pc=e.pieces(n);v=np.flatnonzero((pc==i)&(q['P0'][:,1]<top));P=q['P0'][v];s1,a1=ang(P)
            L=np.full(60,9.);b=(Q_[:,3]==j)&(Q_[:,1]==s);np.minimum.at(L,(Q_[b,2]/3).astype(int).clip(0,59),Q_[b,0]);x=np.flatnonzero(L<9);l=np.interp(a1/3-.5,x,gaussian_filter1d(L[x],1,mode='nearest'))
            w=(s1==s)&(l<h)&(l<top-.05)&(P[:,1]<top);g=np.clip((top-h)/np.maximum(top-l,.05),.15,1.);r=sm(a1,92,112);old.setdefault(n,q['P0'].copy());P[w,1]=(top-(top-P[:,1])*(1+(g-1)*r))[w]
            P0=q['P0'].copy();P0[v]=P;q['P0']=P0;done.setdefault('%s %d'%(n[len(e.m)+1:].split('__')[0],i),[]).append((s,round(float(Q_[z,0].min()),2),round(h,2)))
    if done:print(e.m,'not longer behind than at the side',done)
@njit(cache=True)
def _depth(Q,F,H,Wd,y0,y1):
    zb=np.full((y1-y0,Wd),np.float32(-1.));id_=np.full((y1-y0,Wd),np.int32(-1))
    for t in range(len(F)):
        x0,v0,z0=Q[F[t,0]];x1,v1,z1=Q[F[t,1]];x2,v2,z2=Q[F[t,2]]
        if max(x0,x1,x2)-min(x0,x1,x2)>Wd/4:continue
        den=(v1-v2)*(x0-x2)+(x2-x1)*(v0-v2)
        if abs(den)<1e-9:continue
        for y in range(max(y0,int(np.ceil(min(v0,v1,v2)))),min(y1-1,int(max(v0,v1,v2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((v1-v2)*(x-x2)+(x2-x1)*(y-v2))/den;b=((v2-v0)*(x-x2)+(x0-x2)*(y-v2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y-y0,x]:zb[y-y0,x]=z;id_[y-y0,x]=t
    return zb,id_
def tuck(e,skip,turns=14,room=.0035,most=.016,sure=.72):
    """two layers of cloth that lie on each other with different meshes come through each other in specks: the one that is outside nearly everywhere stays outside everywhere. Looked at all round
    each leg, only at faces that look outwards; half of what is missing is taken from either layer, all of it from the one that hangs round the leg where the other is legwear or skin"""
    H,W=480,720;done=[0,0]
    for l in range(4):
        for sd in(1,-1):
            N=[]
            for n,q in e.sh.items():
                if 'hadow' in n or 'Gradation' in n or l>=len(e.S[n][2]):continue
                P=q['P'];s0,_,_,r,a=polar(e,P);f=e.faces(n,l);k=e.kept(n,l)&(s0[f].sum(1)*sd>0)&(P[f][:,:,1].min(1)<.93)&(P[f][:,:,1].min(1)>.1)&(r[f].max(1)<.35)
                if not k.any():continue
                f=f[k];pc=e.pieces(n)[f[:,0]]
                for i in np.unique(pc):
                    g=f[pc==i]
                    if skip[n][g].any() or len(g)>30:N.append((n,int(i),g))
            if not any(skip[n][g].any() for n,_,g in N):continue
            tot={};seams={n:np.unique(e.sh[n]['P0'].round(5),axis=0,return_inverse=True)[1].ravel() for n in {x[0] for x in N}};up=None
            for turn in range(turns):
                D=[]
                for n,i,g in N:
                    P=e.sh[n]['P'];_,cx,cz,r,a=polar(e,P);Q=np.c_[((a+90)%360)*2,P[:,1]*500,r];c=np.cross(P[g[:,1]]-P[g[:,0]],P[g[:,2]]-P[g[:,0]]);m=np.radians(a[g[:,0]]);o=(c[:,0]*sd*np.sin(m)+c[:,2]*np.cos(m))/np.maximum(np.linalg.norm(c,axis=1),1e-12);h=g[o>.15]
                    if not len(h):D.append(None);continue
                    y0=int(max(Q[h][:,:,1].min(),0));y1=int(min(Q[h][:,:,1].max()+2,H))
                    if y1<=y0:D.append(None);continue
                    z,t=_depth(Q,h,H,W,y0,y1);x=np.flatnonzero((t>=0).any(0));D.append((h,z,t,y0,y1,x[0],x[-1]+1) if len(x) else None)
                if up is None:
                    up=[]
                    for i in range(len(N)):
                        for j in range(i):
                            if D[i] is None or D[j] is None or not(skip[N[i][0]][N[i][2]].any() or skip[N[j][0]][N[j][2]].any()):continue
                            A,C=D[i],D[j];y0,y1,x0,x1=max(A[3],C[3]),min(A[4],C[4]),max(A[5],C[5]),min(A[6],C[6])
                            if y0>=y1 or x0>=x1:continue
                            p=A[1][y0-A[3]:y1-A[3],x0:x1];q=C[1][y0-C[3]:y1-C[3],x0:x1];m=(p>=0)&(q>=0)&(np.abs(p-q)<.06)
                            if m.sum()<12:continue
                            s=(p[m]>q[m]).mean()
                            if s>=sure:up.append((i,j))
                            elif s<=1-sure:up.append((j,i))
                mv={n:[np.zeros(len(e.sh[n]['P'])),np.zeros(len(e.sh[n]['P']))] for n in seams};bad=0
                for i,j in up:
                    if D[i] is None or D[j] is None:continue
                    A,C=D[i],D[j];y0,y1,x0,x1=max(A[3],C[3]),min(A[4],C[4]),max(A[5],C[5]),min(A[6],C[6])
                    if y0>=y1 or x0>=x1:continue
                    a_=slice(y0-A[3],y1-A[3]),slice(x0,x1);c_=slice(y0-C[3],y1-C[3]),slice(x0,x1);p,q=A[1][a_],C[1][c_];d=q-p;rm=(room+.004*np.exp(-(((np.arange(y0,y1)+.5)/500-.47)/.07)**2))[:,None]*np.ones(x1-x0);m=(p>=0)&(q>=0)&(d>-rm*.6)&(d<most)
                    if not m.any():continue
                    bad+=int((m&(d>0)).sum());x=d[m]+rm[m];ni,nj=N[i][0],N[j][0];fi,fj=A[0][A[2][a_][m]],C[0][C[2][c_][m]];mi,mj=skip[ni][fi].all(1),skip[nj][fj].all(1)
                    for c in range(3):np.maximum.at(mv[ni][0],fi[:,c],np.where(mi,np.where(mj,x*.5,x),0));np.maximum.at(mv[nj][1],fj[:,c],np.where(mj,np.where(mi,x*.5,x),0))
                if turn==0 and l==0:done[0]+=bad
                if l==0:last=bad
                if not bad:break
                for n,(o,i) in mv.items():
                    k=seams[n];O=np.zeros(k.max()+1);I=O.copy();np.maximum.at(O,k,o);np.maximum.at(I,k,i);v=np.flatnonzero(skip[n]&((O-I)[k]!=0))
                    if not len(v):continue
                    P=e.sh[n]['P'];s0,cx,cz,r,a=polar(e,P[v]);v=v[s0*sd>0];s0,cx,cz,r,a=polar(e,P[v]);T=tot.setdefault(n,np.zeros(len(e.sh[n]['P'])));x=np.clip(T[v]+np.clip((O-I)[k][v],-.006,.006),-.013,.013)-T[v];T[v]+=x;b=np.radians(a);P[v,0]+=sd*np.sin(b)*x;P[v,2]+=np.cos(b)*x
            if l==0:done[1]+=last
    print(e.m,'layers through each other: %d points, now %d'%tuple(done))
def lap(e,skip,turns=10,room=.004,most=.02,sure=.7,y0=.80,y1=1.10):
    """the same about the hip, looked at from the body's middle: what lay outside on the normal outfit (sash ends, flaps, buckles) lies outside again and moves out as far as it takes"""
    H,W=int((y1-y0)*600),720;n0=last=0
    def flat(P):return np.c_[(np.degrees(np.arctan2(P[:,0],P[:,2]-.0))+180)*2,(P[:,1]-y0)*600,np.hypot(P[:,0],P[:,2])]
    def maps(N,key):
        D=[]
        for n,i,g in N:
            P=e.sh[n][key][:len(e.sh[n]['P0'])];Q=flat(P);c=np.cross(P[g[:,1]]-P[g[:,0]],P[g[:,2]]-P[g[:,0]]);m=P[g].mean(1);o=(c[:,0]*m[:,0]+c[:,2]*m[:,2])/np.maximum(np.linalg.norm(c,axis=1)*np.hypot(m[:,0],m[:,2]),1e-12);h=g[o>.1];D.append((h,*_depth(Q,h,H,W,0,H)) if len(h) else None)
        return D
    for l in range(4):
        N=[]
        for n,q in e.sh.items():
            if 'hadow' in n or 'Gradation' in n or l>=len(e.S[n][2]):continue
            P=q['P'];f=e.faces(n,l);k=e.kept(n,l)&(P[f][:,:,1].max(1)>y0)&(P[f][:,:,1].min(1)<y1)&(np.abs(P[f][:,:,0]).max(1)<.34)&(upper(e,n)[f].max(1)<.3);f=f[k]
            if not len(f):continue
            pc=e.pieces(n)[f[:,0]];N+=[(n,int(i),f[pc==i]) for i in np.unique(pc)]
        if not any(skip[n][g].any() for n,_,g in N):continue
        D0=maps(N,'P0');up=[]
        for i in range(len(N)):
            for j in range(i):
                if D0[i] is None or D0[j] is None or not(skip[N[i][0]][N[i][2]].any() or skip[N[j][0]][N[j][2]].any()):continue
                p,q=D0[i][1],D0[j][1];m=(p>=0)&(q>=0)&(np.abs(p-q)<.06)
                if m.sum()<10:continue
                s=(p[m]>q[m]).mean()
                if s>=sure:up.append((i,j))
                elif s<=1-sure:up.append((j,i))
        big=[np.ptp(e.sh[n]['P0'][np.unique(g)],axis=0).max()>.30 for n,_,g in N];up=[(i,j) for i,j in up if not big[i] and skip[N[j][0]][N[j][2]].any()]   # flaps and ornaments, over laid cloth only
        tot={}
        for turn in range(turns):
            D=maps([N[i] if i in {x for t in up for x in t} else (N[i][0],N[i][1],N[i][2][:0]) for i in range(len(N))],'P');mv={n:np.zeros(len(e.sh[n]['P'])) for n,_,_ in N};bad=0
            for i,j in up:
                if D[i] is None or D[j] is None:continue
                d=D[j][1]-D[i][1];m=(D[i][1]>=0)&(D[j][1]>=0)&(d>-room*.5)&(d<most)
                if not m.any():continue
                bad+=int((m&(d>0)).sum());f=D[i][0][D[i][2][m]]
                for c in range(3):np.maximum.at(mv[N[i][0]],f[:,c],d[m]+room)
            if l==0:
                last=bad;n0=n0 or bad
            if not bad:break
            for n,x in mv.items():
                if not x.any():continue
                P=e.sh[n]['P'];k=np.unique(e.sh[n]['P0'].round(5),axis=0,return_inverse=True)[1].ravel();T=np.zeros(k.max()+1);np.maximum.at(T,k,x[:len(k)]);t=tot.setdefault(n,np.zeros(len(k)));a=T[k]*.8;lp=e.lodpieces(n)[:len(k)];z=np.unique(lp[a>0]);v=np.flatnonzero(np.isin(lp,z)&(P[:len(k),1]>y0-.05)&(P[:len(k),1]<y1+.05))
                b=a.copy()
                for i in z:   # cloth moves out as a soft swelling, an ornament as one
                    w=v[lp[v]==i];p=P[w]
                    if np.ptp(p,axis=0).max()<.166:b[w]=a[w].max()
                    else:c=w[a[w]>0];g=np.exp(-(((p[:,None]-P[c][None])/.022)**2).sum(2));b[w]=np.maximum((g*a[c]).max(1),0) if len(c) else 0
                a=np.minimum(b,np.maximum(.018-t,0))*sm(P[:len(k),1],y0-.02,y0+.03)*(1-sm(P[:len(k),1],y1-.05,y1))
                for i in z:
                    w=v[lp[v]==i]
                    if np.ptp(P[w],axis=0).max()<.166:a[w]=a[w].mean()
                t+=a;h=np.maximum(np.hypot(P[:len(k),0],P[:len(k),2]),1e-6);P[:len(k),0]+=P[:len(k),0]/h*a;P[:len(k),2]+=P[:len(k),2]/h*a
    print(e.m,'about the hip:',n0,'points through, now',last)
def carry(e,skip,ride,out=.005,over={}):
    """{shape: [(pieces, piece under them, lowest height or None)]}: strips and flaps of leather that lie on a cloth: every point goes where the cloth under it goes, so that they keep their thickness, their
    order and their picture. A lowest height: first pressed together to it"""
    from scipy.spatial import cKDTree
    for a_,x_ in ride.items():
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);P0=q['P0'];sd=np.where(P0[:,0]>=0,1,-1);OV={i:z for a,x in over.items() if n in e.named(a) for i,z in x.items()}
            for ids,b_,h_ in x_:
                N_,b_=b_ if isinstance(b_,tuple) else (n,b_);Q_=e.sh[N_];O_,R_=Q_['P0'],Q_['P'];f=e.faces(N_,0);f=f[(e.pieces(N_)[f[:,0]]==b_)&e.kept(N_,0)];s_=np.sign(O_[f][:,:,0].mean(1))
                for i_ in ids:
                    v=np.flatnonzero(pc==i_);p=P0[v].copy();c=np.sign(p[:,0].mean()) if abs(p[:,0].mean())>.015 else 0
                    if h_:T=p[:,1].max();p[:,1]=T-(T-p[:,1])*min(1,(T-h_)/(T-p[:,1].min()))
                    g=f if c==0 else f[s_==c];g=g if len(g) else f;S=np.einsum('ij,fjk->fik',G,O_[g]).reshape(-1,3);M=np.einsum('ij,fjk->fik',G,R_[g]-O_[g]).reshape(-1,3);d,j=cKDTree(S).query(p,24);w=np.exp(-((d-d[:,:1])/.02)**2);w/=w.sum(1,keepdims=True);u=(w[...,None]*M[j]).sum(1);u=u.mean(0)[None] if np.ptp(P0[v],axis=0).max()<.10 else u;z=p+u;r=np.maximum(np.hypot(z[:,0],z[:,2]),1e-6);q['P'][v]=z+np.c_[z[:,0]/r,0*r,z[:,2]/r]*(out+OV.get(i_,0)*sm(p[:,1].max()-p[:,1],0,np.ptp(p[:,1])))[:,None]
                    W={};bc=G[j%len(G)];t=g[j//len(G)]
                    for k in range(j.shape[1]):
                        for y in range(3):
                            for l in range(Q_['W'].shape[1]):
                                nm=Q_['bone'][Q_['I'][t[:,k,y],l]].astype(str);x=Q_['W'][t[:,k,y],l]*bc[:,k,y]*w[:,k]
                                for b in np.unique(nm):W[b]=W.get(b,0)+np.where(nm==b,x,0)
                    if np.ptp(P0[v],axis=0).max()<.10:W={b:np.full(len(v),x.mean()) for b,x in W.items()}   # an ornament as one
                    e.weigh(n,v,{b:np.broadcast_to(x,(len(v),)) for b,x in W.items() if b in e.pal})
def strips_on(e,skip,ride,near=.035):
    """{shape: [(pieces, piece under them, lowest height)]}: the narrow pieces about the hip that lie on one large cloth nearly everywhere"""
    from scipy.spatial import cKDTree
    own={n:{i for a,x in ride.items() if n in e.named(a) for ids,_,_ in x for i in ids} for n in skip};r={}
    for n,k in skip.items():
        if not k.any():continue
        q=e.sh[n];P=q['P0'];pc=e.pieces(n);f=e.faces(n,0);f=f[e.kept(n,0)&k[f].all(1)];z=pc[f[:,0]];A={};big=[]
        for i in np.unique(z):
            g=f[z==i];p=P[np.unique(g)];t=np.degrees(np.arctan2(p[:,0],p[:,2]));w=min(np.ptp(t),np.ptp(t%360));A[int(i)]=(g,p,w,np.ptp(p[:,1]))
            if w>110 and np.ptp(p[:,1])>.12:big.append(int(i))
        if not big:continue
        K={i:cKDTree(np.einsum('ij,fjk->fik',G,P[A[i][0]]).reshape(-1,3)) for i in big};R_={i:np.hypot(*np.einsum('ij,fjk->fik',G,P[A[i][0]]).reshape(-1,3)[:,[0,2]].T) for i in big}
        for i,(g,p,w,h) in A.items():
            if i in big or i in own[n] or w>75 or h<.05 or h>.40 or p[:,1].max()>1.12:continue
            best=[]
            for b in big:
                d,j=K[b].query(p);o=np.hypot(p[:,0],p[:,2])-R_[b][j]
                if (d<near).mean()>.75:best.append((float(np.median(o)<0),float(np.median(d)),b))
            if any(x[0]==0 for x in best):b=min(best)[2];r.setdefault(n,[]).append(([i],b,.86 if abs(p[:,0].mean())<.015 and p[:,1].min()<.845 and np.ptp(p[:,0])<.14 and p[:,1].max()>.93 else None))
    return r
def hung(e,skip,back,near=.05):
    """back {shape: pieces}: clasps, tassels, plates and strips that had been taken off, because they hung loose where the skirt was: each goes with the cloth it hung on; what hung on nothing goes"""
    from scipy.spatial import cKDTree
    B_=[]
    for n,k in skip.items():
        if not k.any():continue
        P=e.sh[n]['P0'];f=e.faces(n,0);f=f[e.kept(n,0)&k[f].all(1)];z=e.pieces(n)[f[:,0]]
        for i in np.unique(z):
            g=f[z==i]
            if np.ptp(P[np.unique(g)],axis=0).max()>.22:B_.append((n,int(i),cKDTree(np.einsum('ij,fjk->fik',G,P[g]).reshape(-1,3))))
    ok={};no={}
    for n,ids in back.items():
        P=e.sh[n]['P0'];pc=e.pieces(n)
        for i in ids:
            if i in getattr(e,'still',{}).get(n,[]):continue
            p=P[:len(pc)][pc==i];d=[(float(np.median(K.query(p)[0])),b,c) for b,c,K in B_] if len(p) else []
            if d and min(d)[0]<near:x=min(d);ok.setdefault(n[len(e.m)+1:],[]).append(([i],(x[1],x[2]),None))
            else:
                no.setdefault(n[len(e.m)+1:],[]).append(i)
                for l in range(len(e.S[n][2])):
                    x=pc[e.faces(n,l)[:,0]]==i
                    if x.any():e.lose(n,l,x)
    print(e.m,'ornaments back on the cloth',{n:[(x[0][0],x[1][1]) for x in v] for n,v in ok.items()},'not',no)
    return ok
def wrap(e,sel,hem=None,loose=(.05,.02),crotch=(.80,.94),depth=.035,hang=.02,front={},rigid=.166,rise=1.,ymap=None,scale=.8,bare=False,lid=.03,thin=True,rings=2,crop=None,gap=.005,level={},close={},nolining={},over={},strip=True,line={},ride={},carried=True,back_={},inside=True,back=.60,behind=1.,lose={},tucked=True,follows=True,short=True,arch=None,hemline=True,evened=True,shut=None,bend=(126,152),knee=.36):
    """sel {shape: pieces}; hem: the height the lowest edge goes to (None: where it is, at least .34); loose: room at the hem and at the hip; depth: the most a layer lies outside the innermost;
    front {shape: {piece: (height it ends at, 0 in front / 1 behind)}}: narrow panels in the middle, shortened with their whole picture, held by the hip"""
    mm=e.m;kind=B['kind'][mm];V={}
    for n,ids in sel.items():
        q=e.sh[n];P=q['P0'];pc=e.pieces(n);V[n]=np.flatnonzero(np.isin(pc,ids)&(P[:,1]<1.0)&(e.on(n,ARM)<.1)&(upper(e,n)<.3)&(np.abs(P[:,0])<.75))
    V={n:v for n,v in V.items() if len(v)}
    for a_ in arch if isinstance(arch,list) else [arch] if arch else []:arched(e,**a_)
    if not V:print(mm,'nothing is laid round the legs');fronts(e,front);return
    OLDP=shape(e,V,level,close)
    if short:notbehind(e,V,sel,OLDP,float(short) if short is not True else None)
    for n,v in V.items():
        if 'hold' in e.sh[n]:e.sh[n]['hold'][v]=False   # peplum.py keeps the faces of what it holds, also those that go here
    if crop:   # {shape: [(height, pieces)]}: what hangs lower goes, a ruffle that would not lie round a leg
        for n in list(e.sh):
            for a_,h_,ids in [(a_,*t_) for a_,b_ in crop.items() for t_ in b_]:
                if n not in e.named(a_):continue
                q=e.sh[n];pc=e.pieces(n);OLDP.setdefault(n,q['P0'].copy());P0=q['P0'].copy();m=len(P0);f=np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]);f=f[np.isin(pc[f[:,0]],ids)];k=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);k=np.concatenate([k,k[:,::-1]]);k=np.unique(k[(P0[k[:,0],1]>=h_)&(P0[k[:,1],1]<h_)],axis=0)
                if len(k):   # one straight edge: the lower end of an edge that crosses the height goes up along it, in the cloth and in the picture; of several the steepest
                    d=P0[k[:,0]]-P0[k[:,1]];k=k[np.lexsort((-d[:,1]/np.linalg.norm(d,axis=1),k[:,1]))];b,j=np.unique(k[:,1],return_index=True);a=k[j,0];t=((h_-P0[b,1])/(P0[a,1]-P0[b,1]))[:,None];P0[b]+=(P0[a]-P0[b])*t;P0[b,1]=h_;e.paint(n,b,q['uv'][b]*(1-t)+q['uv'][a]*t);q['P0']=P0
                Y=q['P0'][:,1]
                for l in range(len(e.S[n][2])):
                    f=e.faces(n,l);x=np.isin(pc[f[:,0]],ids)&((Y[f].min(1)<h_)|(Y[f].max(1)<=h_))
                    if x.any():e.lose(n,l,x)
                if n in V:V[n]=V[n][~(np.isin(pc[V[n]],ids)&(Y[V[n]]<h_))]
    for n,v in V.items():   # the flat dark lids inside a skirt, that hide the legs from below, go
        q=e.sh[n];P=q['P0'];k=np.zeros(len(P),bool);k[v]=True;H_=np.zeros(len(P),bool);K_=H_.copy();ro=np.array([np.percentile(z_,60) if len(z_) else 0 for z_ in [np.hypot(P[v,0],P[v,2])[(P[v,1]/.04).astype(int)==i_] for i_ in range(30)]])
        al=e.faces(n,0);al=al[k[al].all(1)];c=np.cross(P[al[:,1]]-P[al[:,0]],P[al[:,2]]-P[al[:,0]]);p=points(P,al[np.abs(c[:,1])<=.6*np.linalg.norm(c,axis=1)]);T_=np.zeros((56,36));np.maximum.at(T_,((p[:,1]/.02).astype(int).clip(0,49),((np.degrees(np.arctan2(p[:,0],p[:,2]))+180)/10).astype(int)%36),np.hypot(p[:,0],p[:,2]));T_=np.maximum(T_,np.maximum(np.roll(T_,1,1),np.roll(T_,-1,1)));T_=np.max([T_[i_:i_+51] for i_ in range(5)],0)   # how far the standing cloth just above reaches: a train on the ground lies outside it and stays
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);f=f[k[f].all(1)];c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);r=np.hypot(P[f][:,:,0],P[f][:,:,2]);g=(np.abs(c[:,1])>.75*np.linalg.norm(c,axis=1))&(np.ptp(r,axis=1)>lid)&(P[f][:,:,1].max(1)<.89);j=(P[f][:,:,1].mean(1)/.04).astype(int).clip(0,29);g|=(np.abs(c[:,1])>.5*np.linalg.norm(c,axis=1))&(P[f][:,:,1].max(1)<.80)&(r.min(1)<.6*ro[j]);c_=P[f].mean(1);out=T_[(c_[:,1]/.02).astype(int).clip(0,49),((np.degrees(np.arctan2(c_[:,0],c_[:,2]))+180)/10).astype(int)%36];g&=np.where(out>0,r.mean(1)<out*.98,r.min(1)<.6*ro[j]);u_=_seen(np.c_[np.degrees(np.arctan2(P[:,0],P[:,2]))*4+720,P[:,1]*500,np.hypot(P[:,0],P[:,2])],f,500,1440);g&=~((np.bincount(u_[u_>=0],minlength=len(f))>2)&(r.mean(1)>.6*np.where(out>0,out,ro[j])));H_[f[g]]=True;K_[f[~g]]=True
            a=e.faces(n,l);z=np.zeros(len(a),bool);z[k[a].all(1)]=g
            if z.any():e.lose(n,l,z)
        V[n]=v[~(H_&~K_)[v]]
    skip={n:np.isin(np.arange(len(q['P0'])),V.get(n,[])) for n,q in e.sh.items()};W=worn(e,skip)
    # the innermost layer: distance from the body's middle by side, height and direction
    S=[];
    for n,v in V.items():
        k=skip[n];f=e.faces(n,0);f=f[k[f].all(1)]
        f=f[e.kept(n,0)[np.flatnonzero(k[e.faces(n,0)].all(1))]]
        if len(f):S.append(points(e.sh[n]['P0'],f))
    S=np.concatenate(S);i=(S[:,1]/.02).astype(int).clip(0,59);lo=np.full(60,9.);hi=-lo;np.minimum.at(lo,i,S[:,2]);np.maximum.at(hi,i,S[:,2]);ok=lo<9;xg=np.arange(60);zc=np.interp(xg,xg[ok],((lo+hi)/2)[ok]);zc=gaussian_filter1d(zc,3);zc=np.clip(zc,-.06,.05);zz=lambda y:np.interp(y,(xg+.5)*.02,zc)
    pol=lambda p:(np.where(p[:,0]>=0,1,-1),np.hypot(p[:,0],p[:,2]-zz(p[:,1])),np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-zz(p[:,1]))))
    sd,r,a=pol(S);R=np.full((2,60,18),9.);np.minimum.at(R,((sd<0).astype(int),i,(a/10).astype(int).clip(0,17)),r);R=np.stack([fill(t,9.,(1.2,.9)) for t in R])
    def at(T,s,y,u,wrapu):
        yy=np.clip(y/.02-.5,0,58.999);j=yy.astype(int);g=yy-j;uu=u/10-.5;c=np.floor(uu).astype(int);h=uu-c;N=T.shape[2];cl=(lambda c:c%N) if wrapu else (lambda c:np.clip(c,0,N-1));s=(s<0).astype(int)
        return (T[s,j,cl(c)]*(1-h)+T[s,j,cl(c+1)]*h)*(1-g)+(T[s,j+1,cl(c)]*(1-h)+T[s,j+1,cl(c+1)]*h)*g
    # shut (front, behind): how wide a gap beside the middle may be, in degrees, that is closed between the legs: the two edges meet on the inside of the leg, straight, instead of leaving a torn slit there
    shut=(shut,shut) if isinstance(shut,(int,float)) else shut or (0,0);GAP=np.zeros((2,2,60))
    for s_ in(0,1):
        for w_,t_ in enumerate(shut):
            x=a if w_==0 else 180-a;g=np.full(60,np.nan);k=(sd<0)==s_;m=np.full(60,999.);np.minimum.at(m,i[k],x[k]);j=np.flatnonzero(m<999)
            if t_ and len(j):m=np.interp(np.arange(60),j,m[j]);m=m*np.clip((t_+15-m)/15,0,1);GAP[w_,s_]=np.where(np.arange(60)*.02<.96,gaussian_filter1d(m,1),0)
    if any(shut):print(mm,'gaps between the legs closed, front and behind',GAP[:,:,10:44].max((1,2)).round())
    def meet(sd,a,y):
        for w_ in(0,1):
            g=np.where(sd<0,np.interp(y,(xg+.5)*.02,GAP[w_,1]),np.interp(y,(xg+.5)*.02,GAP[w_,0]));x=a if w_==0 else 180-a;x=np.maximum(x-g*(1-sm(x,g,g+30+g*1.6)),0);a=x if w_==0 else 180-x
        return a
    # what lies under another layer all round is never seen and goes: two layers pressed together would show through each other
    OLD={};HID={}
    if thin:
        F_=[];Q_=[];o_=0;L_=[]
        for l in range(4):
            F_=[];Q_=[];o_=0;w_=[]
            for n,v in V.items():
                if l>=len(e.S[n][2]):continue
                P=e.sh[n]['P0'];f=e.faces(n,l);z=skip[n][f].all(1)&e.kept(n,l);s_,r_,a_=pol(P);Q_.append(np.c_[a_*s_,P[:,1],r_]);F_.append(f[z]+o_);w_.append((n,np.flatnonzero(z),o_));o_+=len(P)
            if not o_:continue
            f=np.concatenate(F_);Q=np.concatenate(Q_)
            if not len(f):continue
            see=seen(Q,f)
            old={}
            c=0
            for n,z,_ in w_:old[n]=(z,see[c:c+len(z)]);c+=len(z)
            OLD[l]=old;pt=np.unique(np.concatenate([e.sh[n]['P0'] for n,_,_ in w_]).round(5),axis=0,return_inverse=True)[1].ravel()[f]
            for _ in range(rings):k=np.zeros(pt.max()+1,bool);k[pt[see]]=True;see=k[pt].any(1)
            c=0
            for n,z,_ in w_:
                g=np.zeros(len(e.faces(n,l)),bool);g[z]=~see[c:c+len(z)];c+=len(z);g&=e.sh[n]['P0'][e.faces(n,l)][:,:,1].max(1)<.95
                if g.any():e.lose(n,l,g);HID[n,l]=g
                if l==0:print(mm,'hidden faces gone',n,g.sum(),'of',len(z))
    nin={}
    for n,v in V.items():   # linings: vertices whose cloth looks inwards
        q=e.sh[n];P=q['P0'];f=np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]);f=f[skip[n][f].all(1)];c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);d=np.zeros(len(P));z=c[:,0]*P[f][:,:,0].mean(1)+c[:,2]*(P[f][:,:,2].mean(1)-zz(P[f][:,:,1].mean(1)))
        for j in range(3):np.add.at(d,f[:,j],z)
        nin[n]=d<0
        for a_,ids in nolining.items():   # the inside of a layer that lies on another one: never seen
            if n in e.named(a_):
                pc=e.pieces(n)
                for l in range(len(e.S[n][2])):
                    f=e.faces(n,l);x=nin[n][f].all(1)&np.isin(pc[f[:,0]],ids)&(P[f][:,:,1].max(1)<.88)
                    if x.any():
                        e.lose(n,l,x)
                        if (n,l) in HID:HID[n,l]=HID[n,l]&~x
    y0=np.percentile(S[:,1],.3);top=legtop(e,skip);h1=hem if hem else max(y0,.34);h1=h1 if hem or y0>top-.02 else min(h1,max(top-.05,.12));ym=ymap or ((y0,.90),(h1,.90));print(mm,'wrap from %.2f to %.2f, legs to %.2f'%(y0,h1,top),{n:len(v) for n,v in V.items()})
    # a skirt open at the sides: its panel behind ends on the thigh, above the bend of the knee, with its whole picture; longer, it would hang behind the calf like a strap
    tail=[]
    for s_ in(1,-1):
        o=np.zeros((60,72),bool);k=sd==s_;o[i[k],(a[k]/2.5).astype(int).clip(0,71)]=True;j=[y_ for y_ in range(int(.50/.02),int(.84/.02)) if o[y_,44:].any() and (~o[y_,20:52]).sum()>=4];o_=None
        if back and len(j)>=3 and min(j)<=27 and y0<back-.03:
            g_=[np.flatnonzero(~o[y_,20:52])+20 for y_ in j[:4]];ao=np.median(np.concatenate(g_))*2.5+1.25;yo=(max(j)+1)*.02;lo_=np.percentile(S[(sd==s_)&(a>ao),1],.5)
            if yo>back+.04 and lo_<back-.02:o_=(ao,yo,lo_)
        tail.append(o_)
    print(mm,'wrap: open at the side',tail)
    def shorter(sd,a,y):
        y=y.copy()
        for s_,o_ in zip((1,-1),tail):
            if o_:
                ao,yo,lo_=o_;lo_=np.interp(lo_,*ym) if lo_<ym[0][-1] else lo_;k=(sd==s_)&(a>ao)&(y<yo);y[k]=yo-(yo-y[k])*min(1,(yo-back)/(yo-lo_))
        return y
    def held(sd,a,y):
        """1 on such a panel: it lies on the thigh"""
        u=np.zeros(len(a))
        for s_,o_ in zip((1,-1),tail):
            if o_:u=np.maximum(u,(sd==s_)*sm(a,o_[0]-8,o_[0]+4)*(1-sm(y,o_[1]-.06,o_[1]+.04)))
        return u
    def rises(sd,a,y,hp):
        """a skirt that ends about the knee: its hem goes up between the thighs and under the thigh, where one sits on it; there it hung out behind the bent knee as strips and tips"""
        g=np.maximum(sm(a,*bend),1-sm(a,3,26))*((hp>knee)&(hp<.62))*rise;return np.where(y<.80,.80-(.80-y)*(1-g*(1-(.80-.64)/np.maximum(.80-hp,.16))),y)
    def field(P,snap=None,inn=None,ov=0,hp=0.):
        """new places, and the places on the leg itself that give the weights"""
        sd,r,a=pol(P);a=a if snap is None else np.where(snap==1,0,np.where(snap==2,180,a));y=np.where(P[:,1]<ym[0][-1],np.interp(P[:,1],*ym)+np.minimum(P[:,1]-ym[0][0],0),P[:,1]);y=shorter(sd,a,y);y=rises(sd,a,y,hp);d=np.maximum(r-at(R,sd,P[:,1],a,False),0)*scale;d=depth*(1-np.exp(-d/depth))+gap*sm(d,.001,.004);d=(d if inn is None else np.where(inn,d*.4-.004,d+.005))+ov;a=meet(sd,a,P[:,1])
        b=-90+2*a;sk=skin(kind,y,b)+THICK;wn=at(W,sd,y,b%360,True);k0=np.maximum(sk,np.where(bare,0,wn+.004));g=np.clip((y-h1)/max(.84-h1,.05),0,1);w=np.clip(np.cos(np.radians(b-90))+.75,0,1.4)/1.4;w=sm(w,0,1);lz=(loose[0]*(1-g)+loose[1]*g)*w+hang*np.clip(np.cos(np.radians(b-150)),0,1)*np.sin(np.pi*np.clip(g,0,1))
        u=sm(np.cos(np.radians(b-185)),.2,.85)*(1-sm(y,.74,.86))*behind;u=np.maximum(u,held(sd,a,P[:,1]));lz=lz*(1-.85*u);d=d*(1-.5*u)   # behind the thigh and the knee it lies close: room there folds up in the bend, or hangs below the thigh
        cx,cz=axis(e,y);rr=k0+lz+d*(.25+.75*w);nx=np.maximum(cx+rr*np.sin(np.radians(b)),.001);N=np.c_[sd*nx,y,cz+rr*np.cos(np.radians(b))];B0=np.c_[sd*np.maximum(cx+sk*np.sin(np.radians(b)),.001),y,cz+sk*np.cos(np.radians(b))];t=1-sm(y,*crotch);O=np.c_[P[:,0],y,P[:,2]]
        o=O.copy();return o*(1-t[:,None])+N*t[:,None],o*(1-t[:,None])+B0*t[:,None],t,sd
    for n,v in V.items():
        q=e.sh[n];P=q['P0'];sg=np.where(P[:,0]>=0,1,-1);k=skip[n];f=np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]);f=f[k[f].all(1)];x_=f[np.abs(sg[f].sum(1))<3];snap=np.zeros(len(P),int);ang=pol(P)[2];z=np.unique(x_);snap[z[(ang[z]<40)&(np.abs(P[z,0])<.12)]]=1;snap[z[(ang[z]>140)&(np.abs(P[z,0])<.25)]]=2
        key=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel();m=np.zeros(key.max()+1,int);np.maximum.at(m,key,snap);snap=m[key]
        ov=np.zeros(len(v))
        for a_,x_ in over.items():
            if n in e.named(a_):
                for i_,m_ in x_.items():ov[e.pieces(n)[v]==i_]=m_
        pv=e.pieces(n)[v];hp=np.zeros(pv.max()+1);yv=np.where(P[v,1]<ym[0][-1],np.interp(P[v,1],*ym)+np.minimum(P[v,1]-ym[0][0],0),P[v,1])
        for i_ in np.unique(pv):hp[i_]=np.percentile(yv[pv==i_],2)
        hp=hp[pv];X,Bp,t,sd=field(P[v],snap[v],nin[n][v],ov,hp)
        # ornaments move as one
        lp=e.lodpieces(n);mn=np.full((lp.max()+1,3),9.);mx=-mn;np.minimum.at(mn,lp,P);np.maximum.at(mx,lp,P);sz=(mx-mn).max(1);small=np.flatnonzero((sz<rigid)&(sz>0));ix=np.full(len(P),-1);ix[v]=np.arange(len(v));Q0=P[v].copy()
        for i in small[np.isin(small,np.unique(lp[v]))]:
            w=np.flatnonzero(lp[v]==i);c=P[v[w]].mean(0)[None];N,b,t1,s1=field(c,hp=hp[w[:1]]);h=np.array([[0,0,.01]]);
            d0=c[0]*[1,0,1]-[0,0,zz(c[0,1])];ax=axis(e,N[:,1]);d1=N[0]*[1,0,1]-[s1[0]*ax[0][0],0,ax[1][0]];th=(np.arctan2(d1[0],d1[2])-np.arctan2(d0[0],d0[2]))*t1[0];co,si=np.cos(th),np.sin(th);o=P[v[w]]-c;X[w]=N[0]+np.c_[o[:,0]*co+o[:,2]*si,o[:,1],-o[:,0]*si+o[:,2]*co];Bp[w]=b;t[w]=t1
        q['P'][v]=X;wt=hipref.weights(e,Bp);u=1-sm(P[v,1],.90,.985);M={}
        for b,x in wt.items():M[b]=M.get(b,0)+np.asarray(x)*u
        for j in range(q['W'].shape[1]):
            nm=q['bone'][q['I'][v,j]].astype(str)
            for b in np.unique(nm):M[b]=M.get(b,0)+np.where(nm==b,q['W'][v,j],0)*(1-u)
        e.weigh(n,v,{b:np.broadcast_to(x,(len(v),)) for b,x in M.items() if b in e.pal})
        for l in range(len(e.S[n][2])):   # between the legs nothing hangs
            f=e.faces(n,l);g=k[f].all(1)&(np.abs(sg[f].sum(1))<3)&(q['P'][f][:,:,1].min(1)<.845)&(q['P'][f][:,:,1].max(1)<.90)
            if g.any():x=q.get('xf',{}).get(l);BETWEEN[e.m,n,l]=g if x is None else g&~x;e.lose(n,l,g)
    linings(e,HID,nin)
    for l,old in OLD.items():   # what did not show before and shows now, in front of cloth that is there: linings that came through
        for sd_ in(1,-1):
            for turn in range(3):
                F_=[];Q_=[];B_=[];w_=[];o_=0
                for n,(z,s_) in old.items():
                    q=e.sh[n];P=q['P'];s0,_,_,r_,a_=polar(e,P);f=e.faces(n,l);k=np.zeros(len(f),bool);k[z]=True;ob=np.zeros(len(f),bool);ob[z]=s_;k&=e.kept(n,l)&(s0[f].sum(1)*sd_>0)&(P[f][:,:,1].max(1)<.90);i_=np.flatnonzero(k);Q_.append(np.c_[(a_+90)%360-180,P[:,1],r_]);F_.append(f[i_]+o_);B_.append(~ob[i_]);w_.append((n,i_));o_+=len(P)
                f=np.concatenate(F_);Q=np.concatenate(Q_);bad=np.concatenate(B_)
                if not len(f) or not bad.any():break
                q_=np.c_[(Q[:,0]+180)*4,Q[:,1]*500,Q[:,2]];i1=_seen(q_,f,500,1440);i2=_seen(q_,f[~bad],500,1440);m=(i1>=0)&bad[np.maximum(i1,0)];n1=np.bincount(i1[m],minlength=len(f));n2=np.bincount(i1[m&(i2>=0)],minlength=len(f));g=bad&(n1>0)&(n2>.6*n1);c=0
                for n,i_ in w_:
                    x=np.zeros(len(e.faces(n,l)),bool);x[i_]=g[c:c+len(i_)];c+=len(i_)
                    if x.any():e.lose(n,l,x)
                if l==0:print(mm,'came through, gone',sd_,int(g.sum()))
                if not g.any():break
    holes(e,HID)
    ears(e,skip)
    if strip:strips(e,skip);holes(e,HID);ears(e,skip)
    for a_,x_ in lose.items():   # {shape: [(piece, direction round the leg from, to, height from, to[, side: 1 the unit's left leg only, -1 the right])]}: single bits that still hang loose
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);s_,_,_,_,b_=polar(e,q['P'])
            for l in range(len(e.S[n][2])):
                f=e.faces(n,l);r_=np.radians(b_[f]);d_=(np.degrees(np.arctan2(np.sin(r_).mean(1),np.cos(r_).mean(1)))+90)%360-90;y_=q['P'][f][:,:,1].mean(1);g=np.zeros(len(f),bool)
                for i_,b0_,b1_,y0_,y1_,*o_ in x_:g|=(pc[f[:,0]]==i_)&(d_>=b0_)&(d_<=b1_)&(y_>=y0_)&(y_<=y1_)&(not o_ or s_[f[:,0]]==o_[0])
                if g.any():e.lose(n,l,g)
    for n,v in V.items() if inside else []:   # a lining ends a little above the hem it belongs to: it hung out under it in crumbs
        q=e.sh[n];P=q['P'];pc=e.pieces(n);s0,_,_,_,b_=polar(e,P);d_=(b_+90)%360;key=np.unique(q['P0'].round(5),axis=0,return_inverse=True)[1].ravel();f=e.faces(n,0);kp=np.zeros(len(P),bool);kp[f[e.kept(n,0)]]=True;v=v[kp[v]];o_=np.zeros(key.max()+1,bool);o_[key[v[~nin[n][v]]]]=True;c=0
        for i_ in np.unique(pc[v]):
            for s_ in(1,-1):
                w=v[(pc[v]==i_)&(s0[v]==s_)];a=w[~nin[n][w]];b=w[nin[n][w]&~o_[key[w]]]
                if len(a)<12 or not len(b):continue
                L=np.full(60,9.);np.minimum.at(L,(d_[a]/6).astype(int).clip(0,59),P[a,1]);j=np.flatnonzero(L<9)
                if len(j)<6:continue
                L=np.interp(np.arange(60),j,L[j]);L=np.maximum(np.maximum(np.r_[L[1:],L[-1]],np.r_[L[0],L[:-1]]),L);h=np.interp(d_[b]/6-.5,np.arange(60),L)+.008;x=(P[b,1]<h)&(P[b,1]>h-.07)&(P[b,1]<.80);P[b[x],1]=h[x];c+=x.sum()
        print(mm,'lining above the hem',n,int(c))
    for a_,x_ in line.items():   # {shape: {piece: how far a hem may hang below its neighbourhood}}: corners and tongues of the hem go up to the line
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);P=q['P'];s0,_,_,_,b_=polar(e,P);d_=(b_+90)%360
            for i_,m_ in x_.items():
                f=e.faces(n,0);f=f[(pc[f[:,0]]==i_)&e.kept(n,0)&skip[n][f].all(1)];p=points(P,f);s1,_,_,_,b1=polar(e,p);d1=(b1+90)%360
                for s in(1,-1):
                    L=np.full(120,9.);k=s1==s
                    if not k.any():continue
                    np.minimum.at(L,(d1[k]/3).astype(int).clip(0,119),p[k,1]);L[L>8]=np.nan;j=np.flatnonzero(L<9);T=np.array([np.nanpercentile(L[max(0,x-11):x+12],70) if np.isfinite(L[max(0,x-11):x+12]).any() else np.nan for x in range(120)]);z=np.isfinite(T);T=gaussian_filter1d(np.interp(np.arange(120),np.flatnonzero(z),T[z]),4,mode='nearest')-m_;v=np.flatnonzero((pc==i_)&skip[n][:len(pc)]&(s0[:len(pc)]==s));t=np.interp(d_[v]/3-.5,np.arange(120),T);w=P[v,1]<t;print(e.m,'hem in line',n,i_,s,int(w.sum()),'of',len(v),'most %.3f'%(t-P[v,1]).max());P[v,1]=np.where(w,t-(t-P[v,1])*.06,P[v,1])
    if tucked:tuck(e,skip)
    if follows:follow(e,skip);lap(e,skip)
    if carried:
        c_=strips_on(e,skip,ride);print(mm,'carried by the cloth under them',c_)
        for n,x_ in c_.items():carry(e,skip,{n[len(mm)+1:]:x_},over=over)
    carry(e,skip,ride,over=over)
    if back_:carry(e,skip,hung(e,skip,back_))
    for n,p in OLDP.items():e.sh[n]['P0']=p
    if evened:evenhem(e,V,nin,skip,evened)
    fronts(e,front)
    if hemline:hemlining(e,V,nin,skip)
def evenhem(e,V,nin,skip,how=True,arc=.085,deep=.10):
    """the hem of each cloth on each leg follows one even line: notches where torn faces went close, tips that hang out of the line go up to it. What is jagged on the normal outfit too may stay as jagged as it
    is there. how: True, or {shape: [pieces that stay as they are]}"""
    from scipy.ndimage import median_filter
    no=how if isinstance(how,dict) else {}
    def low(q,f,ang,bins=120):   # the lowest cloth by direction, and how far out it is
        B=np.full(bins,9.);R=np.full(bins,np.nan)
        for t in np.linspace(0,1,13):
            for i,j in((0,1),(1,2),(2,0)):
                x=q[f[:,i]]*(1-t)+q[f[:,j]]*t;a,r=ang(x);k=(a/360*bins).astype(int)%bins;np.minimum.at(B,k,x[:,1]);R[k]=r
        return B,R
    def even(B,R):
        z=np.flatnonzero(B<9);N=len(B)
        if len(z)<N*.25:return None,None
        B_=np.interp(np.arange(N),z,B[z],period=N);w=int(np.clip(round(arc/(np.nanmedian(R)*2*np.pi/N)),5,21))|1;return B_,gaussian_filter1d(median_filter(B_,w,mode='wrap'),max(w/8,.8),mode='wrap')
    for n,v in V.items():
        q=e.sh[n];P=q['P'];pc=e.pieces(n);m=len(pc);inn=np.zeros(m,bool);inn[:min(m,len(nin[n]))]=nin[n][:m];w_=np.zeros(m,bool);w_[v[v<m]]=True;s0,_,_,_,_=polar(e,P[:m]);f=e.faces(n,0);f=f[e.kept(n,0)&(f<m).all(1)];f=f[w_[f].all(1)&~inn[f].any(1)];keep={i for a,x in no.items() if n in e.named(a) for i in x}
        for i in np.unique(pc[f[:,0]]):
            if i in keep:continue
            for s in(1,-1):
                g=f[(pc[f[:,0]]==i)&(s0[f]==s).all(1)]
                if len(g)<30:continue
                leg=lambda x:(lambda t:((t[4]+90)%360,t[3]))(polar(e,x));B,R=low(P,g,leg);b,T=even(B,R)
                if T is None or np.median(T)>.74:continue
                B0,R0=low(q['P0'],g,lambda x:(np.degrees(np.arctan2(x[:,0],x[:,2]))%360,np.hypot(x[:,0],x[:,2])));z0=np.flatnonzero(B0<9);a0=0.
                if len(z0)>20:
                    b0=B0[z0];w0=int(np.clip(round(arc/(np.nanmedian(R0)*2*np.pi/120)),3,21))|1;a0=float(np.percentile(np.abs(b0-median_filter(b0,w0,mode='nearest')),80))
                u=np.unique(g);a,_=leg(P[u]);x=a/3-.5;t=np.interp(x,np.arange(120),T,period=120);l=np.interp(x,np.arange(120),b,period=120);y=P[u,1];lo=y<t-a0-.002;hi=(y>t+a0+.002)&(y<t+deep)&(np.minimum(y-l,y-b[(a/3).astype(int)%120])<.008)
                P[u[lo],1]=t[lo]-a0-(t[lo]-a0-y[lo])*.05;P[u[hi],1]=t[hi]+a0;print(e.m,'hem evened',n[len(e.m)+1:].split('__')[0],int(i),s,'as jagged as %.3f'%a0,'up',int(lo.sum()),'most %.3f'%(t-y).max(),'down',int(hi.sum()),'most %.3f'%((y-t)[hi].max() if hi.any() else 0))
def hemlining(e,V,nin,skip,band=.09,clear=.05,off=.0015):
    """the inside of a hem: the game's linings came along in shreds, and what was left of the hem's underside hung loose under it. Near the hem they go, and the cloth itself is there a second time,
    turned inwards, in vertices and faces that went: the hem is one clean edge, closed from below"""
    for n,v in V.items():
        q=e.sh[n];P=q['P'];pc=e.pieces(n);L=e.S[n][2];s0,_,_,r_,b_=polar(e,P);dr=(((b_+90)%360)/6).astype(int).clip(0,59);A=q.setdefault('add',{});nv=q.setdefault('newn',{});src=q.setdefault('newsrc',{});q['uv']=q['uv'].copy();F=[e.faces(n,l) for l in range(len(L))];used=np.zeros(e.S[n][1],bool);wrapped_=np.zeros(len(P),bool);wrapped_[v]=True
        for l in range(len(L)):used[F[l][e.kept(n,l)]]=True;used[np.array(A.get(l,[]),int).reshape(-1)]=True
        used[np.fromiter(nv,int,len(nv))]=True;inn=np.zeros(len(P),bool);inn[:len(nin[n])]=nin[n][:len(P)];H=np.full((int(pc.max())+1,2,60),9.);f=F[0][e.kept(n,0)];f=f[wrapped_[f].all(1)&~inn[f].any(1)]
        if len(f)<20:continue
        for t in np.linspace(0,1,7):   # the hem of each piece on each leg, by direction
            for i,j in((0,1),(1,2),(2,0)):x=P[f[:,i]]*(1-t)+P[f[:,j]]*t;_,_,_,_,b=polar(e,x);np.minimum.at(H,(pc[f[:,0]],(s0[f[:,0]]<0).astype(int),(((b+90)%360)/6).astype(int).clip(0,59)),x[:,1])
        N=vnormals(P,np.concatenate([g[e.kept(n,l)&wrapped_[g].all(1)&~inn[g].any(1)] for l,g in enumerate(F)]));O=[];say=[]
        for l in range(len(L)):
            f=F[l];k=e.kept(n,l)&wrapped_[f].all(1)&(np.abs(np.where(s0[f]>0,1,-1).sum(1))==3);p=P[f];h=H[pc[f[:,0]],(s0[f[:,0]]<0).astype(int)][np.arange(len(f))[:,None],dr[f]].min(1);c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-12);d=p.mean(1);sd_,_,_,_,bb=polar(e,d);bb=np.radians(bb);out_=c[:,0]*np.sign(p[:,:,0].sum(1))*np.sin(bb)+c[:,2]*np.cos(bb);y=p[:,:,1].min(1);rim=k&(c[:,1]<-.75)&(np.ptp(p[:,:,1],axis=1)<.02)&(p[:,:,1].max(1)<h+.03);o=k&~inn[f].all(1)&(~inn[f].any(1)|(out_>.35))&~rim;k&=h<.72;O.append(([f[o&k&(y<h+x)] for x in(band,.065,.045,.03)],k&~o&(y<h+clear)&(p[:,:,1].max(1)<h+band),(k&~o&~inn[f].all(1)|rim)&(y<h+clear)&(p[:,:,1].max(1)<h+band)))
        for l in range(len(L)):
            end=L[l+1][2] if l+1<len(L) else e.S[n][1];gone_=O[l][1]
            if not gone_.any() and not len(O[l][0][0]):continue
            kp=e.kept(n,l)&~gone_;w=np.zeros(len(used),bool)
            for j in range(len(L)):w[F[j][e.kept(n,j)&~(gone_ if j==l else False)]]=True
            for x in A.values():w[np.array(x,int).reshape(-1)]=True
            fr=np.arange(L[l][2],end);fr=fr[~w[fr]&~np.isin(fr,np.fromiter(nv,int,len(nv)))];room=int((~kp).sum())-len(A.get(l,[]))
            for g,f,own in[(l,f,own) for f in O[l][0] for own in(True,False)]+[(g,O[g][0][0],True) for g in range(l+1,len(L))]:
                _,i,j=np.unique(np.c_[P,q['uv'],N][f.ravel()].round(4),axis=0,return_index=True,return_inverse=True);u=f.ravel()[i];f0,f=f,j.reshape(-1,3)
                if len(f) and (len(u)<=len(fr) or not own) and len(f)<=room:break
            else:   # no room: only what hangs loose goes
                e.lose(n,l,O[l][2]);say.append('%d: %d of %d'%(l,len(f),room));continue
            if gone_.any():e.lose(n,l,gone_)
            if own:
                t=fr[:len(u)];un=N[u]/np.maximum(np.linalg.norm(N[u],axis=1,keepdims=True),1e-9);q['P'][t]=P[u]-un*off;q['uv'][t]=q['uv'][u];q['I'][t]=q['I'][u];q['W'][t]=q['W'][u]
                for a,b,x in zip(t,u,un):nv[int(a)]=-x;src[int(a)]=int(b)
                q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),t).astype(int);q['drop'][t]=9;q['done'][t]=True
                if 'hold' in q:q['hold'][t]=False
                f0=t[f]
            A[l]=[tuple(int(y) for y in x) for x in f0[:,::-1]]+list(A.get(l,[]))   # no vertices left: the same ones, turned round
            if l==0:print(e.m,'hem closed from inside',n[len(e.m)+1:],'level',g,'own' if own else 'same',len(u),'vertices',len(f),'faces, shreds gone',int(gone_.sum()))
        if say:print(e.m,'hem: no room',n[len(e.m)+1:],say)
def fronts(e,front):
    for a_,x_ in front.items():
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n)
            for i_,(h,*_) in x_.items():
                if isinstance(i_,tuple):
                    apron(e,n,i_,*x_[i_])
                    continue
                v=np.flatnonzero(pc==i_);P=q['P0'][v];T=P[:,1].max();L=P[:,1].min();s=min(1,(T-h)/(T-L));p=P.copy();k=T-.03;p[:,1]=np.where(P[:,1]>k,P[:,1],k-(k-P[:,1])*min(1,(k-h)/(k-L)));p[:,2]=P[P[:,1]>k,2].mean()+(P[:,2]-P[P[:,1]>k,2].mean())*np.where(P[:,1]>k,1,s);q['P'][v]=p;e.weigh(n,v,{'Jnt_C_Hip':np.ones(len(v))})
def apron(e,n,ids,h,out=0.,top=None,trim=0.,both=False,mid=None,wide=1.,copy=False):
    """a sash with its flowers, an apron, a back panel: the pieces ids stay in one piece on the hip and end at the height h. Below the top the plain cloth gets shorter, the lowest `trim` keeps its
    size; every point takes the depth the panel had at its new height and leans out over the lap (out). A small ornament goes along as one. The first piece says how the others move.
    A front panel leans forward, one behind the hip backward; what the same piece has on the other side ends higher, under the panel there. both: front and back alike, for a skirt with slits.
    mid=(a,b): only the middle of the front of a skirt that goes all round is such a panel, whole up to a from the middle, and runs into what lies round the leg up to b; a third value: only the cloth above that height (0: .80, under another panel, and not closed between the legs). wide: how wide the lower end stays, for a sash that gets much shorter. copy: what lies round the legs stays closed (nothing is under it), the panel is a copy of the middle in places that became free"""
    q=e.sh[n];pc=e.pieces(n);P0=q['P0'];ids=[x for x in ids if (pc==x).any()]
    if not ids:return
    M=1-sm(np.abs(P0[:,0]),*mid[:2]) if mid else np.ones(len(P0));M=M*((P0[:,2]>0)*(upper(e,n)<.3)*(e.on(n,ARM)<.1)*(sm(P0[:,1],mid[2] or .80,(mid[2] or .82)+.08) if len(mid)>2 else 1)) if mid else M;
    for x in ids if mid else ():   # an ornament goes along as one or not at all
        v=pc==x
        if v.any() and np.ptp(P0[v],axis=0).max()<=.15:M[v]=M[v].mean()
    in_=M>.5;ids=[x for x in ids if ((pc==x)&in_).any()]
    if not ids:return
    twice=[x for x in ids if copy and (M[pc==x]<.5).any()]   # what lies on the panel moves, only the cloth is there twice
    T=top or P0[pc==ids[0],1].max();L=min(P0[(pc==x)&in_][:,1].min() for x in ids if ((pc==x)&in_).any());k=T-.05;up=lambda y:np.where(y>k,y,np.interp(y,[L,L+trim,k],[h,h+trim,k]));o=[P0[(pc==x)&(P0[:,1]<k)&in_,2] for x in ids];o=[x for x in o if len(x)];one=[x for x in o if x.min()>-.02 or x.max()<.02];z=np.concatenate(one or o or [np.ones(1)]).mean()   # a piece that goes all round does not say on which side the panel is
    for s in (1,-1) if both else (1 if z>0 else -1,):
        o=P0[np.isin(pc,ids)&(P0[:,1]<k)&(P0[:,2]*s>0)&in_];o=o[np.argsort(o[:,1])]
        if not len(o):continue
        yy=np.linspace(L,T,24);zz=gaussian_filter1d(np.array([o[np.abs(o[:,1]-t).argsort()[:max(4,len(o)//16)],2].mean() for t in yy]),1.5);prof=lambda y:np.interp(y,yy,zz)
        for x in ids:
            v=np.flatnonzero((pc==x)&(P0[:,1]<T)&(M>0)&((P0[:,2]*s>0)|(not both)));P=P0[v];p=P.copy()
            if not len(v):continue
            own=P[:,2]*s>0;p[:,1]=up(P[:,1]) if np.ptp(P,axis=0).max()>.15 else P[:,1]+up(P[:,1].mean())-P[:,1].mean()
            if trim:p[:,1]=np.where(own|(P[:,1]>=k),p[:,1],k-(k-p[:,1])*.35);p[:,2]+=(prof(p[:,1])-prof(P[:,1]))*own
            p[:,2]+=out*s*own*(np.clip((k-p[:,1])/.1,0,2) if trim else 1);m=M[v];W={'Jnt_C_Hip':m.copy()}
            if x in twice:
                if x==twice[0]:NEW=q['P0'].copy()
                NEW[v]=p;continue
            if mid:
                p=m[:,None]*p+(1-m[:,None])*q['P'][v]
                for j in range(q['W'].shape[1]):
                    b_=q['bone'][q['I'][v,j]].astype(str)
                    for b in np.unique(b_):W[b]=W.get(b,0)+np.where(b_==b,q['W'][v,j],0)*(1-m)
            p[:,0]*=np.interp(P0[v,1],[L,k],[wide,1])
            q['P'][v]=p;e.weigh(n,v,{b:x_ for b,x_ in W.items() if b in e.pal})
    if twice:return place(e,n,NEW,np.isin(pc,twice)&(M>.5)&(P0[:,1]<T+.02))
    if mid and len(mid)<3:   # beside the panel the cloth comes away from what lies round the leg: what would be drawn out between the two goes
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);g=np.isin(pc[f[:,0]],ids)&(P0[f][:,:,2].min(1)>0)&(np.ptp(M[f],axis=1)>.02);L_=lambda P:np.linalg.norm(P[f]-P[f[:,[1,2,0]]],axis=2);e.lose(n,l,g&((L_(q['P'])/np.maximum(L_(P0),.004)).max(1)>1.9))
    if mid and (len(mid)<3 or mid[2]):   # the faces between the legs, that had gone when the skirt was divided
        c=np.isin(pc,ids)&(M>.3)&(P0[:,1]<T);z=c[:len(q['drop'])];q['drop'][:len(z)][z]=0;C=0
        for l in range(len(e.S[n][2])):
            x=q.get('xf',{}).get(l);f=e.faces(n,l);g=c[f].all(1)&BETWEEN.get((e.m,n,l),np.zeros(len(f),bool))|(c&(M>.9))[f].all(1)
            if x is not None:C+=int((x&g).sum());q['xf'][l]=x&~g
        print(e.m,'middle of the front whole again',C)
def slides(e,sl):
    """{shape: {(pieces): (h, top, out, w)}}: a long front panel goes up as it is until it ends at the height h; what would come above top (the height of the belt it hangs from) goes. Nothing is
    pressed together: its hem, its picture and what is sewn on it keep their size. out: how far it leans out over the lap at its end; w: only within this distance from the middle; off: how far all of it comes forward"""
    for a_,x_ in sl.items():
        for n in e.named(a_):
            q=e.sh[n];P0=q['P0'];m=len(P0);pc=e.pieces(n)[:m]
            for ids,(h,top,*o_) in x_.items():
                ids=(ids,) if isinstance(ids,int) else ids;out,w,off=(*o_,*(0.,9.,0.)[len(o_):]);c=np.isin(pc,ids)&(P0[:,2]>-.02)&(np.abs(P0[:,0])<w)&(P0[:,1]<top)
                if not c.any():continue
                if 'hold' in q:q['hold'][:m][c]=False
                L=P0[c,1].min();D=h-L;big=np.zeros(m,bool);mv=np.zeros(m,bool)
                for x in ids:
                    k=(pc==x)&c
                    if not k.any():continue
                    if np.ptp(P0[k],axis=0).max()>.16:big|=k;mv|=k&(P0[:,1]<top-D)
                    elif np.median(P0[k,1])+D<top-.02:mv|=k   # an ornament goes along whole, or goes
                o=P0[big&(P0[:,1]>L)];yy=np.linspace(L,top,24);zz=gaussian_filter1d(np.array([np.percentile(o[np.abs(o[:,1]-t).argsort()[:max(6,len(o)//20)],2],60) for t in yy]),1.5);prof=lambda y:np.interp(y,yy,zz)
                mv,A_,U_=uptop(e,n,c|(np.isin(pc,ids)&(P0[:,2]>-.02)&(np.abs(P0[:,0])<w)),mv,big,top-D);q['uv']=U_
                for l in range(len(e.S[n][2])):
                    f=e.faces(n,l);g=c[f].any(1)&~mv[f].all(1)&(P0[f][:,:,1].mean(1)<top)
                    if g.any():e.lose(n,l,g)
                    r=mv[f].all(1);x=q.get('xf',{}).get(l)
                    if x is not None and len(x)==len(f):q['xf'][l]=x&~r
                v=np.flatnonzero(mv);p=A_[v].copy();y=p[:,1]+D;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),v).astype(int);p[:,2]+=off*sm(top-y,0,.07)+prof(y)-prof(p[:,1])+out*np.clip((top-y)/max(top-h,.01),0,1)-.012*sm(y,top-.03,top+.01);p[:,1]=y;q['P'][v]=p;q['done'][v]=True;q['drop'][v]=0;e.weigh(n,v,{'Jnt_C_Hip':np.ones(len(v))});print(e.m,'panel went up as it is',n,ids,'by %.2f'%D,len(v),'of',int(c.sum()))
def panels(e,pn):
    """{shape: {(pieces): (mode, h, top, out, w, off)}}: like cuts ('cut') and slides ('slide'), for a front panel that is one piece with the cloth laid round the legs: that stays there, the panel is a copy of
    its middle (up to w from it) over the lap, in vertices and faces that became free"""
    for a_,x_ in pn.items():
        for n in e.named(a_):
            q=e.sh[n];P0=q['P0'];m=len(P0);pc=e.pieces(n)[:m];nr=vnormals(P0,np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]))
            for ids,x in x_.items():
                mode,h,top,out,w,off=(*x,*(1.,0.,9.,0.)[len(x)-2:]);ids=(ids,) if isinstance(ids,int) else ids;c_=np.isin(pc,ids)&(P0[:,2]>-.02)&(np.abs(P0[:,0])<w)&(nr[:,2]>0);c=c_&(P0[:,1]<top);NEW=P0.copy();UV=q['uv'].copy()
                if not c.any():continue
                if mode=='cut':
                    low=c&(P0[:,1]<h);on=c&~low
                    ed=np.zeros(m,bool)
                    for l in range(len(e.S[n][2])):f=e.faces(n,l);f=f[c[f].all(1)&(~low[f]).any(1)];ed[f]=True
                    ed&=low;j=np.flatnonzero(ed);k=e.faces(n,0);k=k[c[k].all(1)];NEW[j],UV[j]=onface(P0,q['uv'],k,P0[j,0],np.full(len(j),h),j);on,B_,V_=uptop(e,n,c_,c&~low|ed,None,top);x=on&~(c&~low|ed);NEW[x]=B_[x];UV[x]=V_[x]
                else:
                    L=P0[c,1].min();D=h-L;on,NEW,UV=uptop(e,n,c_,c&(P0[:,1]<top-D),None,top-D);o=P0[c];yy=np.linspace(L,top,24);zz=gaussian_filter1d(np.array([np.percentile(o[np.abs(o[:,1]-t).argsort()[:max(6,len(o)//20)],2],60) for t in yy]),1.5);prof=lambda y:np.interp(y,yy,zz)
                    NEW[on,1]+=D;NEW[on,2]+=prof(NEW[on,1])-prof(NEW[on,1]-D)-.012*sm(NEW[on,1],top-.03,top+.01)
                t=np.clip((top-NEW[:,1])/max(top-h,.01),0,1);NEW[:,2]+=out*t+off*sm(top-NEW[:,1],0,.07);place(e,n,NEW,on,UV);print(e.m,'panel copied',mode,n,ids,int(on.sum()))
def cuts(e,ct):
    """{shape: {(pieces): (h, top, out, w, off)}}: a long front panel is cut straight at the height h: what is above stays as it is, with its picture, what hangs lower goes. The hem lies on the cloth as it was, in
    the picture too. top: from there up nothing moves; out: how far the end leans out over the lap; off: how far all of it comes forward; w: only within this distance from the middle"""
    for a_,x_ in ct.items():
        for n in e.named(a_):
            q=e.sh[n];P0=q['P0'];m=len(P0);pc=e.pieces(n)[:m];nr=vnormals(P0,np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]));uv0=q['uv'];q['uv']=uv0.copy()
            for ids,x in x_.items():
                h,top,out,w,off=(*x,*(1.,0.,9.,0.)[len(x)-1:]);ids=(ids,) if isinstance(ids,int) else ids;c=np.isin(pc,ids)&(P0[:,2]>-.02)&(np.abs(P0[:,0])<w)&(P0[:,1]<top);low=c&(P0[:,1]<h);edge=np.zeros(m,bool);G0=e.faces(n,0);G0=G0[np.isin(pc[G0[:,0]],ids)&(P0[G0][:,:,1].min(1)<h+.05)&(P0[G0][:,:,1].max(1)>h-.05)]
                if not low.any():continue
                if 'hold' in q:q['hold'][:m][c]=False
                for l in range(len(e.S[n][2])):
                    f=e.faces(n,l);g=low[f].all(1);r=c[f].any(1)&~g;edge[f[r]]=True;z=q.get('xf',{}).get(l)
                    if z is not None and len(z)==len(f):q['xf'][l]=z&~r
                    e.lose(n,l,g)
                v=np.flatnonzero(c&~low);P=P0.copy();q['drop'][v]=0
                w_=np.flatnonzero(low&edge)
                for s in(1,-1):
                    j=w_[(nr[w_,2]*s>=0) if s>0 else (nr[w_,2]<0)];k=G0[(nr[G0][:,:,2].sum(1)*s)>0]
                    if not len(j) or not len(k):continue
                    p_,u_=onface(P0,uv0,k,P0[j,0],np.full(len(j),h),j);P[j]=p_;q['uv'][j]=u_
                q['drop'][w_]=0;v=np.r_[v,w_];t=np.clip((top-P[v,1])/max(top-h,.01),0,1);q['P'][v]=P[v];q['P'][v,2]+=(out*t+off)*sm(t,0,.15);u=sm(t,0,.2);W={'Jnt_C_Hip':u.copy()}
                for j in range(q['W'].shape[1]):
                    b_=q['bone'][q['I'][v,j]].astype(str)
                    for b in np.unique(b_):W[b]=W.get(b,0)+np.where(b_==b,q['W'][v,j],0)*(1-u)
                e.weigh(n,v,{b:x_1 for b,x_1 in W.items() if b in e.pal});q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),w_).astype(int);q['done'][v]=True;print(e.m,'panel cut at',h,n,ids,len(v),'hem',len(w_),'gone',int((low&~edge).sum()))
def uptop(e,n,c,on,big,y):
    """the faces of the panel c that cross the height y keep the part below it: their upper points come down to y, on the cloth and in the picture. on: the points below; big: what is cloth, no ornament.
    Returns the points that take part, their places and their places in the picture"""
    q=e.sh[n];P=q['P0'].copy();U=q['uv'].copy();m=len(P);x=np.zeros(m,bool);nr=vnormals(q['P0'],np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]))
    for l in range(len(e.S[n][2])):f=e.faces(n,l);f=f[(c&big|on)[f].all(1)&on[f].any(1)] if big is not None else f[c[f].all(1)&on[f].any(1)];x[f]=True
    x&=~on;k=e.faces(n,0);k=k[c[k].all(1)&(q['P0'][k][:,:,1].min(1)<y+.03)&(q['P0'][k][:,:,1].max(1)>y-.03)]
    for s in(1,-1):
        j=np.flatnonzero(x&((nr[:,2]*s>=0) if s>0 else (nr[:,2]<0)));z=k[(nr[k][:,:,2].sum(1)*s)>0]
        if len(j) and len(z):P[j],U[j]=onface(q['P0'],q['uv'],z,q['P0'][j,0],np.full(len(j),y),j)
    return on|x,P,U
def onface(P0,uv0,k,x,y,j0=None):
    """where the cloth of the faces k is at (x, y) seen from in front, and its place in the picture. j0: the points it is for: of several folds one behind the other theirs is taken"""
    A=P0[k][:,:,:2];a=A[:,1]-A[:,0];b=A[:,2]-A[:,0];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];ok=np.abs(det)>1e-9;k=k[ok];A=A[ok];a=a[ok];b=b[ok];det=det[ok];r=np.c_[x,y][:,None]-A[None,:,0];l1=(r[...,0]*b[:,1]-r[...,1]*b[:,0])/det;l2=(a[:,0]*r[...,1]-a[:,1]*r[...,0])/det;L=np.stack([1-l1-l2,l1,l2],2);
    if not len(k):j0=np.zeros(len(x),int) if j0 is None else j0;return np.c_[x,y,P0[j0,2]],uv0[j0]
    o_=np.maximum(-L.min(2),0)*np.sqrt(np.abs(det));o_=o_ if j0 is None else o_+.02*np.linalg.norm(uv0[k].mean(1)[None]-uv0[j0][:,None],axis=2)+.05*np.abs(P0[k][:,:,2].mean(1)[None]-P0[j0,2][:,None]);j=o_.argmin(1);L=np.maximum(L[np.arange(len(x)),j],0);L/=L.sum(1,keepdims=True);return np.einsum('ij,ijk->ik',L,P0[k[j]]),np.einsum('ij,ijk->ik',L,uv0[k[j]])
def pics(e,pic):
    """{shape: {(pieces): (mode, height)}}: a front panel that ends higher keeps its picture in the right size instead of squashed: 'crop': the cloth shows what was painted there at its new height,
    the lower part of the picture is gone; 'slide': the picture goes up with the hem and its upper part ends under the belt, at the height given (None: the top of the panel)"""
    for a_,x_ in pic.items():
        for n in e.named(a_):
            q=e.sh[n];pc=e.pieces(n);P0,P=q['P0'],q['P'];f=e.faces(n,0);nr=vnormals(P0,np.concatenate([e.faces(n,l) for l in range(len(e.S[n][2]))]));uv0=q['uv'];q['uv']=q['uv'].copy()
            for ids,(mode,top) in x_.items():
                ids=(ids,) if isinstance(ids,int) else ids;c=np.zeros(len(P0),bool);c[:len(P0)]=np.isin(pc[:len(P0)],ids)&(P0[:,2]>-.02);d=P[:len(P0),1]-P0[:,1];v=np.flatnonzero(c&(d>.004)&((P0[:,1]<top) if top else True))
                if not len(v):continue
                D=d[v].max() if mode=='slide' else 0;t=P[v,1]-D;g=f[c[f].all(1)];bad=0
                for s in(1,-1):
                    w=np.flatnonzero(nr[v,2]*s>=0) if s>0 else np.flatnonzero(nr[v,2]<0);k=g[(nr[g][:,:,2].sum(1)*s)>0]
                    if not len(w) or not len(k):bad+=len(w);continue
                    q['uv'][v[w]]=onface(P0,uv0,k,P0[v[w],0],t[w],v[w])[1]
                q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),v).astype(int);q['done'][v]=True;print(e.m,'picture in its own size',n,ids,mode,len(v),'up to %.3f'%d[v].max(),'left',bad)
def place(e,n,NEW,on,UV=None):
    """the faces of shape n between the points `on` once more, at the places NEW, held by the hip: in vertices and faces that went; the finest detail level there is room for. UV: their places in the picture, if others"""
    q=e.sh[n];L=e.S[n][2];A=q.setdefault('add',{});nv=q.setdefault('newn',{});src=q.setdefault('newsrc',{});F=[e.faces(n,l) for l in range(len(L))];N=vnormals(NEW,np.concatenate([f[on[f].all(1)] for f in F]));used=np.zeros(e.S[n][1],bool);q['uv']=q['uv'].copy();P0=q['P0']
    for l in range(len(L)):used[F[l][e.kept(n,l)]]=True;used[np.array(A.get(l,[]),int).reshape(-1)]=True
    used[np.fromiter(nv,int,len(nv))]=True;f_=np.concatenate(F);out=vnormals(P0,f_)
    for l in range(len(L)):
        end=L[l+1][2] if l+1<len(L) else e.S[n][1];fr=np.arange(L[l][2],end);fr=fr[~used[fr]];room=int((~e.kept(n,l)).sum())-len(A.get(l,[]))
        for g in range(l,len(L)):
            f=F[g][on[F[g]].all(1)];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];f=f[np.cross(P0[f[:,1]]-P0[f[:,0]],P0[f[:,2]]-P0[f[:,0]])[:,2]>0];_,i,j=np.unique(np.c_[P0,q['uv']][f.ravel()].round(4),axis=0,return_index=True,return_inverse=True);u=f.ravel()[i];f=j.reshape(-1,3)
            if len(f) and len(u)<=len(fr) and len(f)<=room:break
        else:print(e.m,'level',l,'no room for the panel',len(u),'of',len(fr),len(f),'of',room);continue
        t=fr[:len(u)];q['P'][t]=NEW[u];q['uv'][t]=(q['uv'] if UV is None else UV)[u];q['I'][t]=0;q['W'][t]=0;q['I'][t,0]=e.pal['Jnt_C_Hip'];q['W'][t,0]=1;near=np.flatnonzero(used);near=near[(near>=L[l][2])&(near<end)][0]
        for a,b in zip(t,u):nv[int(a)]=N[b]/max(np.linalg.norm(N[b]),1e-9);src[int(a)]=int(near)
        q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),t).astype(int);q['drop'][t]=9;q['done'][t]=True;used[t]=True
        if 'hold' in q:q['hold'][t]=False
        A[l]=[tuple(int(y) for y in x) for x in t[f]]+list(A.get(l,[]));print(e.m,'panel level',l,'from',g,len(u),'vertices',len(f),'faces')
def follow(e,skip,near=.03,top=1.03,low=.97,small=.166):
    """buckles, knots, ends of a sash that lie on the laid cloth about the hip: they bend with the cloth under them (it came up through them over the raised thigh); ornaments as one"""
    from scipy.spatial import cKDTree
    S=[];best=[]
    for n,k in skip.items():   # the main cloth: the piece that goes round the hip with most of it
        if not k.any():continue
        q=e.sh[n];f=e.faces(n,0);f=f[e.kept(n,0)&k[f].all(1)];pc=e.pieces(n)[f[:,0]];P=q['P']
        for i in np.unique(pc):
            g=f[pc==i];y=P[g][:,:,1].mean(1);z=g[(y>.84)&(y<1.02)]
            if len(z):t=np.arctan2(P[z][:,:,0].mean(1),P[z][:,:,2].mean(1));best.append((len(np.unique((t*6).astype(int)))*np.linalg.norm(np.cross(P[z[:,1]]-P[z[:,0]],P[z[:,2]]-P[z[:,0]]),axis=1).sum(),n,int(i),g))
    if not best:return
    b_=max(t[0] for t in best);S=[(t[1],t[3]) for t in best if t[0]>.45*b_];main={(t[1],t[2]) for t in best if t[0]>.45*b_}   # also in two halves
    X=np.concatenate([np.einsum('ij,fjk->fik',G,e.sh[n]['P'][f]).reshape(-1,3) for n,f in S]);R=[(n,x) for n,f in S for x in f];K=cKDTree(X);c=0
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
        P=q['P'];m=min(len(P),len(skip[n]));own_=skip[n][:m]&(P[:m,1]>.86)&~np.isin(e.pieces(n)[:m],[i for a,i in main if a==n]);v=np.flatnonzero(~np.isin(e.pieces(n)[:m],getattr(e,'still',{}).get(n,[]))&(~skip[n][:m]&(P[:m,1]>.70)|own_)&(P[:m,1]<top)&(e.on(n,'Hip|Skirt|Cloth|Spine1|Leg1')[:m]>.6)&(upper(e,n)[:m]<.3)&(P[:m,2]>-.08))
        if not len(v):continue
        lp=e.lodpieces(n);lg_=e.on(n,'[LR]_Leg|[LR]_Knee');s1_=np.bincount(lp,lg_[:len(lp)])/np.maximum(np.bincount(lp),1);x1_=np.bincount(lp,P[:len(lp),0]>0)/np.maximum(np.bincount(lp),1);v=v[~((s1_>.8)&((x1_<.02)|(x1_>.98)))[lp[v]]|skip[n][v]]   # a garter goes with its leg
        if not len(v):continue
        lp=e.lodpieces(n);lo=np.full(lp.max()+1,9.);hi=-lo;np.minimum.at(lo,lp,P[:len(lp),1]);np.maximum.at(hi,lp,P[:len(lp),1]);sz=np.zeros(lp.max()+1)
        for a in range(3):x0=np.full(lp.max()+1,9.);x1=-x0;np.minimum.at(x0,lp,P[:len(lp),a]);np.maximum.at(x1,lp,P[:len(lp),a]);sz=np.maximum(sz,x1-x0)
        v=v[hi[lp[v]]<1.16];d,j=K.query(P[v],6)
        ok=d[:,0]<near;v,d,j=v[ok],d[ok],j[ok]
        if not len(v):continue
        g=np.exp(-(d/(d[:,:1]+.006))**2);g/=g.sum(1,keepdims=True)
        W={};fi=j//len(G);bc=G[j%len(G)]
        for a in range(j.shape[1]):
            for x in np.unique(fi[:,a]):
                k=np.flatnonzero(fi[:,a]==x);m_,t=R[x];s=e.sh[m_]
                for z in range(3):
                    for u in range(s['W'].shape[1]):
                        ww=s['W'][t[z],u]
                        if ww>0:nm=str(s['bone'][s['I'][t[z],u]]);W.setdefault(nm,np.zeros(len(v)));W[nm][k]+=ww*bc[k,a,z]*g[k,a]
        s_=(1-sm(P[v,1],low,top))*np.where(skip[n][v],sm(P[v,1],.86,.90),1)
        for i in np.unique(lp[v]):   # an ornament moves as one
            if sz[i]<small:
                k=lp[v]==i;s_[k]=s_[k].mean()
                for b in W:W[b][k]=W[b][k].mean()
        M={b:x*s_ for b,x in W.items() if b in e.pal};tt=sum(M.values())/np.maximum(s_,1e-9);M={b:x/np.maximum(tt,1e-9) for b,x in M.items()}
        for j_ in range(q['W'].shape[1]):
            nm=q['bone'][q['I'][v,j_]].astype(str)
            for b in np.unique(nm):M[b]=M.get(b,0)+np.where(nm==b,q['W'][v,j_],0)*(1-s_)
        e.weigh(n,v,{b:np.broadcast_to(x,(len(v),)) for b,x in M.items() if b in e.pal});c+=len(v)
    print(e.m,'lies on the laid cloth and moves with it:',c,'cloth',sorted((n[len(e.m)+1:],i) for n,i in main))
def auto(e,gone={}):
    """{shape: pieces} that hang round the legs: cloth that reaches under the hip, with the studs and buckles on it; not legwear and guards on one leg, capes, sleeves, swords and what hangs at the
    belt. gone {shape: pieces that are left out in the saddle}: second result, the same with the small parts that belong to them"""
    from autocut import kind as kd,legwear
    from scipy.spatial import cKDTree
    o={};C=[];go={n:list(v) for n,v in gone.items()};pts=lambda n,i:points(e.sh[n]['P0'],(lambda f:f[np.isin(e.pieces(n)[f[:,0]],i)])(e.faces(n,0)))
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
        pc=e.pieces(n);h=pc[q['F'][:,0]]
        for i in np.unique(h):
            i=int(i);v=np.unique(q['F'][h==i]);P=q['P0'][v];lo,hi=P.min(0),P.max(0)
            if len(v)<4 or i in go.get(n,[]):continue
            t,_,_=kd(e,n,i);x=hi-lo
            if x.max()<.20:C.append((n,i,P,lo[1]))
            if lo[1]>.93 or t in('arm','cape') or legwear(e,n,i) or e.on(n,'Foot|Toe')[v].mean()>.2:continue
            if lo[0]*hi[0]>0 and hi[1]<.93 and e.on(n,'Leg|Knee|Foot|Toe')[v].mean()>.85:continue   # on one leg, and moves with it
            low=P[P[:,1]<.95];an=np.abs(np.degrees(np.arctan2(low[:,0],low[:,2])))
            if np.ptp(P[:,1])>.3 and (hi[1]>1.2 and np.percentile(an,3)>75 or upper(e,n)[v][P[:,1]<.95].mean()>.6):print(e.m,'a cape?',n,i,lo.round(2),hi.round(2));o.setdefault('cape',{}).setdefault(n,[]).append(i);continue
            if t=='cloth' or t=='back' and x.max()>.13:o.setdefault(n,[]).append(i)
    cp=o.pop('cape',{});big={n:[int(i) for i in np.unique(e.pieces(n)[e.sh[n]['F'][:,0]]) if i not in go.get(n,[]) and not any(c[0]==n and c[1]==i for c in C)] for n in e.sh if 'hadow' not in n and 'Body' not in n and 'Gradation' not in n};K=cKDTree(np.concatenate([pts(n,i) for n,i in big.items() if i]))
    if o:
        T=cKDTree(np.concatenate([pts(n,i) for n,i in o.items()]));k={n:[i for i in v if i<9999] for n,v in go.items() if v};U=cKDTree(np.concatenate([pts(n,i) for n,i in k.items()])) if k else None
        for n,i,P,l in C:
            if i in o.get(n,[]):continue
            d=T.query(P)[0].min()
            if U is not None and np.ptp(P,axis=0).max()<.10 and U.query(P)[0].min()<min(d,.02,K.query(P)[0].min()-.002):go.setdefault(n,[]).append(i)
            elif d<.015 and l<.93 and np.ptp(P,axis=0).max()<.10:o.setdefault(n,[]).append(i)
    return o,go,cp
