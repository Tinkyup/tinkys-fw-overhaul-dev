"""Pattern pieces for the designs: what most riding bottoms need, each drawn from the outfit's own fabrics and motifs. A recipe (designs/CD_xxx.py) chooses, places and adds what only that outfit has.

A(g) holds the garment. Painting on trousers: coordinates (direction round the leg, height); on panels: (metres across, height). Every deco is a function of the canvas, made by one of the methods below:
  pants(style, fabric, top, hem, decos)      the breeches; styles in STYLE
  flap(name, shape, at, fabric, ...)         tassets, aprons, hip panels with border lines, emblem and fringe
  knee(kind, fabric, ...), shin(...), cuff(...)   guards, greaves or wraps, bands round the leg
  shoes(donor, ids, dye)                     footwear of the game's own, repainted, for who goes barefoot"""
from kit import *
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
# donor, piece, how far down it reaches
STYLE={'M':dict(tight=('CD_005x',0,0.),regular=('CD_017y',0,.30),straight=('CD_030y',0,.23),gather=('CD_394a',1,.50),baggy=('CD_088y',0,.41),long=('CD_143',1,.16),wide=('CD_124',0,0.),short=('CD_108',1,.60)),'F':dict(tight=('CD_034',3,.22),regular=('CD_017y',0,.29),straight=('CD_030y',0,.23),gather=('CD_394a',1,.50),baggy=('CD_049y',1,.41))}
EASE=dict(tight=.010,regular=.018,straight=.022,gather=.030,baggy=.046,long=.040,wide=.05,short=.03)
LEFT={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45}
def dark(f,k=.40):return tuple(np.clip(np.array(f.col)*k+[4,2,6],0,255))
def DSH(m):n=[k for k in edit(m).sh if 'hadow' not in k and ('_Dress__Mat_Dress' in k or k==m+'__Mat_Dress')];return n[0]
def lum(a):return a[...,0]*.30+a[...,1]*.59+a[...,2]*.11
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
    def clear(s,y=.80,low=.64,keep=(),sh=None,far=.15):
        """the long skirt and all that hangs on it goes: pieces that reach below the height y, but not boots and greaves (those end below low and lie on the leg)"""
        sh=sh or s.D;P=s.e.sh[sh]['P0'];pc=s.pc(sh);ids=[]
        for i in range(pc.max()+1):
            k=pc==i
            if i in keep or not k.any() or P[k,1].min()>=y:continue
            p=P[k];ax=[np.interp(p[:,1],s.g.J[:,1],s.g.J[:,j]) for j in(0,2)];r=np.hypot(np.abs(p[:,0])-ax[0],p[:,2]-ax[1])
            if p[:,1].max()>low or np.median(r)>far:ids.append(i)
        s.drop(ids,sh);return ids
    def trim(s,ids,y,front=False,sh=None,back=True):
        """as crop, but only the half behind the body, or before it"""
        sh=sh or s.D;q=s.e.sh[sh];P=q['P'];k=np.isin(s.pc(sh),ids)&(P[:,1]<y)&((P[:,2]>0) if front else (P[:,2]<0));s.e.cover(sh,np.flatnonzero(k));v=np.flatnonzero(k&(q['drop']!=9));q['P'][v,1]=y;q['done'][v]=True;s.g._bg=None
    def find(s,lo,hi,z=None,sh=None):
        """the pieces that lie between two heights; z: 1 before the body, -1 behind it"""
        q=s.e.sh[sh or s.D];pc=s.pc(sh);P=q['P0'];return [i for i in range(pc.max()+1) if P[pc==i,1].min()>=lo and P[pc==i,1].max()<=hi and (z is None or P[pc==i,2].mean()*z>0)]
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
    LEGS={'F1':'CD_031','F2':'CD_090y','F3':'CD_142','CD_113w':'CD_114','CD_022x':'CD_022x'}   # outfits whose bare body has whole legs, by body type (113w has a mesh of its own, which it shares with 114)
    def thighs(s,top=.93):
        """bare legs up to the hip in the body's own shape and skin: an outfit with a long skirt has them only as far as they were seen. The skin of the same body type from another outfit (one mesh for all, the same places on the skin's picture) fills what is missing; where both have a point, this outfit's own counts"""
        e=s.e;n=next(k for k in e.sh if 'Mat_Body' in k and 'hadow' not in k);q=e.sh[n];kind=s.g.kind;o=edit(s.LEGS.get(s.g.m) or s.LEGS[kind]);on=next(k for k in o.sh if 'Mat_Body' in k and 'hadow' not in k);w=o.sh[on];f=o.faces(on,0);P=w['P0'];c=P[f].mean(1);hand=o.on(on,'Arm|Hand|Finger|Wrist|Thumb|Elbow');f=f[(c[:,1]<top)&(np.abs(c[:,0])<.3)&(hand[f].max(1)<.1)]
        have=np.unique(e.faces(n,0));leg=(q['P0'][have,1]<1.05)&(e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')[have]<.1);have=have[leg]
        if getattr(s,'newleg',False):e.cover(n,have);have=have[:0]   # an outfit whose own lower leg has another mesh: the whole leg comes from the body type, no seam at the knee
        key=lambda uv,P_:np.c_[uv*400,np.sign(P_[:,0])*(np.abs(P_[:,0])>.004)*30]
        same=np.zeros(len(P),bool);near=np.zeros(len(P),int)
        if len(have):
            u=np.unique(f);dd,j=cKDTree(key(q['uv'][have],q['P0'][have])).query(key(w['uv'][u],P[u]));ok=dd<.8;same[u]=ok;near[u]=have[j]
            tri={tuple(sorted(t)) for t in np.unique(np.c_[q['P0'].round(4)],axis=0,return_inverse=True)[1].ravel()[e.faces(n,0)]};lab=np.unique(q['P0'].round(4),axis=0,return_inverse=True)[1].ravel();done=same[f].all(1)&np.array([tuple(sorted(lab[near[t]])) in tri for t in f]);f=f[~done]
        # what the outfit's own shoes, stockings and boots cover stays away: only from the lowest height on at which this outfit shows a whole ring of skin, or from the top of its stockings
        lo=s.legfrom if hasattr(s,'legfrom') else (np.percentile(q['P0'][have,1],99) if len(have) and q['P0'][have,1].max()<.75 else .60 if not len(have) else 0.)
        f=f[P[f][:,:,1].max(1)>lo-.05]
        G=s.wrapped(P[np.unique(f)]);c=P[f].mean(1);y=np.clip((c[:,1]*100).astype(int),0,129);f=f[~G[(c[:,0]>0).astype(int),y]]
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
                t='Jnt_C_Hip' if not b[4] in 'LR' or 'Hip' in b else 'Jnt_%s_%s'%(b[4],'Leg1' if 'Leg1' in b else 'Leg2');W[t]=W.get(t,np.zeros(len(u)))+W.pop(b)
        p=Part('thigh',[dict(P=X_,N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),uv=w['uv'][u],F=F,W=W)]*4);p.home=n;p.src=(o,on,u);p.shade=True;s.g.parts.append(p);s.g._bg=None;return p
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
                if leg[m].mean()<.6 or P[m,1].min()>.85:continue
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
        s.g.late=[];s.thighs(hem+.05)
        for sh in s.e.sh:   # the dark that fills a long skirt from inside
            if 'Gradation' in sh:s.e.cover(sh,np.arange(len(s.e.sh[sh]['P'])))
        p=s.pants('tight',f,top=top,hem=hem,res=res,decos=list(decos),bare=(hem+.006,top-.075),**{'least':.003,'most':.009,**k});return p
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
        sh=sh or s.D;q=s.e.sh[sh];f=s.e.faces(sh,0);s.p=None;f=f[np.isin(s.pc(sh)[f[:,0]],ids)];u,k=np.unique(f,return_inverse=True);s.L=dict(P=q['P'][u],F=k.reshape(-1,3));s.style=style;s.g._grid(s.L)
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
    def skirt(s,f,H,front=.05,back=.15,top=1.0,decos=(),name='skirt',wf=32.,wb=48.,over=(),oversh=None,gap=.004,**k):
        """a new short skirt over trousers or shorts: H its length at the side; before the saddle horn it is shorter by front, behind, on the saddle, by back"""
        t=top-(0 if s.g.sex=='M' else .03);hem=lambda a:H+front*np.exp(-(a/wf)**2)+back*np.exp(-((180-a)/wb)**2)
        def draw(c):
            for q in decos:q(c)
        if over:s.over(over,oversh)
        s.g._bg=None;p=s.g.skirt(name,t,hem if not callable(H) else H,draw,f,**k);s.tone(p);s.g._bg=None
        if over:s.g.inside(p,oversh or s.D,list(over),gap=gap,wide=2,deep=.03)
        return p
    def loose(s,i,keep,sh=None):
        """of a piece made of separate bits (a row of flaps) only those stay whose middle keep(direction -180..180 with the left side positive, height) wants"""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        sh=sh or s.D;q=s.e.sh[sh];pc=s.pc(sh);f=s.e.faces(sh,0);f=f[pc[f[:,0]]==i];P=q['P'];n=len(P);ix=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();G=ix[f];l=connected_components(coo_matrix((np.ones(2*len(G)),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(ix.max()+1,)*2),False)[1][ix];gone=[]
        for c in np.unique(l[f]):
            v=np.flatnonzero((l==c)&(pc==i));m=P[v].mean(0)
            if not keep(np.degrees(np.arctan2(m[0],m[2])),m[1]):gone+=list(v)
        s.e.cover(sh,np.array(gone,int));return len(np.unique(l[f])),len(gone)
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
