"""Riding capes: a cape made shorter as a tailor would, its cloth joints with it. short(m) writes a copy of the outfit's game file in which the cape's vertices (every detail level and the shadow) and the
joints of its cloth chains went through the same smooth map; weights, pictures and cloth settings stay. So it hangs, folds and swings like the original, only shorter. The step before it (capeshort.py)
left the joints where they were: the cloth then hung on the upper joints alone and stood in crumples on the saddle (owner, 2026-12-27: "looks crumpled and not flowing naturally").
Lengths follow the game's own capes of the mounted classes (CD_353b, 354a, 355b, 393b end at .64 to .76 of the standing figure)."""
import os,sys,re,struct
import numpy as np,zstandard
from scipy.ndimage import gaussian_filter1d
# {outfit: [dict(chains (pattern on the group's tag), H: height of the hem, T: what lies above it stays, spread: how much of the hem's own width stays, keep: (height of the border, its share of the length that stays))]}
from capelist import CAPES
GATHER={}   # {outfit: [(shape, vertices of the part that was taken out below the belt)]}: kit.Garment leaves its faces out
def mapper(P,H,T,spread=.35,keep=(.12,.85),depth=None,front=0.,slim=1.,open=(.5,1.15),plain=None,back=0.,vent=(.45,1.05),slide=0.,slant=.35):
    """the map of the cape with the points P: heights below T move up so that the lowest comes to H; the width follows; slim: a wide bell hangs closer, down to this share of its width at the hem; front: so much shorter before the body, fully up to the direction open[0] (radians from straight ahead), not at all from open[1] on; plain: for a cape torn to unequal tails, whose lowest rows are a single corner: every point keeps its place across the back, times this share at the hem"""
    y0=np.percentile(P[:,1],.5);T=min(T,P[:,1].max()-.02);n=80;yy=np.linspace(y0,T,n);b=np.clip(((P[:,1]-y0)/(T-y0)*(n-1)),0,n-1).round().astype(int);ok=P[:,1]<=T+.02
    if H<=y0+.01:return None
    def prof(v,q):
        o=np.full(n,np.nan)
        for k in range(n):
            s=v[ok&(np.abs(b-k)<=2)]
            if len(s)>2:o[k]=np.percentile(s,q)
        z=np.flatnonzero(np.isfinite(o));return gaussian_filter1d(np.interp(np.arange(n),z,o[z]),4,mode='nearest')
    x0,x1,z0,z1=prof(P[:,0],2),prof(P[:,0],98),prof(P[:,2],5),prof(P[:,2],95)
    m=min(keep[0],(T-y0)*.4);h=min(m*keep[1],(T-H)*.55)   # the border keeps its height, the plain cloth above it gives
    # a monotone curve through (y0,H), (y0+m,H+h), (T,T) that leaves T with slope 1
    from scipy.interpolate import PchipInterpolator
    s=np.linspace(0,1,40);A=np.array([y0,H]);k0=h/m;c=PchipInterpolator([y0-.3,y0,y0+m,y0+m+(T-y0-m)*.5,T,T+.05],[H-.3*k0,H,H+h,H+h+(T-H-h)*.44,T,T+.05])
    if slide:   # a hem moved up as it is, pattern and all, as a tailor takes a skirt up at the waist: what is too long is gathered in the last hand's breadth (slide) below the belt
        g=min(slide,(T-H)*.4);mid=(np.arange(-1,37)+.5)/36*2*np.pi-np.pi;way=lambda X:np.arctan2(X[:,0],X[:,2]+.02);ring=lambda v,X:np.interp(way(X),mid,np.r_[v[-1],v,v[0]])
        def hem(P):   # the height of the hem in 36 directions
            b_=((way(P)+np.pi)/(2*np.pi)*36).astype(int)%36;h_=np.full(36,np.nan)
            for k in range(36):
                m_=(b_==k)&(P[:,1]<T-.05)
                if m_.sum()>3:h_[k]=np.percentile(P[m_,1],2)
            z=np.flatnonzero(np.isfinite(h_));return gaussian_filter1d(np.interp(np.arange(36),np.r_[z-36,z,z+36],np.tile(h_[z],3)),1.2,mode='wrap') if len(z) else np.full(36,T)
        h0=hem(P);t0=np.minimum(np.maximum(h0,H),T-g-.05)   # every direction by its own length: the short side of a slanted hem would go up under the belt with the long one
        def lift(X,Q=None):
            """how far the cloth goes up; Q: the piece it belongs to. A shorter layer over the skirt goes up less and stays the shorter one"""
            if Q is None:return ring(t0-h0,X).clip(0)
            h=np.maximum(hem(Q),h0);return ring(np.minimum(np.maximum(h,t0+slant*(h-h0)),np.maximum(h,T-.05))-h,X).clip(0)
        def slid(X,L=None):   # the joints (no L) keep some room below the belt; the cloth is cut off at the belt, as a tailor takes a skirt up at the waist
            y=X[:,1]
            if L is not None:return np.where(y>=T,y,np.minimum(y+L,T))
            L=lift(X);s_=T-g-L;return np.where(y>=T,y,np.where(y<s_,y+L,T-g+g*(y-s_)/(T-s_)))
    f=lambda y:np.where(y>=T,y,c(np.clip(y,y0-.3,T)))
    at=lambda t,y:np.interp(y,yy,t)
    def go(X,L=None):
        X=np.asarray(X,float);y=X[:,1];Y=slid(X,L) if slide else f(y);lo,hi=at(x0,y),at(x1,y);a,b_=at(x0,Y),at(x1,Y);w=np.maximum(hi-lo,.02);W=np.maximum(b_-a,.02);W2=W*(1-spread)+w*spread;g_=1-(1-slim)*np.clip((T-Y)/max(T-H,.01),0,1);W2=W2*g_;c0,c1=(lo+hi)/2,(a+b_)/2;c1=c1*(1-spread)+c0*spread
        if plain:c0=c1=np.zeros(len(X));W2=w*(1-(1-plain)*np.clip((T-Y)/max(T-H,.01),0,1))
        r=W2/w;x=c1+(X[:,0]-c0)*r;q0,q1=(at(z0,y)+at(z1,y))/2,(at(z0,Y)+at(z1,Y))/2;s_=spread if depth is None else depth;z=(q1*(1-s_)+q0*s_)*g_+(X[:,2]-q0)*np.clip(r,.6*slim,1.);k=np.clip((T-y)/.06,0,1);k=k*k*(3-2*k)
        if front:   # shorter before the body, where a rider's skirt would lie on the pommel
            t=np.clip((open[1]-np.abs(np.arctan2(X[:,0],X[:,2]+.02)))/(open[1]-open[0]),0,1);Y=Y+front*t*t*(3-2*t)*np.clip((T-Y)/max(T-H,.01),0,1)
        if back:   # and behind, where the raised back of the saddle stands: fully up to vent[0] radians from straight behind, not at all from vent[1] on
            t=np.clip((vent[1]-np.abs(np.arctan2(X[:,0],-(X[:,2]+.02))))/(vent[1]-vent[0]),0,1);Y=Y+back*t*t*(3-2*t)*np.clip((T-Y)/max(T-H,.01),0,1)
        return np.c_[X[:,0]+(x-X[:,0])*k,Y,X[:,2]+(z-X[:,2])*k]
    go.lift,go.top=(lift,lambda X:ring(t0,X)[0]) if slide else (None,None);return go
def unroll(P,T,cone):
    """a train that lies on the floor, or a hem spread out on it, becomes hanging cloth first: what lies outside a cone round the body counts as further length. Without it the map would lift the floor with the
    train on it: a flat brim round the hip. The hem keeps the heights it had in every direction"""
    n=36;c=np.array([0.,-.02]);S=lambda v,k:gaussian_filter1d(v,k,mode='wrap')
    def pol(X):d=X[:,[0,2]]-c;return np.arctan2(d[:,0],d[:,1]),np.hypot(d[:,0],d[:,1])
    a,r=pol(P);b=np.floor((a+np.pi)/(2*np.pi)*n).astype(int)%n;y=P[:,1]
    def per(f,k):
        o=np.full(n,np.nan)
        for i in range(n):
            m=(b==i)&k
            if m.sum()>2:o[i]=f(m)
        z=np.flatnonzero(np.isfinite(o));q=np.r_[z-n,z,z+n];return np.interp(np.arange(n),q,np.tile(o[z],3))
    T=min(T,y.max()-.02)
    r0=np.maximum(S(per(lambda m:np.percentile(r[m],90),(y<T)&(y>T-.2)),2.),.10)
    at=lambda v,a:np.interp((a+np.pi)/(2*np.pi)*n-.5,np.arange(-1,n+1),np.r_[v[-1],v,v[0]])
    ln=lambda a,r,y:(T-y)+np.maximum(r-at(r0,a)-cone*(T-y),0)
    s=ln(a,r,y);k=y<T;lo=S(per(lambda m:np.percentile(y[m],2),k),1.);mx=S(per(lambda m:np.percentile(s[m],99),k),1.);q=np.clip((T-lo)/np.maximum(mx,.02),.05,1.)
    def go(X):
        X=np.asarray(X,float);a,r=pol(X);y=X[:,1];d=y<T;Y=np.where(d,T-ln(a,r,y)*at(q,a),y);R=np.where(d,np.minimum(r,at(r0,a)+cone*(T-Y)),r);t=R/np.maximum(r,1e-6);return np.c_[c[0]+(X[:,0]-c[0])*t,Y,c[1]+(X[:,2]-c[1])*t]
    return go
def slope(P,C,T,cone,top=None):
    """what the map has made too flat (the flare of a long hem on a few centimetres of height) hangs steeper: no direction reaches further out than a cone round the body, folds and layers keep their proportions.
    P: the cloud as it was, C: as mapped"""
    T=top or min(T,P[:,1].max()-.02);n=36;c=np.array([0.,-.02]);pol=lambda X:(np.arctan2(X[:,0]-c[0],X[:,2]-c[1]),np.hypot(X[:,0]-c[0],X[:,2]-c[1]))
    a,r=pol(P);b=((a+np.pi)/(2*np.pi)*n).astype(int)%n;o=np.full(n,np.nan)
    for i in range(n):
        m=(b==i)&(P[:,1]<T+.02)&(P[:,1]>T-.08)
        if m.sum()>2:o[i]=np.percentile(r[m],85)
    z=np.flatnonzero(np.isfinite(o));r0=gaussian_filter1d(np.interp(np.arange(n),np.r_[z-n,z,z+n],np.tile(o[z],3)),1.5,mode='wrap')
    a,r=pol(C);y0=C[:,1].min();h=np.arange(y0-.01,T+.02,.01);G=np.zeros((len(h),n));b=((a+np.pi)/(2*np.pi)*n).astype(int)%n;j=np.round((C[:,1]-h[0])/.01).astype(int);k=j<len(h);np.maximum.at(G,(j[k],b[k]),r[k])
    from scipy.ndimage import maximum_filter,gaussian_filter
    G=gaussian_filter(maximum_filter(G,(3,3),mode=('nearest','wrap')),(1.,1.),mode=('nearest','wrap'));K=np.minimum(1,(r0[None]+cone*np.clip(T-h,0,None)[:,None]+.004)/np.maximum(G,.02));K=gaussian_filter(K,(1.5,1.),mode=('nearest','wrap'));K=np.pad(K,((0,0),(1,1)),mode='wrap')
    from scipy.ndimage import map_coordinates
    def go(X):
        X=np.asarray(X,float);a,r=pol(X);t=map_coordinates(K,[(X[:,1]-h[0])/.01,(a+np.pi)/(2*np.pi)*n+.5],order=1,mode='nearest');t=np.where(X[:,1]<T+1e-6,t,1);return np.c_[c[0]+(X[:,0]-c[0])*t,X[:,1],c[1]+(X[:,2]-c[1])*t]
    return go
def splice(P,s,H,lap=.015,tight=.985,trim=None,T=9.):
    """a long skirt taken up in the middle, as a tailor does it when neither the folds below the belt nor the border may suffer. P: its points; s: (y1, y2, k): the cloth stays as it is down to y1, the border from y2 down
    is sewn on there, k times as high and as much narrower as the skirt is narrower there; ('band', b, k): the border is b high above the hem in every direction (slanted hems) and ends at H; a number: cut off there.
    trim: (front, open, back, vent) as in mapper: before the body and behind it so much more is cut out that the border ends there at once where a rider's hem ends, instead of being pushed up.
    Returns the map and the test for what lay between and goes"""
    n=36;c=np.array([0.,-.02]);pol=lambda X:(np.arctan2(X[:,0]-c[0],X[:,2]-c[1]),np.hypot(X[:,0]-c[0],X[:,2]-c[1]));a,r=pol(P);b=((a+np.pi)/(2*np.pi)*n).astype(int)%n;at=lambda t,a:np.interp((a+np.pi)/(2*np.pi)*n-.5,np.arange(-1,n+1),np.r_[t[-1],t,t[0]])
    def per(f,sm=1.5):
        o=np.full(n,np.nan)
        for i in range(n):
            m=f(i)
            if m is not None:o[i]=m
        z=np.flatnonzero(np.isfinite(o));return gaussian_filter1d(np.interp(np.arange(n),np.r_[z-n,z,z+n],np.tile(o[z],3)),sm,mode='wrap') if len(z) else np.ones(n)
    if trim is not None:
        g=(np.arange(n)+.5)/n*2*np.pi-np.pi;bump=lambda d,o:(lambda t:t*t*(3-2*t))(np.clip((o[1]-d)/(o[1]-o[0]),0,1));H=np.minimum(H+trim[0]*bump(np.abs(g),trim[1])+trim[2]*bump(np.pi-np.abs(g),trim[3]),T-.05)
    low=lambda:per(lambda i:np.percentile(P[b==i,1],1) if (b==i).sum()>5 else None,1.)
    if not isinstance(s,tuple):y1=np.maximum(np.full(n,float(s or 0)),H if trim is not None else -9.);y2=np.full(n,-9.);k=1.;t=np.ones(n)
    else:
        if s[0]=='band':h=per(lambda i:np.percentile(P[b==i,1],1) if (b==i).sum()>5 else None,1.);k=s[2];y2=h+s[1];y1=np.maximum(H+s[1]*k-lap,y2)
        else:
            y1,y2,k=np.full(n,float(s[0])),np.full(n,float(s[1])),s[2]
            if trim is not None:y1=np.clip(H-lap-(np.minimum(low(),y2)-y2)*k,y1,T-.03)
        def rad(y):
            def f(i):
                m=(b==i)&(np.abs(P[:,1]-y[i])<.035);return np.percentile(r[m],85) if m.sum()>2 else None
            return per(f)
        t=rad(y1)/rad(y2)*tight;t=np.where(y1-y2<.02,1.,t)
    def go(X):
        X=np.asarray(X,float);y=X[:,1];a,_=pol(X);u,v=at(y1,a),at(y2,a);same=u-v<.02;low=(y<(u+v)/2)&~same;q=np.where(low,at(t,a),1.);Y=np.where(same,y,np.where(low,u+lap+(np.minimum(y,v)-v)*k,np.maximum(y,u)));return np.c_[c[0]+(X[:,0]-c[0])*q,Y,c[1]+(X[:,2]-c[1])*q]
    def mid(X):a,_=pol(X);u,v=at(y1,a),at(y2,a);return (X[:,1]>v)&(X[:,1]<u)&(u-v>=.02)
    return go,mid
def splicer(m,src,s,sh,share,A,H):
    """splice() for a whole skirt: 'splice' for all its pieces, 'parts' {(shape, piece): other heights}; beads and plates go as they are with the cloth they lie on, those of the part taken out go"""
    from rideredit import Edit
    from scipy.spatial import cKDTree
    e=Edit(m,src);d=s.get('splice');same=(lambda X:np.asarray(X,float),lambda X:np.zeros(len(X),bool));tr=dict(trim=(s.get('front',0.),s.get('open',(.5,1.15)),s.get('back',0.),s.get('vent',(.45,1.05))),T=s.get('T',1.15)) if s.get('trim') else {};main=splice(A,d,H,**tr) if d or tr else same;pt={}
    for (w,i),q in s.get('parts',{}).items():
        n=e.named(w)[0];P=e.sh[n]['P0'][e.pieces(n)==i]
        if isinstance(q,tuple) and q[0]=='small':   # a stiff ornament gets smaller round the place it hangs from
            c=P[P[:,1]>P[:,1].max()-.06].mean(0);pt[n,i]=((lambda X,c=c,k=q[1]:c+(np.asarray(X,float)-c)*k),same[1])
        else:pt[n,i]=splice(P,q,H,**tr) if q or tr else same
    if not d and not tr and pt:   # the joints follow the piece named first
        main=next(iter(pt.values()))
    res={};keep={}
    def do(n,v,p):
        pc=e.pieces(n)[v];small=np.zeros(len(v),bool);mv=np.zeros((len(v),3));mid=np.zeros(len(v),bool);who=np.zeros(len(v),int);L=[main]
        for i in np.unique(pc):
            h=np.flatnonzero(pc==i);f=pt.get((n,i),main if d else same);o=(p[h].max(0)+p[h].min(0))/2
            if (n,i) not in pt and np.ptp(p[h],axis=0).max()<.12:small[h]=True;mv[h]=f[0](o[None])[0]-o;mid[h]=f[1](p[h]).mean()>.5
            else:
                if f not in L:L.append(f)
                who[h]=L.index(f);mid[h]=f[1](p[h])
        def fn(X):
            Y=np.array(X,float);Z=Y.copy()
            for q,f in enumerate(L):
                h=(who==q)&~small
                if h.any():Y[h]=f[0](Z[h])
            Y[small]+=mv[small];return Y
        return fn,mid
    for n,P,I,w in sh:
        if 'hadow' in n:continue
        v=np.flatnonzero((share[n]>.01)&(P[:,1]<s.get('T',1.15)+.02))
        if len(v):fn,mid=do(n,v,P[v]);keep[n]=(P[v],fn(P[v]),mid,share[n][v]>.6)
    C0=np.concatenate([x[0] for x in keep.values()]);C1=np.concatenate([x[1] for x in keep.values()]);M=np.concatenate([x[2] for x in keep.values()]);G=np.concatenate([x[3] for x in keep.values()]);tree=cKDTree(C0)
    def of(n,v,p):
        if 'hadow' not in n:return do(n,v,p)
        j=tree.query(p)[1];o=C1[j]-C0[j];return (lambda X:np.asarray(X,float)+o),M[j]   # the shadow follows the cloth
    top=np.concatenate([P[(share[n]>.6)&(P[:,1]>=s.get('T',1.15)+.02)] for n,P,_,_ in sh if 'hadow' not in n]);return dict(cloud=np.r_[C1[G&~M],top],of=of,all=main[0])
def turn(a,b):
    """the smallest turn that takes direction a to b"""
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
LEG=re.compile('Leg2|Knee|Foot|Toe');SOFT=re.compile('Cloth|Skirt|Apron');ARM=re.compile('Arm|Hand|Finger|Thumb|Wrist|Elbow|Clavicle|Mant|Cape')
def skirtpieces(m,src,s):
    """{shape: share of each vertex that is skirt}: pieces that hang from the waist on cloth joints (with their beads and tassels), those named in add, without those in skip"""
    from rideredit import Edit
    from scipy.spatial import cKDTree
    e=Edit(m,src);o={};H=s['H'];pts=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n:continue
        pc=e.pieces(n);P=q['P0'];nm=np.array([str(x) for x in q['bone']]);k=np.zeros(len(P));on=lambda r:(q['W']*np.array([bool(r.search(x)) for x in nm])[q['I']]).sum(1)
        soft,arm=on(SOFT),on(ARM)+(q['W']*np.array([bool(re.search('__S[lr]_',x)) and x in e.X and abs(e.X[x][0])>.35 and e.X[x][1]>.70 for x in nm])[q['I']]).sum(1);caped=on(re.compile(s.get('not','__(M[a-z]|Sw|Xx)_')));sh_=n[len(m)+1:].split('__')[0]
        big=[]
        for i in range(pc.max()+1):
            v=np.flatnonzero(pc==i)
            if not len(v):continue
            y=P[v,1];ok=(soft[v].mean()>.25 and y.min()<H+.10 and arm[v].mean()<.3 and caped[v].mean()<.3 and y.max()<1.6 and (y.min()<H or len(v)<400))
            ok=ok and not s.get('only') and (sh_,i) not in s.get('skip',()) or (sh_,i) in s.get('add',())
            if ok:big.append((y.max()<H,i,v))
        for low,i,v in sorted(big,key=lambda x:x[0]):   # what lies wholly below the new hem goes with the skirt only where it hangs from it: no tassels of the greaves, no parts of a weapon that lie at the origin
            if low and (sh_,i) not in s.get('add',()) and (not pts or cKDTree(np.concatenate(pts)).query(P[v])[0].min()>.03):continue
            k[v]=1-np.clip(arm[v]*2,0,1);pts.append(P[v])
        if k.any():o[n]=k
    T=cKDTree(np.concatenate(pts))
    for n,q in e.sh.items():
        if 'hadow' in n:o[n]=(T.query(q['P0'])[0]<.004).astype(float)
    return o
def thighs(b,d,S,sh,pcs,s):
    """a skirt that ends on the thigh moves with the thigh, not with shin and foot"""
    ix={n:[k for k,i in enumerate(b.sl) if b.name[i]==n] for n in('Jnt_L_Leg1','Jnt_R_Leg1')};nm=[b.name[i] for i in b.sl];side={k:'Jnt_%s_Leg1'%x[4] for k,x in enumerate(nm) if LEG.search(x)}
    for n,P,I,w in sh:
        if n not in pcs or '_i0' not in S[n][0]:continue
        f,o,st=S[n][0]['_i0'];c={0x30b:4,0x309:2,0x302:1}.get(f)
        if c is None:print('thighs: format',hex(f));continue
        for i in np.flatnonzero(pcs[n]>.5):
            for q in range(c):
                k=d[o+st*int(i)+q]
                if k in side and q<w.shape[1] and w[i,q]>0 and ix[side[k]]:
                    t=[x for x in ix[side[k]]];d[o+st*int(i)+q]=t[0]
def short(m,src=None,out=None,spec=None):
    from rideredit import Body,slots,raw,unpack,pack,skinw,Q
    import bfresw as B
    spec=spec or CAPES[m];GATHER.pop(m,None);b=Body(m,src);d=b.d;N=len(b.name);W=b.W0.copy();g=[re.match(r'^(.*__([A-Za-z]+)_)([0-9a-z])([0-9a-z])$',n) for n in b.name];moved=np.zeros(N,bool)
    S=slots(bytes(d));sh=[(n,np.asarray(P,float),*skinw(at,len(P))) for n,P,uv,f,at in B.bfres_shapes(bytes(d))];new={n:P.copy() for n,P,_,_ in sh};orig={n:P.copy() for n,P,_,_ in sh};jac={}
    for s in spec:
        if s.get('skirt'):
            pcs=skirtpieces(m,src,s);w_={}
            for n,P,I,w in sh:   # the chains that move these pieces
                if n in pcs:
                    for q in range(w.shape[1]):np.add.at(w_.setdefault('w',np.zeros(N)),b.sl[I[pcs[n]>0,q]],w[pcs[n]>0,q])
            tags={g[i][1] for i in range(N) if g[i] and w_['w'][i]>1};tags-={x for x in tags if re.search('__S[lr]_',x) and np.mean([abs(b.W0[i,0,3]) for i in range(N) if g[i] and g[i][1]==x])>.35};js=np.array([bool(x and x[1] in tags) for x in g])&~moved   # the cape's own joints stay where the cape's map put them
        else:js=np.array([bool(x and re.fullmatch(s['chains'],x[1].replace('Jnt_','').replace('Cloth',''))) for x in g]);assert js.any(),(m,s['chains'])
        own=np.isin(np.arange(N),np.flatnonzero(js))
        for i in range(N):   # small joints that hang on the cape's joints
            if b.par[i]>=0 and own[b.par[i]]:own[i]=True
        share={n:(w*own[b.sl][I]).sum(1) for n,_,I,w in sh}
        if s.get('skirt'):
            for n in share:share[n]=pcs[n] if n in pcs else np.zeros(len(share[n]))
        for w_,i in s.get('whole',()):   # a poncho is one piece of cloth with sleeves: all of it goes through the map
            from rideredit import Edit
            e=Edit(m,src);n=e.named(w_)[0];share[n][e.pieces(n)==i]=1.;t=next(k for k in share if 'hadow' in k)
            from scipy.spatial import cKDTree
            x=next(q[1] for q in sh if q[0]==t);share[t]=np.where(cKDTree(e.sh[n]['P0'][e.pieces(n)==i]).query(x)[0]<.004,1.,share[t])
        for w_,i,y in s.get('cut',()):   # a torn hem goes: the piece ends in a clean line at this height before it is shortened (kit.Garment leaves out the faces below it)
            from rideredit import Edit
            e=Edit(m,src);n=e.named(w_)[0];q=next(x for x in sh if x[0]==n)[1];v=e.pieces(n)==i;q[v,1]=np.maximum(q[v,1],y(q[v]) if callable(y) else y);new[n][v,1]=q[v,1]
        A=np.concatenate([P[share[n]>.6] for n,P,_,_ in sh if 'hadow' not in n]);HH=s.get('H',round(.80*b.W0[b.ix['Jnt_C_Hip'],1,3],3));sp=splicer(m,src,s,sh,share,A,HH) if s.get('splice') or s.get('parts') or s.get('trim') else None;cone=s.get('cone');pre=unroll(A,s.get('T',1.15),cone*.4) if cone else lambda X:np.asarray(X,float);A0=A;A=sp['cloud'] if sp else A;pre=(lambda X:np.asarray(X,float)) if sp else pre;HH=max(HH,np.percentile(pre(A)[:,1],.5)+.012) if sp else HH;go_=mapper(pre(A),HH,s.get('T',1.15),**{k:v for k,v in s.items() if k in('spread','keep','depth','front','slim','open','plain','back','vent','slide','slant') and not(sp and s.get('trim') and k in(('front','back') if s.get('splice') else ('front',)))})
        if s.get('fan'):   # a fan of tail feathers gets smaller round the point it opens from
            c_,k_=map(np.array,s['fan']);cone=None;pre=lambda X:np.asarray(X,float)
            def go_(X):o=X-c_;w=np.clip((np.linalg.norm(o,axis=1)-.12)/.15,0,1)[:,None];return c_+o*(1-(1-k_)*w*w*(3-2*w))
        if go_ is None:continue
        fit=slope(A,go_(pre(A)),s.get('T',1.15),cone) if cone else lambda X:X
        if s.get('slide') and s.get('skirt') and not s.get('gather') and not s.get('fan'):   # how far each piece goes up; where the cloth is cut off below the belt it lies as close as there
            from rideredit import Edit
            pieces=Edit(m,src);sh.sort(key=lambda x:'hadow' in x[0]);LS={};C_=[]
            for n,P,I,w in sh:
                k=np.clip(share[n]*s.get('hold',1.6),0,1);v=np.flatnonzero((k>0)&(P[:,1]<s.get('T',1.15)+.02))
                if 'hadow' in n or not len(v):continue
                p=P[v]
                pc=pieces.pieces(n)[v];q_=pre(p);lf=go_.lift;L=np.zeros(len(v));out_=np.zeros(len(v),bool);T_=s.get('T',.94)
                for i in np.unique(pc):
                    c=pc==i;X_=q_[c];size=np.ptp(X_,axis=0).max()
                    if size>.12:L[c]=lf(X_,X_);out_[c]=(X_[:,1]<T_)&(X_[:,1]+L[c]>=T_-1e-6)
                    else:   # beads, studs and shells go up with the cloth they lie on; those of the part that is taken out go, those above the new hem stay where they are
                        o=X_.mean(0)[None];l=lf(o)[0]
                        if o[0,1]+l<T_-.02:L[c]=l
                        elif o[0,1]<go_.top(o)+.03:out_[c]=True
                if out_.any():GATHER.setdefault(m,[]).append((n,v[out_]))
                LS[n]=L;c=share[n][v]>.6;C_.append((p[c],go_(pre(p[c]),L[c])))
            fc=slope(np.concatenate([x[0] for x in C_]),np.concatenate([x[1] for x in C_]),s.get('T',1.15),cone or .5,top=min(s.get('T',1.15),A[:,1].max()-.02))
        for n,P,I,w in sh:
            k=np.clip(share[n]*s.get('hold',1.6),0,1)[:,None];v=np.flatnonzero((k[:,0]>0)&(P[:,1]<(9. if s.get('fan') else s.get('T',1.15)+.02)))
            if not len(v):continue
            p=P[v]
            if s.get('slide') and s.get('skirt') and not s.get('gather') and not s.get('fan'):
                if 'hadow' in n:   # the shadow follows the cloth
                    a_=np.concatenate([orig[x] for x in new if 'hadow' not in x]);b_=np.concatenate([new[x] for x in new if 'hadow' not in x]);from scipy.spatial import cKDTree;new[n][v]+=((b_-a_)[cKDTree(a_).query(p)[1]]+p-new[n][v])*k[v];continue
                go=lambda X,L=LS[n]:fc(go_(pre(X),L))
            elif sp:
                k[v]*=1.;fn,mid=sp['of'](n,v,p);GATHER.setdefault(m,[]).append((n,v[mid]));go=lambda X,fn=fn:fit(go_(fn(X)))
            else:go=lambda X:fit(go_(pre(X)))
            new[n][v]+=(go(p)-new[n][v])*k[v]   # what an earlier map of the list did stays, by the share that is not this one's
            J=np.stack([(go(p+e)-go(p-e))/2e-3 for e in np.eye(3)*1e-3],2);J=np.eye(3)+(J-np.eye(3))*k[v][:,:,None];bad=np.abs(np.linalg.det(J))<1e-3;J[bad]=np.eye(3);jac.setdefault(n,[]).append((v,J))
        go=lambda X:fit(go_(sp['all'](X) if sp else pre(X)));pos=go(b.W0[:,:3,3])
        if s.get('even',not s.get('skirt')):   # the joints of a strip keep their shares of its length: where the map gathers the cloth they came to lie a centimetre apart, and the strip folded there
            for i in np.flatnonzero(own):
                if b.par[i]>=0 and own[b.par[i]]:continue
                c=[i]
                while True:
                    k=[j for j in range(N) if b.par[j]==c[-1] and own[j] and g[j]]
                    if len(k)!=1:break
                    c.append(k[0])
                if len(c)<3:continue
                q=b.W0[c,:3,3];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
                if l[-1]<.05:continue
                L_=np.interp(-s['low'],-q[:,1],l) if 'low' in s else l[-1]   # the strip as far as the cut has left it
                u=np.linspace(0,L_,24*len(c));y=go(np.stack([np.interp(u,l,q[:,e]) for e in range(3)],1));r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(y,axis=0),axis=1))]
                pos[c]=np.stack([np.interp(l/l[-1]*r[-1],r,y[:,e]) for e in range(3)],1)
        for i in np.flatnonzero(own):moved[i]=True;W[i,:3,3]=pos[i]
        for i in np.flatnonzero(own):
            c=[k for k in range(N) if b.par[k]==i and own[k]]
            if c:o=b.W0[c[0],:3,3]-b.W0[i,:3,3];q=W[c[0],:3,3]-W[i,:3,3];W[i,:3,:3]=turn(o,q)@b.W0[i,:3,:3] if np.linalg.norm(o)>1e-6 and np.linalg.norm(q)>1e-6 else b.W0[i,:3,:3]
            elif own[b.par[i]]:p=b.par[i];W[i,:3,:3]=W[p,:3,:3]@b.W0[p,:3,:3].T@b.W0[i,:3,:3]
        if s.get('skirt'):thighs(b,d,S,sh,pcs,s)
        print(m,s.get('chains','skirt'),'%.2f -> %.2f'%(A[:,1].min(),go(A)[:,1].min()),int(own.sum()),'joints')
    # skeleton
    from scipy.spatial.transform import Rotation as Ro
    a=d.find(b'FSKL');inv=Q(d,a+32)
    for i in range(N):
        p=b.par[i]
        if not(moved[i] or p>=0 and moved[p]):continue
        L=(np.linalg.inv(W[p]) if p>=0 else np.eye(4))@W[i];x=b.B[i];R=Ro.from_matrix(L[:3,:3]);r=np.r_[R.as_euler('xyz'),1.] if (x['flags']>>12)&7 else R.as_quat();struct.pack_into('<7f',d,x['srt_off']+12,*r,*L[:3,3])
        fl=x['flags']&~0xff000000 if False else x['flags']
    for k,i in enumerate(b.sl[:b.ns]):
        if moved[i]:struct.pack_into('<12f',d,inv+48*k,*np.linalg.inv(W[i])[:3].ravel())
    for n in new:
        A_,nv,_=S[n];f,o,st=A_['_p0'];P=new[n];P0=orig[n];v=np.flatnonzero(np.abs(P-P0).max(1)>1e-6)
        if not len(v):continue
        t='<f4' if f==0x518 else '<f2';assert f in(0x518,0x515),hex(f)
        for i in v:struct.pack_into('<3'+t[1:].replace('f4','f').replace('f2','e'),d,o+st*int(i),*P[i])
        for v,J in jac.get(n,[]):
            for at,cov in(('_n0',True),('_t0',False)):
                if at not in A_:continue
                q=np.ascontiguousarray(raw(bytes(d),A_[at],nv,4))[v];x,w=unpack(q);M=np.linalg.inv(J).transpose(0,2,1) if cov else J;x=np.einsum('nij,nj->ni',M,x);x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9;q=pack(x,w).view('u1').reshape(-1,4);_,o_,st_=A_[at]
                for i,y in zip(v,q):d[o_+st_*int(i):o_+st_*int(i)+4]=y.tobytes()
    out=out or '/tmp/%s.cape.%d.zst'%(m,os.getpid());open(out,'wb').write(zstandard.ZstdCompressor(level=1).compress(bytes(d)));c=Body(m,out);assert c.bad<b.bad+2e-3,c.bad;return out   # CD_004's own file is 2 cm off at the hip
