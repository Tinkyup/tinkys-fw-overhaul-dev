"""python3 build.py CD_003 OUTFOLDER : makes the designed riding version (designs/CD_003.py)"""
import sys,importlib,time
from write import *
from scipy.ndimage import gaussian_filter,map_coordinates
import os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'designs'))
def legs(g,y,own=None):
    """how far the legs with all that is worn on them reach from the middle of the body, by height and direction (steps of 5 degrees)"""
    u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];X=[p.L[0]['P'][p.L[0]['F']] for p in g.parts if p.name in('thigh','trousers')]
    for n,q in g.e.sh.items():
        if 'Mat_Body' in n and 'hadow' not in n:f=g.e.faces(n,0);f=f[(g.e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)[f].all(1)];X.append(q['P'][f])
        elif 'hadow' not in n and own is not None and n in own:   # the outfit's own trousers and what sits on the thigh
            f=g.e.faces(n,0);w=(g.e.on(n,'Leg|Knee')>.5)&(own[n]<.1);X.append(q['P'][f[w[f].all(1)]])
    X=np.einsum('ij,fjk->fik',u,np.concatenate(X)).reshape(-1,3);R=np.zeros((len(y),72));k=(X[:,1]>y[0]-.005)&(X[:,1]<y[-1]);X=X[k];np.maximum.at(R,(np.round((X[:,1]-y[0])/(y[1]-y[0])).astype(int).clip(0,len(y)-1),np.round(np.degrees(np.arctan2(X[:,0],X[:,2]))/5).astype(int)%72),np.hypot(X[:,0],X[:,2]))
    for i in range(1,len(y)):   # above its edge the last row
        if R[i].max()<.05:R[i]=R[i-1]
    return R
def close(g,n,v,P,T,keep,gap=.012,own=None):
    """the skirt nearer to the thighs: what stands off them would stand up in the air as soon as the thigh is raised. Of the distance to the shorts (or trousers) the share keep stays, more behind; beads and plates move as a whole"""
    A=np.arange(0,360,5.);y=np.arange(.50,1.16,.01);R=legs(g,y,own);b=np.stack([np.sin(np.radians(A)),np.cos(np.radians(A))],1)
    from shapely.geometry import Polygon
    for j in range(len(y)):   # drawn straight from thigh to thigh
        q=np.array(Polygon(b*np.maximum(R[j],1e-3)[:,None]).convex_hull.exterior.coords);m=q[1:]-q[:-1];m=np.stack([m[:,1],-m[:,0]],1);c=(m*q[:-1]).sum(1);m,c=m*np.sign(c)[:,None],np.abs(c);x=b@m.T;R[j]=np.maximum(R[j],np.min(np.where(x>1e-9,c/np.maximum(x,1e-9),9.),1))
    R=gaussian_filter(R,(1.5,1.),mode=('nearest','wrap'));R=np.pad(R,((0,0),(0,1)),mode='wrap')
    g.leg=np.array([np.interp(h,y,R[:,j]) for h in .6+.01*np.arange(81) for j in range(72)]).reshape(81,72);g._cl=None   # kit.cloth: the skirt moves like the very place of the leg under it
    def f(X):
        a=np.degrees(np.arctan2(X[:,0],X[:,2]));r=np.hypot(X[:,0],X[:,2]);u=map_coordinates(R,[np.clip((X[:,1]-.5)/.01,0,65),(a%360)/5],order=1)+gap;d=np.clip((np.abs(a)-80)/60,0,1);k=keep+(max(.65,keep)-keep)*d;h=np.clip((T+.02-X[:,1])/.10,0,1);h=h*h*(3-2*h)
        return (r+(u+(r-u)*np.where(r>u,k,.2)-r)*h)/np.maximum(r,1e-6)
    pc=g.e.pieces(n)[v];t=f(P);o=P.copy();o[:,[0,2]]*=t[:,None]
    for i in np.unique(pc):
        m=pc==i
        if np.ptp(P[m],axis=0).max()<.09:c=P[m].mean(0);z=f(c[None])[0];o[m]=P[m]+[c[0]*(z-1),0,c[2]*(z-1)]
    return o
def lap(g):
    """a short skirt lies on the thighs like the skirts of the game's own riders: for the share lap it moves with hip and thighs as cloth drawn over them would (kit.cloth), only the rest swings on its cloth joints.
    On the joints alone, a hand of cloth was thrown into shards on the lap and jittered in game (owner, 2026-12-27: "skirt is glitching")"""
    import os
    from capelist import CAPES
    from ridingcape import skirtpieces,SOFT
    from rideredit import MATRICES,matrices
    for s in CAPES.get(g.m,()):
        L=float(os.environ.get('LAP',s.get('lap',0))) if s.get('skirt') else 0
        if not L:continue
        S=skirtpieces(g.m,matrices(g.m) if g.m in MATRICES else None,s);own={n:np.r_[S.get(n,np.zeros(len(edit(g.m).sh[n]['P0'])) if n in edit(g.m).sh else np.zeros(0)),np.zeros(9**7)][:len(q['P'])] for n,q in g.e.sh.items() if 'hadow' not in n}
        for n,k in S.items():
            q=g.e.sh.get(n)
            if q is None:continue
            nv=min(len(k),len(q['P']));T=s.get('T',.94);P=q['P'][:nv];nm=np.array([str(x) for x in q['bone']]);cl=(q['W'][:nv]*np.array([bool(SOFT.search(x)) for x in nm])[q['I'][:nv]]).sum(1);a=np.clip((T+.04-P[:,1])/.10,0,1);w=L*k[:nv]*(cl>.05)*np.where(P[:,1]>T+.04,0,1)
            v=np.flatnonzero(w>.02)
            if not len(v):continue
            q['P'][v]+=(close(g,n,v,P[v],T,s.get('snug',.35),s.get('gap',.012),own)-P[v])*(w[v]/L)[:,None];q['done'][v]=True;P=q['P'][:nv]
            W={b:x*w[v] for b,x in g.cloth(P[v]).items()}
            for c in range(q['W'].shape[1]):
                for b in np.unique(q['I'][v,c]):
                    z=q['I'][v,c]==b;W[nm[b]]=W.get(nm[b],np.zeros(len(v)))+np.where(z,q['W'][v,c]*(1-w[v]),0)
            g.hang(n,v,W)
def hidden(g,rim=.035,far=.09,poke=None,deep=.115,thin=.016):
    """shorts, trousers and thighs that lie wholly under the skirt are left out, as in the game's own models: nothing of them can come through it in any pose. Nearer than rim to where the skirt ends (hem, slits) they stay as they are; from there to deep they stay too, but draw in by up to thin, so the leg is closed when the cloth lifts"""
    from capelist import CAPES
    from ridingcape import skirtpieces
    from rideredit import MATRICES,matrices
    from write import cKDTree
    poke=poke or max([s.get('poke',.035) for s in CAPES.get(g.m,())] or [.035]);w=[s['thin'] for s in CAPES.get(g.m,()) if 'thin' in s]
    if w:thin,rim,deep=w[0]   # an outfit whose thighs still come through draws them in more, sooner
    X=[];N=[];u=np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)/6.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)]
    for s in CAPES.get(g.m,()):
        if not s.get('skirt') or not (s.get('lap') or s.get('hide')) or s.get('fan'):continue
        for n,k in skirtpieces(g.m,matrices(g.m) if g.m in MATRICES else None,s).items():
            q=g.e.sh.get(n)
            if q is None or 'hadow' in n:continue
            f=g.e.faces(n,0);f=f[(f<len(k)).all(1)];f=f[(k[f]>.5).all(1)&(q['drop'][f]!=9).all(1)]
            if not len(f):continue
            P=q['P'][f];m=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(m,axis=1);ok=l>1e-9;X.append(np.einsum('ij,fjk->fik',u,P[ok]).reshape(-1,3));N.append(np.repeat(m[ok]/l[ok][:,None],len(u),0))
    for p in g.parts:   # a new skirt covers like an old one
        if p.name.startswith('skirt') and getattr(p,'cover',True):
            q=p.L[0];f=q['F'];P=q['P'][f];m=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(m,axis=1);c=P.mean(1);ok=(l>1e-9)&((m*c*[1,0,1]).sum(1)>0);X.append(np.einsum('ij,fjk->fik',u,P[ok]).reshape(-1,3));N.append(np.repeat(m[ok]/l[ok][:,None],len(u),0))
    if not X:return
    X=np.concatenate(X);N=np.concatenate(N);T=cKDTree(X)
    def under(P,F):
        m=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);V=np.zeros_like(P)
        for c in range(3):np.add.at(V,F[:,c],m)
        V/=np.linalg.norm(V,axis=1,keepdims=True)+1e-12;cov=np.zeros(len(P),bool);out=np.zeros(len(P))
        for i in range(len(P)):
            j=T.query_ball_point(P[i]+V[i]*far/2,far/2+poke+.012)
            if not j:continue
            d=X[j]-P[i];h=d@V[i];r=np.linalg.norm(d-h[:,None]*V[i],axis=1);ok=(r<.014)&(h>-poke)&(h<far)&(N[j]@V[i]>.25);cov[i]=ok.any()
            if cov[i]:out[i]=min(max(.008-h[ok].min(),0),.035)
        o=np.flatnonzero(~cov);d=cKDTree(P[o]).query(P)[0] if len(o) else np.full(len(P),9.);d[~cov]=0
        t=np.clip((d-rim)/(deep-rim),0,1);   # drawn in from deep on, left out only far in: from low in front one looks up under a hem on a flying mount
        return d>.21,-V*np.maximum(thin*t*t*(3-2*t),out*np.clip(d/rim,0,1))[:,None]   # what stands out of the cloth goes back under it
    for p in g.parts:
        if p.name not in('trousers','thigh'):continue
        for L in p.L:
            hid,mv=under(L['P'],L['F'])
            if L['P'][:,1].min()>.70:k=L['P'][:,1]<L['P'][:,1].min()+.045;hid&=~k   # the hem of shorts stays whole: it shows as soon as the thigh is raised
            y=L['P'][:,1];t=np.zeros(len(y)) if p.name=='thigh' else np.clip((y-y.min()-.08)/.05,0,1) if y.min()>.56 else np.ones(len(y))
            L['F']=L['F'][~hid[L['F']].all(1)];L['P']=L['P']+mv*t[:,None]   # bare thighs keep their shape, and so does the end of shorts: drawn in, both looked like a dent beside the skirt
        print('  hidden',p.name,int(hid.sum()),'of',len(hid))
    for s in CAPES.get(g.m,()):   # the outfit's own shorts, trousers or thigh plates (own: [(shape, piece)])
        for w,i in s.get('own',()):
            n=g.e.named(w)[0];q=g.e.sh[n];v=g.e.pieces(n)==i;f=g.e.faces(n,0);f=f[v[f].all(1)&(q['drop'][f]!=9).all(1)];u,ix=np.unique(f,return_inverse=True);f=ix.reshape(-1,3);P=np.asarray(q['P'][u],float)
            t,k=np.unique(P.round(4),axis=0,return_inverse=True);hid,mv=under(t,k.ravel()[f]);hid=hid[k.ravel()];q['P'][u]+=mv[k.ravel()];g.e.cover(n,u[hid]);print('  hidden own',i,int(hid.sum()),'of',len(u))
def _tight(g,n,q,v):
    """which of the points v fit the leg like a stocking: on the leg's joints alone, at most 12 mm above the skin"""
    from kit import skin
    P=np.asarray(q['P'],float)[v];sd,r,a=g.polar(P);return (g.e.on(n,'Hip|Leg|Knee|Spine1?$')[v]>.97)&(r<skin(g.kind,P[:,1],a)+.012)&(P[:,1]<.93)
def _over(g):
    """trousers and shorts lie outside the real skin round their hem: where the leg of the model is fuller than the table of its body type the cloth was inside it"""
    from scipy.ndimage import gaussian_filter,maximum_filter
    S=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Grad' in n or not len(q['P']):continue
        F=g.e.faces(n,0);ok=(q['drop']!=9)&(q['P'][:,1]>.3)&(q['P'][:,1]<1.02)&(np.abs(q['P'][:,0])<.3)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)
        if 'Mat_Body' not in n:v=np.flatnonzero(ok);k=np.zeros(len(ok),bool);k[v[_tight(g,n,q,v)]]=True;ok=k
        F=F[ok[F].all(1)]
        if len(F):S.append(_dense(np.asarray(q['P'],float),F)[0])
    for p in g.parts:
        if p.name=='thigh':S.append(_dense(np.asarray(p.L[0]['P'],float),p.L[0]['F'])[0])
    if not S:return
    S=np.concatenate(S)
    for p in g.parts:
        if p.name!='trousers':continue
        h=p.L[0]['P'][:,1].min();ny=26;dy=.007;y0=h-.014;K=S[(S[:,1]>y0)&(S[:,1]<y0+ny*dy)];sd,r,a=g.polar(K);hh=[]
        if h<.70 or len(K)<50:continue   # long trousers end in boots and greaves, lifted they came through these
        G=np.zeros((2,ny,72));np.maximum.at(G,((sd>0).astype(int),np.clip(((K[:,1]-y0)/dy).astype(int),0,ny-1),(a/5).astype(int)%72),r)
        P=np.asarray(p.L[0]['P'],float);T=_dense(P,p.L[0]['F'])[0];T=T[(T[:,1]>y0)&(T[:,1]<y0+ny*dy)];st,rt,at=g.polar(T);U=np.full((2,ny,72),9.);np.minimum.at(U,((st>0).astype(int),np.clip(((T[:,1]-y0)/dy).astype(int),0,ny-1),(at/5).astype(int)%72),rt)
        U[:,:3]=np.where(U[:,:3]>8,U[:,3:4],U[:,:3]);ok=(G>0)&(U<8);D=np.where(ok,G+.0035-U,0);up=np.clip(D,0,.028)
        up=np.stack([gaussian_filter(maximum_filter(d,size=(5,5),mode=('nearest','wrap')),(1.3,1.6),mode=('nearest','wrap')) for d in up])
        wt=np.stack([gaussian_filter(o.astype(float),(1.,1.2),mode=('nearest','wrap')) for o in ok]);fit=np.stack([gaussian_filter(np.where(o,np.clip(d,-.025,.028),0),(1.,1.2),mode=('nearest','wrap')) for d,o in zip(D,ok)])/np.maximum(wt,.05)   # at the very hem the cloth lies on the skin all round, neither in it nor standing off
        z=np.clip((.050-(np.arange(ny)*dy-.014))/.030,0,1)[None,:,None]*(h>.70);D=np.where(wt>.05,up*(1-z)+fit*z,up);D=np.stack([gaussian_filter(d,(.8,.6),mode=('nearest','wrap')) for d in D])
        if np.abs(D).max()<.0005:continue
        print('  hem %.2f laid on the skin: %.0f to %.0f mm'%(h,1000*D.min(),1000*D.max()))
        for L in {id(l):l for l in p.L}.values():
            P=np.asarray(L['P'],float);sd,r,a=g.polar(P);y=np.clip((P[:,1]-y0)/dy-.5,0,ny-1.001);i=y.astype(int);t=y-i;b=a/5-.5;j=np.floor(b).astype(int);u=b-j;s_=(sd>0).astype(int);d=(D[s_,i,j%72]*(1-u)+D[s_,i,(j+1)%72]*u)*(1-t)+(D[s_,i+1,j%72]*(1-u)+D[s_,i+1,(j+1)%72]*u)*t;d*=np.clip((h+.165-P[:,1])/.06,0,1)*np.clip(P[:,0]*sd/.012,0,1)
            cx,cz=g.axis(P[:,1]);k=1+d/np.maximum(r,.02);P[:,0]=sd*(cx+(P[:,0]*sd-cx)*k);P[:,2]=cz+(P[:,2]-cz)*k;L['P']=P
def hems(g):
    """trousers that end on bare skin move at their hem exactly like the skin there, and change over 7 cm to the way trousers bend: hem and skin parted in the raised thigh"""
    from scipy.spatial import cKDTree
    X=[];W=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Grad' in n or not len(q['P']):continue
        v=np.unique(g.e.faces(n,0));v=v[(q['drop'][v]!=9)&(q['P'][v,1]>.3)&(q['P'][v,1]<1.)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')[v]<.1)];nm=[str(x) for x in q['bone']]
        if 'Mat_Body' not in n:v=v[_tight(g,n,q,v)]   # stockings: they fit the leg like skin
        if not len(v):continue
        X.append(q['P'][v]);W+=[{b:w for b,w in _sum(nm,q['I'][i],q['W'][i])} for i in v]
    for p in g.parts:
        if p.name=='thigh':
            L=p.L[0];X.append(L['P']);W+=[{b:float(np.broadcast_to(w,(len(L['P']),))[i]) for b,w in L['W'].items() if np.broadcast_to(w,(len(L['P']),))[i]>0} for i in range(len(L['P']))]
    if not W:return
    _over(g)
    X=np.concatenate(X)
    if not len(X):return
    T=cKDTree(X);names=sorted({b for w in W for b in w});M=np.zeros((len(W),len(names)));ix={b:i for i,b in enumerate(names)}
    for i,w in enumerate(W):
        for b,x in w.items():M[i,ix[b]]=x
    for p in g.parts:
        if p.name!='trousers':continue
        for L in {id(l):l for l in p.L}.values():
            P=np.asarray(L['P'],float);h=P[:,1].min();ring=P[:,1]<h+.004;d,_=T.query(P[ring])
            if h<.30 or np.median(d)>.02:continue   # over a boot or stocking
            t=np.clip((h+.10-P[:,1])/.07,0,1);t=t*t*(3-2*t);v=np.flatnonzero(t>0);d,j=T.query(P[v],6);k=1/(d+.002)**2;k/=k.sum(1,keepdims=True);S=(M[j]*k[:,:,None]).sum(1);S/=S.sum(1,keepdims=True)
            w={b:np.array(np.broadcast_to(x,(len(P),)),float) for b,x in (g.weights(P) if L['W'] is None else L['W']).items()}
            for b in w:w[b][v]*=1-t[v]
            for i,b in enumerate(names):w.setdefault(b,np.zeros(len(P)))[v]+=S[:,i]*t[v]
            L['W']={b:x for b,x in w.items() if x.max()>1e-4}
            if p.L[0] is L:
                print('  hem moves with the skin at %.2f'%h)
                for n,q in [(n,q) for n,q in g.e.sh.items() if 'hadow' not in n and 'Grad' not in n and len(q['P'])]+[(None,l) for r in g.parts if r.name=='thigh' for l in {id(x):x for x in r.L}.values()]:   # the skin under the cloth lies a little deeper: it never comes through
                    Q=np.asarray(q['P'],float);ok=(Q[:,1]>h+.004)&(Q[:,1]<1.)&(np.abs(Q[:,0])<.3)
                    if n:ok&=(q['drop']!=9)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)
                    v=np.flatnonzero(ok)
                    if n and 'Mat_Body' not in n and len(v):v=v[_tight(g,n,q,v)]
                    if n and 'Mat_Body' not in n and len(v):   # what a stocking has further up under the cloth goes: it bends another way there
                        up=v[(Q[v,1]>h+.030)&(Q[v,1]<h+.16)];g.e.cover(n,up);v=v[Q[v,1]<=h+.030]
                    if n is None and h>.70:   # the thigh ends straight just above the hem
                        F_=q['F'][Q[q['F'],1].min(1)<h+.022];q['F']=F_;W_={b:np.array(np.broadcast_to(x,(len(Q),)),float) for b,x in q['W'].items()}
                        up,R=_level(Q,F_,h+.026)
                        if len(up):
                            Q[up]=R@Q
                            O_,S_=_near(P,L['W'],Q[up])
                            for b_ in set(W_)|set(O_):W_.setdefault(b_,np.zeros(len(Q)))[up]=S_.get(b_,0.)
                            q['P']=Q;q['W']=W_
                    if n and 'Mat_Body' in n and h>.70 and len(v):   # shorts: the skin further up under them goes altogether, a muscular thigh came through in the raised lap
                        d=cKDTree(P[np.unique(L['F'])]).query(Q[v])[0];g.e.cover(n,v[(d<.05)&(Q[v,1]>h+.026)])
                        up,R=_level(Q,g.e.faces(n,0),h+.026);near=np.isin(up,v[d<.06]);up,R=up[near],R[near]   # and the long faces that cross the hem end straight just above it
                        if len(up):
                            Q[up]=R@Q;q['P']=Q;O_,S_=_near(P,L['W'],Q[up]);g.e.weigh(n,up,{b_:x for b_,x in S_.items() if b_ in g.e.pal})
                    if not len(v):continue
                    sd,r,a=g.polar(Q[v]);i=np.clip((Q[v,1]-h-.004)/.02,0,1)*.007 if h<.70 else np.clip((Q[v,1]-h-.003)/.012,0,1)*.004;
                    if h<.70 and (n is None or 'Mat_Body' not in n):   # a stocking may be thicker than the skin: under the cloth all the same
                        z_=g.grid[0][np.clip(np.round((Q[v,1]-g.grid[1])/g.grid[2]).astype(int),0,129),np.round(a/5).astype(int)%72];i=np.maximum(i,np.where(z_>.02,np.clip(r-z_+.004,0,.02),0)*np.clip((Q[v,1]-h-.004)/.01,0,1))
                    cx,cz=g.axis(Q[v,1]);k=1-i/np.maximum(r,.02);x=(Q[v,0]*sd-cx)*k+cx;Q[v,0]=sd*x;Q[v,2]=cz+(Q[v,2]-cz)*k;q['P']=Q
                    if n:q['done'][v]=True
def _level(P,F,y):
    """vertices above height y on faces that cross it, and the rows that carry each to where its edges meet that height"""
    E=np.unique(np.concatenate([F[:,[0,1]],F[:,[1,0]],F[:,[1,2]],F[:,[2,1]],F[:,[2,0]],F[:,[0,2]]]),axis=0) if len(F) else np.zeros((0,2),int);E=E[(P[E[:,0],1]>y)&(P[E[:,1],1]<y)];up,i=np.unique(E[:,0],return_inverse=True);R=np.zeros((len(up),len(P)))
    if len(up):t=(y-P[E[:,1],1])/(P[E[:,0],1]-P[E[:,1],1]);np.add.at(R,(i,E[:,0]),t);np.add.at(R,(i,E[:,1]),1-t);R/=R.sum(1,keepdims=True)
    return up,R
def _near(P,W,X):
    """how the cloth P,W moves at the points X: they then move with it"""
    from scipy.spatial import cKDTree
    d,j=cKDTree(P).query(X,4);k=1/(d+.002)**2;k/=k.sum(1,keepdims=True);S={b:(np.broadcast_to(x,(len(P),))[j]*k).sum(1) for b,x in W.items()};S={b:x for b,x in S.items() if x.max()>1e-4};return list(S),S
def _dense(P,F,W=None,step=.006):
    """points spread over faces (and their weights), close enough that the nearest one stands for the surface"""
    T=P[F];l=max(np.percentile(np.linalg.norm(T[:,0]-T[:,1],axis=1),90),1e-4);n=int(np.clip(np.ceil(l/step),1,6));u=np.stack(np.meshgrid(*[np.arange(n+1)]*2),-1).reshape(-1,2)/n;u=u[u.sum(1)<=1+1e-9];u=np.c_[u,1-u.sum(1)]
    X=np.einsum('ij,fjk->fik',u,T).reshape(-1,3);m=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-12);return X,np.repeat(m,len(u),0),None if W is None else np.einsum('ij,fjk->fik',u,W[F]).reshape(len(X),-1)
def _cols(q,names):
    """weights of a mesh of the game as one column per joint"""
    M=np.zeros((len(q['P']),len(names)));ix={b:i for i,b in enumerate(names)};c=np.array([ix[str(b)] for b in q['bone']])
    for k in range(q['W'].shape[1]):np.add.at(M,(np.arange(len(M)),c[q['I'][:,k]]),q['W'][:,k])
    return M
def _solid(g,LIFT,names):
    """pouches, bags, buckles and other solid things keep their shape: what sits on them (clasps, studs) and they move as one, on one mix of joints"""
    from scipy.spatial import cKDTree
    hard={(g.e.named(s_)[0],i) for s_,i in getattr(g,'hard',[])}   # discs and plates the design names
    for n in dict.fromkeys(x[0] for x in LIFT):
        q=g.e.sh[n];pc=g.e.pieces(n);O=np.asarray(q['P0'],float);P=np.asarray(q['P'],float);v=np.concatenate([x[1] for x in LIFT if x[0]==n]);hit=np.unique(pc[v]);ok=q['drop']!=9;use=np.zeros(len(P),bool);use[np.unique(g.e.faces(n,0))]=True;ok&=use;B_={};solid=[]
        for i in np.unique(pc[ok]):
            k=ok&(pc==i);p=O[k];B_[i]=(k,p.min(0),p.max(0))
            if i not in hit or k.sum()<24:continue
            c=p.mean(0)*[1,0,1];c/=max(np.linalg.norm(c),1e-6);t=np.cross(c,[0,1,0]);x=p-p.mean(0);thick,wide,high=(np.ptp(np.percentile(x@u,[4,96])) for u in(c,t,np.array([0,1.,0])))
            if (n,i) in hard or thick>.026 and wide<.17 and high<.20 and thick>.28*max(wide,high) and wide>.02:solid.append(i)
        solid=[i for i in solid if (n,i) not in set(getattr(g,'cloth_',[]))];M=None
        while solid:
            grp=[solid.pop(0)];lo,hi=B_[grp[0]][1]-.008,B_[grp[0]][2]+.008
            for i,(k,a,b) in B_.items():
                if i not in grp and (np.minimum(b,hi)-np.maximum(a,lo)>0).all():
                    ins=((O[k]>lo)&(O[k]<hi)).all(1).mean()
                    if ins>.7:grp.append(i);solid=[j for j in solid if j!=i]
            k=np.isin(pc,grp)&(q['drop']!=9)
            if M is None:M=_cols(q,names)
            d=P[k]-O[k];l=np.linalg.norm(d,axis=1);m=d.mean(0);m=m*min(np.percentile(l,85)/max(np.linalg.norm(m),1e-9),3.);P[k]=O[k]+m;W=M[k].mean(0);pal=[i for i in np.argsort(-W)[:4] if W[i]>.02 and names[i] in g.e.pal];w=W[pal]/W[pal].sum();idx=np.flatnonzero(k);g.e.weigh(n,idx,{names[i]:np.full(len(idx),x) for i,x in zip(pal,w)});q['done'][idx]=True;print('  solid',n[-9:],grp[:9],'moved %.0f mm'%(1000*np.linalg.norm(m)))
        q['P']=P
SKIP='Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Head|Neck'
def sew(g):
    """what the outfit wears over a new skirt (sash ends, ornaments, chains) lies on it as if sewn on: the same joints as the cloth under it, never less than 3 mm above it. The skirt's top, under the belt,
    goes with the belt. Layers on joints of their own cut through one another in the raised lap: black steps along every ornament (owner, 2026-12-28)"""
    import re
    from scipy.spatial import cKDTree
    S=[p for p in g.parts if getattr(p,'sk',False)]
    if not S or getattr(g,'nosew',False):return
    names=sorted({str(b) for q in g.e.sh.values() for b in q['bone']}|{b for p in S for l in p.L for b in l['W']});sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));near=lambda d,j,M:(lambda k:(M[j]*(k/k.sum(1,keepdims=True))[:,:,None]).sum(1))(1/(d+.002)**2)
    col=lambda L:np.stack([np.broadcast_to(np.asarray(L['W'].get(b,0.),float),(len(L['P']),)) for b in names],1)
    main=[p for p in S if p.L[0]['P'][:,1].max()>.9]
    # the top goes with what holds it
    hold=np.array([bool(re.search('Hip$|Spine',b)) for b in names]);X=[];N=[];W=[];nosew=set(getattr(g,'loose',[]))
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Grad' in n or not len(q['P']):continue
        f=g.e.faces(n,0);f=f[(q['drop'][f]!=9).all(1)&(q['P'][f][:,:,1]>.80).all(1)&(q['P'][f][:,:,1]<1.2).all(1)]
        if not len(f):continue
        M=_cols(q,names);h=M[:,hold].sum(1);f=f[(h[f]>.6).all(1)]
        if not len(f):continue
        M=M*hold;M/=np.maximum(M.sum(1,keepdims=True),1e-9);a,b,c=_dense(q['P'],f,M);X.append(a);N.append(b);W.append(c)
    if X:
        X,N,W=map(np.concatenate,(X,N,W));T=cKDTree(X)
        for p in main:
            for L in {id(l):l for l in p.L}.values():
                P=np.asarray(L['P'],float);v=np.flatnonzero(P[:,1]>P[:,1].max()-.075);d,j=T.query(P[v],4);t=sm((P[v,1]-P[:,1].max()+.075)/.05)*sm((.045-d[:,0])/.02)
                C=col(L);C[v]=C[v]*(1-t[:,None])+near(d,j,W)*t[:,None];L['W']={b:C[:,i] for i,b in enumerate(names) if C[:,i].max()>1e-4}
    # a panel or second skirt that lies over another one never dips into it
    for i,p in enumerate(S):
        for r in S[:i]:
            p,r=S[i],r
            for turn in (0,1):   # which of the two is the outer one
                if turn:p,r=r,p
                A_,NA,_=_dense(np.asarray(r.L[0]['P'],float),r.L[0]['F']);k=(NA*A_*[1,0,1]).sum(1)>.6*np.hypot(A_[:,0],A_[:,2]);K=cKDTree(A_[k]);P=np.asarray(p.L[0]['P'],float);d,j=K.query(P);z=(d<.03)&(P[:,1]<P[:,1].max()-.03);med=np.median(((P-A_[k][j])*NA[k][j]).sum(1)[z]) if z.sum()>=30 else 0
                if med>.001:break
            else:continue
            A_,NA,WA=_dense(np.asarray(r.L[0]['P'],float),r.L[0]['F'],col(r.L[0]));k=(NA*A_*[1,0,1]).sum(1)>.6*np.hypot(A_[:,0],A_[:,2]);A_,NA,WA=A_[k],NA[k],WA[k];K=cKDTree(A_)
            def gap(P):d,j=K.query(P,4);h=((P[:,None]-A_[j])*NA[j]).sum(2).mean(1);return d[:,0],h,NA[j].mean(1)
            for L in {id(l):l for l in p.L}.values():
                P=np.asarray(L['P'],float);d,h,n=gap(P);u=np.where(d<.05,np.clip(.005-h,0,.04),0)
                dd,jj=K.query(P,4);t=sm((.045-dd[:,0])/.02)[:,None];C=col(L)*(1-t)+near(dd,jj,WA)*t;L['W']={b:C[:,i] for i,b in enumerate(names) if C[:,i].max()>1e-4}
                if u.max()<2e-4:continue
                K2=cKDTree(P);dd,jj=K2.query(P,120,distance_upper_bound=.05);w=np.where(np.isfinite(dd),np.exp(-(np.where(np.isfinite(dd),dd,1)/.022)**2),0);jj=np.minimum(jj,len(P)-1);m=np.where(np.isfinite(dd),u[jj],0).max(1);u=np.maximum((m[jj]*w).sum(1)/w.sum(1),u);n=n*[1,0,1]*.25/np.maximum(np.linalg.norm(n*[1,0,1],axis=1,keepdims=True),1e-9)+P*[1,0,1]/np.maximum(np.hypot(P[:,0],P[:,2]),.03)[:,None];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);n=n*u[:,None];_,ix=np.unique(P.round(5)+0.,axis=0,return_inverse=True);ix=ix.ravel();m=np.zeros((ix.max()+1,3));np.add.at(m,ix,n);L['P']=P+(m/np.bincount(ix)[:,None])[ix]   # points in one place stay in one place: the seam behind and between the columns stood open. Outwards rather than along the pleats' normals, which folded the hem in steps
    # what lies on it goes with it
    LIFT=[];ONS=[]
    Z=[(p.L[0],col(p.L[0])) for p in S];Z=[_dense(np.asarray(L['P'],float),L['F'],C) for L,C in Z];X,N,W=(np.concatenate([z[i] for z in Z]) for i in range(3));r=np.stack([X[:,0],0*X[:,0],X[:,2]],1);r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-9);k=(N*r).sum(1)>.6;X,N,W=X[k],N[k],W[k];T=cKDTree(X);gi=np.repeat(np.arange(len(Z)),[len(z[0]) for z in Z])[k];Ts=[(np.flatnonzero(gi==i),cKDTree(X[gi==i])) for i in range(len(Z)) if (gi==i).any()]
    def near4(P):
        """the four nearest points of the skirt that lies outermost there"""
        d,j=T.query(P,4)
        if len(Ts)<2:return d,j
        best=((P-X[j[:,0]])*N[j[:,0]]).sum(1)
        for ix_,t_ in Ts:
            e,k=t_.query(P,4);k=ix_[k];x=P-X[k[:,0]];h=(x*N[k[:,0]]).sum(1);b=(h<best-1e-6)&(np.linalg.norm(x-h[:,None]*N[k[:,0]],axis=1)<.012)&(np.abs(h)<.08);best=np.where(b,h,best);d=np.where(b[:,None],e,d);j=np.where(b[:,None],k,j)
        return d,j
    cnt=0;also=[]
    for n,i in getattr(g,'worn',[]):   # stones and studs set into what lies over the skirt, in a shape of their own
        n=g.e.named(n)[0];also.append(g.e.sh[n]['P'][(g.e.pieces(n)==i)&(g.e.sh[n]['drop']!=9)])
    also=cKDTree(np.concatenate(also)) if also and sum(map(len,also)) else None
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Grad' in n or not len(q['P']):continue
        P=np.asarray(q['P'],float);arm=g.e.on(n,SKIP);v=np.flatnonzero((q['drop']!=9)&(arm<.1)&(P[:,1]>X[:,1].min()-.05)&(P[:,1]<X[:,1].max()+.02))
        if not len(v):continue
        pc=g.e.pieces(n);on=np.isin(pc,[i for s_,i in getattr(g,'worn',[]) if g.e.named(s_)[0]==n]);
        if also is not None:
            z=also.query(P)[0];m=np.full(pc.max()+1,9.);np.minimum.at(m,pc[v],z[v]);far=np.zeros(pc.max()+1);np.maximum.at(far,pc[v],z[v]);on|=((m<.006)&(far<.045))[pc]
        # named by the design as lying over the skirt: raised however deep the new cloth has covered them
        if nosew:v=v[~np.isin(pc[v],[i for s_,i in nosew if s_ in n])]
        if not len(v):continue
        d,j=near4(P[v]);x=P[v]-X[j[:,0]];o_=on[v];s_=(x*N[j[:,0]]).sum(1);M=_cols(q,names)[v];leg=M[:,[bool(re.search('Leg|Knee|Foot',b)) for b in names]].sum(1)
        inn=np.zeros(pc.max()+1);al_=np.zeros(pc.max()+1);np.add.at(inn,pc[v],(s_<-.002)&(d[:,0]<.05));np.add.at(al_,pc[v],d[:,0]<.05);o_|=((al_>6)&(inn/np.maximum(al_,1)<.45))[pc[v]]&(leg<.5);on[v]|=o_   # a belt or sash that the skirt cuts in places lies over it as a whole
        t=sm((.040-d[:,0])/.022)*sm((X[:,1].max()-.015-P[v,1])/.05)*(s_>-.012);t=np.where(o_&(s_>=0),np.maximum(t,sm((.09-d[:,0])/.04)*sm((X[:,1].max()+.02-P[v,1])/.03)),t);t=np.where(o_&(s_<0),sm((.10-d[:,0])/.03)*sm((X[:,1].max()+.02-P[v,1])/.03),t);_,ix=np.unique(q['P0'][v].round(5),axis=0,return_inverse=True);ix=ix.ravel();m=np.zeros(ix.max()+1);np.maximum.at(m,ix,t);t=m[ix]
        # a layer that lies inside all along (stockings, trousers) is none of this
        under=np.zeros(pc.max()+1);allp=np.zeros(pc.max()+1);np.add.at(under,pc[v],(s_<-.002)&(d[:,0]<.05));np.add.at(allp,pc[v],d[:,0]<.05);t=np.where(((under/np.maximum(allp,1))[pc[v]]>.6)&~o_,0,t)
        k=t>.01
        out=~k&(d[:,0]<.10)&(s_>.0)   # plates and coat tails farther out: not sewn on, but what is raised under them raises them too
        if out.any():ONS.append(np.zeros(len(P),bool));LIFT.append((n,v[out],P[v[out]],N[j[out]].mean(1)*[1,0,1],np.zeros(out.sum()),np.zeros(out.sum()),pc[v[out]]));q['done'][v[out]]=True
        if not k.any():continue
        v,t,d,j,s_,M=v[k],t[k],d[k],j[k],s_[k],M[k];C=M*(1-t[:,None])+near(d,j,W)*t[:,None];s_=s_-.002*on[v];pal=[i for i,b in enumerate(names) if C[:,i].max()>.004 and b in g.e.pal];C=C[:,pal];C/=np.maximum(C.sum(1,keepdims=True),1e-9)
        nl=np.linalg.norm(P[v]-X[j[:,0]]-s_[:,None]*N[j[:,0]],axis=1);need=np.clip(.003-s_,0,.09)*sm((.022-nl)/.012)*np.where(on[v],np.maximum(t,sm((X[:,1].max()+.012-P[v,1])/.02)*sm((.08-d[:,0])/.03)),t);pos=np.full(len(P),-1);pos[v]=np.arange(len(v));f=g.e.faces(n,0);f=pos[f[(q['drop'][f]!=9).all(1)]];f=f[(f>=0).all(1)]
        if len(f):   # the middle of a large face as well as its corners
            for a_ in ((1/3,1/3,1/3),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
                x=np.einsum('k,fkj->fj',a_,P[v][f]);dd,jj=near4(x);dd,jj=dd[:,0],jj[:,0];h=((x-X[jj])*N[jj]).sum(1);u_=np.clip(.003-h,0,.09)*sm((.022-np.linalg.norm(x-X[jj]-h[:,None]*N[jj],axis=1))/.012)*np.where(dd<.10,np.where(on[v][f].all(1),1,t[f].min(1)),0)
                for c in range(3):np.maximum.at(need,f[:,c],np.where(a_[c]>0,u_,0))
        ONS.append(on.copy());LIFT.append((n,v,P[v],N[j].mean(1)*[1,0,1],need,t,pc[v]));g.e.weigh(n,v,{names[i]:C[:,a] for a,i in enumerate(pal)});q['done'][v]=True;cnt+=len(v)
    if LIFT:   # raised as a gentle hill, ornaments that sit on one another together
        A=np.concatenate([x[2] for x in LIFT]);U=np.concatenate([x[4] for x in LIFT]);B_=np.concatenate([x[3] for x in LIFT]);B_/=np.maximum(np.linalg.norm(B_,axis=1,keepdims=True),1e-9);k=np.flatnonzero(U>2e-4)
        if len(k):
            K=cKDTree(A[k]);H=np.zeros(len(A))
            for i,z in enumerate(K.query_ball_point(A,.05)):
                if z:z=k[z];H[i]=(U[z]*np.exp(-(np.maximum(np.linalg.norm(A[z]-A[i],axis=1)-.008,0)/.02)**2)).max()
            K=cKDTree(A);d,j=K.query(A,24,distance_upper_bound=.03);w=np.where(np.isfinite(d),np.exp(-(np.where(np.isfinite(d),d,1)/.015)**2),0);j=np.minimum(j,len(A)-1);H=np.maximum((H[j]*w).sum(1)/w.sum(1),U);D=(B_[j]*w[:,:,None]).sum(1);D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9);o=0
            G_=np.concatenate([x[6]+1000*i for i,x in enumerate(LIFT)]);E=K.query_pairs(.034,output_type='ndarray');E=E[G_[E[:,0]]!=G_[E[:,1]]]
            if len(E):   # what lay above keeps lying above
                x=A[E[:,1]]-A[E[:,0]];h=(x*D[E[:,0]]).sum(1);lat=np.linalg.norm(x-h[:,None]*D[E[:,0]],axis=1);k=(lat<.018)&(np.abs(h)>.0008);E,h=E[k],h[k];lo,hi=np.where(h>0,E[:,0],E[:,1]),np.where(h>0,E[:,1],E[:,0]);h=np.minimum(np.abs(h),.003)-np.abs(h)
                for _ in range(4):
                    R_=np.zeros(len(A));np.maximum.at(R_,hi,H[lo]+h);R_=np.maximum(H,R_);H=np.maximum((R_[j]*w).sum(1)/w.sum(1),R_)
            # the same between the vertices: large faces sag through what was raised below them
            FF=[];o=0
            for n,v,*_ in LIFT:
                pos=np.full(len(g.e.sh[n]['P']),-1);pos[v]=np.arange(len(v))+o;o+=len(v);f=g.e.faces(n,0);f=pos[f[(g.e.sh[n]['drop'][f]!=9).all(1)]];FF.append(f[(f>=0).all(1)])
            FF=np.concatenate(FF);o=0
            if len(FF):
                T_=A[FF];l=np.linalg.norm(np.stack([T_[:,0]-T_[:,1],T_[:,1]-T_[:,2],T_[:,2]-T_[:,0]],1),axis=2).max(1);fi=[];bc=[]
                for n_ in range(1,9):
                    u=np.stack(np.meshgrid(*[np.arange(n_+1)]*2),-1).reshape(-1,2)/n_;u=u[u.sum(1)<=1+1e-9];u=np.c_[u,1-u.sum(1)] if n_>1 else np.array([[1/3]*3]);z=np.flatnonzero(np.clip(np.ceil(l/.007),1,8)==n_);fi.append(np.repeat(z,len(u)));bc.append(np.tile(u,(len(z),1)))
                fi=np.concatenate(fi);bc=np.concatenate(bc);V_=FF[fi];Gs=G_[V_[:,0]];at=lambda X_:np.einsum('ij,ijk->ik',bc,X_[V_]);Q0=at(A);Dn=at(D);Dn/=np.maximum(np.linalg.norm(Dn,axis=1,keepdims=True),1e-9)
                onA=np.concatenate([on_[v] for (n,v,*_),on_ in zip(LIFT,ONS)]);zz=onA[V_].all(1)
                for _ in range(3):   # and the skirt itself never shows through the middle of a face of what lies over it
                    Q1=at(A+D*H[:,None])[zz];dd,jj=near4(Q1);h=((Q1-X[jj[:,0]])*N[jj[:,0]]).sum(1);u_=np.where((dd[:,0]<.08)&(np.linalg.norm(Q1-X[jj[:,0]]-h[:,None]*N[jj[:,0]],axis=1)<.010)&(Q1[:,1]<X[:,1].max()),np.clip(.0025-h,0,.05),0)
                    if not len(u_) or u_.max()<4e-4:break
                    u=np.zeros(len(H))
                    for c in range(3):np.maximum.at(u,V_[zz][:,c],np.where(bc[zz][:,c]>.05,u_,0))
                    H=np.minimum(H+np.maximum(u,(u[j]*w).sum(1)/w.sum(1)),.045)
                # who lay above whom, piece by piece and place by place
                for _ in range(3):
                    Q1=at(A+D*H[:,None]);K1=cKDTree(Q1);E=K1.query_pairs(.013,output_type='ndarray')
                    if not len(E):break
                    E=E[Gs[E[:,0]]!=Gs[E[:,1]]];E=np.r_[E,E[:,::-1]];x=Q1[E[:,1]]-Q1[E[:,0]];n_=Dn[E[:,0]];h1=(x*n_).sum(1);z=(np.linalg.norm(x-h1[:,None]*n_,axis=1)<.005)&(h1<.0018);E,h1,n_=E[z],h1[z],n_[z]
                    h0=((Q0[E[:,1]]-Q0[E[:,0]])*n_).sum(1);z=h0>.0012;E,h1=E[z],h1[z]
                    if not len(E):break
                    u=np.zeros(len(H))
                    for c in range(3):np.maximum.at(u,V_[E[:,1],c],np.where(bc[E[:,1],c]>.05,.0025-h1,0))
                    H=np.minimum(H+np.maximum(u,(u[j]*w).sum(1)/w.sum(1)),.045)
            o=0
            for n,v,p_,_,_,_,_ in LIFT:g.e.sh[n]['P'][v]=p_+(D*H[:,None])[o:o+len(v)];o+=len(v)
            print('  raised by up to %.0f mm'%(H.max()*1000))
            _solid(g,LIFT,names)
    print('  sewn on:',cnt)
def flaps(g):
    """leather strips and tabs that hang on trousers lie on them: below the belt they go with the thigh, never less than 4 mm above it (g.flaps: [(shape, piece)])"""
    from scipy.spatial import cKDTree
    F=getattr(g,'flaps',[])
    if not F:return
    sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));names=sorted({str(b) for q in g.e.sh.values() for b in q['bone']}|{b for p in g.parts for l in p.L for b in (l['W'] or g.weights(np.asarray(l['P'],float)))})
    col=lambda L:(lambda W_:np.stack([np.broadcast_to(np.asarray(W_.get(b,0.),float),(len(L['P']),)) for b in names],1))(L['W'] or g.weights(np.asarray(L['P'],float)))
    Z=[_dense(np.asarray(p.L[0]['P'],float),p.L[0]['F'],col(p.L[0])) for p in g.parts if not getattr(p,'sk',False) and p.L[0]['P'][:,1].max()>.80];X,N,W=(np.concatenate([z[i] for z in Z]) for i in range(3));T=cKDTree(X)
    for s_,i in F:
        n=g.e.named(s_)[0];q=g.e.sh[n];pc=g.e.pieces(n);v=np.flatnonzero((pc==i)&(q['drop']!=9))
        if not len(v):continue
        P=np.asarray(q['P'],float);p=P[v].copy();top=p[:,1].max();_,ix=np.unique(p.round(5),axis=0,return_inverse=True);ix=ix.ravel();u=0
        for _ in range(3):
            d,j=T.query(p,6);n_=N[j].mean(1);n_/=np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-9);h=((p[:,None]-X[j])*N[j]).sum(2).mean(1);u=np.where(d[:,0]<.07,np.clip(.011-h,0,.05),0);D=n_*u[:,None]
            K=cKDTree(p);dd,jj=K.query(p,60,distance_upper_bound=.03);ok=np.isfinite(dd);jj=np.minimum(jj,len(p)-1);w=np.where(ok,np.exp(-(np.where(ok,dd,1)/.012)**2),0);p+=np.einsum('ij,ijk->ik',w,D[jj])/w.sum(1)[:,None]*1.15
        d,j=T.query(p,4);t=sm((top-.025-p[:,1])/.06)*sm((.09-d[:,0])/.03);w=1/(d+.002)**2;w/=w.sum(1,keepdims=True);C=_cols(q,names)[v]*(1-t[:,None])+(W[j]*w[:,:,None]).sum(1)*t[:,None];m=np.zeros((ix.max()+1,3));c=np.bincount(ix)[:,None];np.add.at(m,ix,p);p=(m/c)[ix];pal=[k for k,b in enumerate(names) if C[:,k].max()>.004 and b in g.e.pal];C=C[:,pal];C/=np.maximum(C.sum(1,keepdims=True),1e-9);q['P'][v]=p;g.e.weigh(n,v,{names[k]:C[:,a] for a,k in enumerate(pal)});q['done'][v]=True
def _sum(nm,i,w):
    o={}
    for a,b in zip(i,w):
        if b>0:o[nm[a]]=o.get(nm[a],0)+float(b)
    return o.items()
def crumbs(g,area=3e-4):
    """what a cut has left of a piece in shreds of a few faces, hanging on nothing, goes too"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    for n,q in g.e.sh.items():
        if 'hadow' in n or 'Body' in n:continue
        f=g.e.faces(n,0);gone=(q['drop'][f]==9).any(1) if len(f) else np.zeros(0,bool)
        if not gone.any():continue
        pc=g.e.pieces(n);hurt=np.unique(pc[f[gone][:,0]]);k=f[~gone];k=k[np.isin(pc[k[:,0]],hurt)]
        if not len(k):continue
        u,ix=np.unique(q['P0'].round(4),axis=0,return_inverse=True);ix=ix.ravel();G=ix[k];l=connected_components(coo_matrix((np.ones(2*len(G)),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(len(u),)*2),False)[1][G[:,0]]
        P=q['P'][k];A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;S=np.bincount(l,A);bad=k[S[l]<area]
        if len(bad):g.e.cover(n,np.unique(bad))
def soften(g):
    """a shortened cape has its joints closer together: the weights go over evenly from one to the next, so its lower end bends in a curve and not in flat boards. 'soft' in the list: how many rounds"""
    import re
    from capelist import CAPES
    rounds=max([s.get('soft',0) for s in CAPES.get(g.m,()) if s.get('chains')] or [0])
    if not rounds:return
    pat='|'.join('(?:%s)'%s['chains'] for s in CAPES.get(g.m,()) if s.get('chains'))
    for n,q in g.e.sh.items():
        nm=[str(x)[4:] for x in q['bone']];is_=np.array([bool(re.search(pat,x)) for x in nm]);W=q['W'];I=q['I'];sh=(W*is_[I]).sum(1);v=np.flatnonzero(sh>.02)
        if len(v)<50:continue
        u,ix=np.unique(q['P0'][v].round(4),axis=0,return_inverse=True);ix=ix.ravel();N=len(u);D=np.zeros((N,len(nm)));c=np.zeros(N);pos=np.full(len(W),-1);pos[v]=ix
        for k in range(W.shape[1]):np.add.at(D,(ix,I[v,k]),W[v,k])
        np.add.at(c,ix,1);D/=c[:,None];F=g.e.faces(n,0);F=F[(pos[F]>=0).all(1)];F=pos[F];E=np.unique(np.sort(np.r_[F[:,:2],F[:,1:],F[:,[0,2]]],1),axis=0);E=E[E[:,0]!=E[:,1]]
        Pn=np.zeros((N,3));Pn[ix]=q['P'][v];l=1/np.maximum(np.linalg.norm(Pn[E[:,0]]-Pn[E[:,1]],axis=1),.004)
        s0=np.zeros(N);np.maximum.at(s0,ix,sh[v]);hold=np.clip((s0-.5)/.4,0,1)[:,None]
        for r in range(rounds):
            S=np.zeros_like(D);w=np.zeros(N)
            for a,b in((0,1),(1,0)):np.add.at(S,E[:,a],D[E[:,b]]*l[:,None]);np.add.at(w,E[:,a],l)
            D+=.5*hold*(S/np.maximum(w,1e-9)[:,None]-D)
        o=np.argsort(-D,1)[:,:W.shape[1]];w=np.take_along_axis(D,o,1);w/=w.sum(1,keepdims=True);q['W'][v]=w[ix];q['I'][v]=o[ix];q['done'][v]=True
def flow(g,sigma=.055):
    """the cloth of a cape bends as one: how a place moves is the mean of what lies round it, front and lining alike. Corners of one fold hung on different joints of the flying chains and stood apart in the saddle like torn, crumpled paper (owner: "looks crumpled and not flowing naturally")"""
    import re
    from scipy.spatial import cKDTree
    from capelist import CAPES,RECUT
    if os.environ.get('LONG'):return
    pat='|'.join(['(?:%s)'%s['chains'] for s in CAPES.get(g.m,()) if s.get('chains') and not s.get('skirt')]+(['(?:%s)'%RECUT[g.m]['pat']] if g.m in RECUT else []));sigma=RECUT.get(g.m,{}).get('sigma_',sigma)
    if not pat:return
    is_=lambda b:bool(re.search(pat,b.replace('Jnt_','').replace('Cloth','')) or re.search(pat,b[4:]));names=[];A_=[];B_=[]
    for n,q in g.e.sh.items():
        if 'hadow' in n or not len(q['P']):continue
        nm=[str(b) for b in q['bone']]
        if not any(is_(b) for b in nm):continue
        M=_cols(q,nm);sh=M[:,[is_(b) for b in nm]].sum(1);v=np.flatnonzero((sh>.3)&(q['drop']!=9))
        if len(v)>30:A_.append((n,q,v,nm,M,sh))
    for p in g.parts:
        if p.name.startswith('cape'):
            for l,L in enumerate({id(x):x for x in p.L}.values()):
                if L['W'] is None:continue
                m=len(L['P']);nm=list(L['W']);M=np.stack([np.broadcast_to(np.asarray(L['W'][b],float),(m,)) for b in nm],1);sh=M[:,[is_(b) for b in nm]].sum(1);B_.append((l,L,nm,M,sh))
    if not A_ and not B_:return
    names=sorted({b for x in A_ for b in x[3]}|{b for x in B_ for b in x[2]});ix={b:i for i,b in enumerate(names)};X=[];W=[]
    for n,q,v,nm,M,sh in A_:
        w=np.zeros((len(v),len(names)));w[:,[ix[b] for b in nm]]=M[v];X.append(np.asarray(q['P'],float)[v]);W.append(w)
    for l,L,nm,M,sh in B_:
        if l:continue
        k=sh>.3;w=np.zeros((k.sum(),len(names)));w[:,[ix[b] for b in nm]]=M[k];X.append(np.asarray(L['P'],float)[k]);W.append(w)
    X=np.concatenate(X);W=np.concatenate(W);c=np.round(X/.012).astype(int);_,f=np.unique(c,axis=0,return_index=True);X=X[f];W=W[f];W/=np.maximum(W.sum(1,keepdims=True),1e-9);T=cKDTree(X);used=np.flatnonzero(W.max(0)>1e-4)
    def mean(P):
        out=np.zeros((len(P),len(names)))
        for a in range(0,len(P),4000):
            d,j=T.query(P[a:a+4000],min(220,len(X)),distance_upper_bound=sigma*2.6);k=np.where(np.isfinite(d),np.exp(-.5*(d/sigma)**2),0.);j=np.where(np.isfinite(d),j,0);k/=np.maximum(k.sum(1,keepdims=True),1e-12);out[a:a+4000,used]=np.einsum('ij,ijk->ik',k,W[:,used][j])
        return out
    for n,q,v,nm,M,sh in A_:
        P=np.asarray(q['P'],float)[v];S=mean(P)[:,[ix[b] for b in nm]];S/=np.maximum(S.sum(1,keepdims=True),1e-9);h=np.clip((sh[v]-.4)/.5,0,1)[:,None];D=M[v]*(1-h)+S*h;K=q['W'].shape[1];o=np.argsort(-D,1);w=np.take_along_axis(D,o,1);w=np.maximum(w[:,:K]-(w[:,K:K+1] if w.shape[1]>K else 0),0);o=o[:,:K];w/=w.sum(1,keepdims=True)   # less the first one left out: no jump where the choice changes
        if w.shape[1]<K:o=np.pad(o,((0,0),(0,K-o.shape[1])));w=np.pad(w,((0,0),(0,K-w.shape[1])))
        q['W'][v]=w;q['I'][v]=o;q['done'][v]=True
    for l,L,nm,M,sh in B_:
        S=mean(np.asarray(L['P'],float));h=np.clip((sh-.4)/.5,0,1)[:,None];D=np.zeros((len(M),len(names)));D[:,[ix[b] for b in nm]]=M;D=D*(1-h)+S*h;D=np.maximum(D-(-np.sort(-D,1)[:,4:5] if D.shape[1]>4 else 0),0);D/=D.sum(1,keepdims=True);L['W']={b:D[:,i] for b,i in ix.items() if D[:,i].max()>1e-4}
    print('  cape flows: %d points'%len(X))
def capes(g):
    """capes that are cut and hemmed anew (capelist.py, RECUT)"""
    from capelist import RECUT
    if g.m in RECUT and not os.environ.get('LONG'):
        from atelier import A
        a=object.__new__(A);a.g,a.e,a.D,a.F,a.n=g,g.e,g.shape,g.sex=='F',0;a.recape(**RECUT[g.m])
def fulllegs(g):
    """no leg is thinner than the bare leg of the unit's body type (owner: "strictly the unit's body type size"): a few of the game's own outfits have slimmer legs, under a gown nobody saw it. Where the outermost
    thing on the leg lies inside that skin, skin and all that is worn on it go out together by what is missing"""
    import re
    from scipy.ndimage import gaussian_filter,maximum_filter
    LEG='(Leg[12]|Knee|Foot|Toe)';u=np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)/6.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];J=g.J;ny=44;yy=.09+.02*np.arange(ny)
    S0=np.stack([skin(g.kind,yy,np.full(ny,a*10.)) for a in range(36)],1);X=[]
    lw=lambda p,x:np.full(len(x['P']),0. if re.search('skirt|tab|apron|sash|cape',p.name) else 1.) if x['W'] is None else sum((np.asarray(w) for b,w in x['W'].items() if re.search(LEG,b) and 'Cloth' not in b),np.zeros(1))*np.ones(len(x['P']))
    for n,q in g.e.sh.items():
        if 'hadow' in n:continue
        f=g.e.faces(n,0)
        if not len(f):continue
        q['leg_']=g.e.on(n,LEG)-g.e.on(n,'Cloth.*'+LEG);f=f[(q['drop'][f]!=9).all(1)&(q['leg_'][f]>.5).all(1)]
        if len(f):X.append(np.einsum('ij,fjk->fik',u,q['P'][f]).reshape(-1,3))
    for p in g.parts:
        x=p.L[0];w=lw(p,x);f=np.asarray(x['F']);f=f[(w[f]>.5).all(1)]
        if len(f):X.append(np.einsum('ij,fjk->fik',u,x['P'][f]).reshape(-1,3))
    if not X:return
    X=np.concatenate(X)
    def polar(P):sd=np.where(P[:,0]>=0,1,-1);cx=np.interp(P[:,1],J[:,1],J[:,0]);cz=np.interp(P[:,1],J[:,1],J[:,2]);x=P[:,0]*sd-cx;z=P[:,2]-cz;return sd,x,z,np.hypot(x,z),np.degrees(np.arctan2(x,z))%360
    D=[]
    for side in(1,-1):
        sd,x,z,r,a=polar(X);i=np.round((X[:,1]-.09)/.02).astype(int);j=np.round(a/10).astype(int)%36;k=(sd==side)&(i>=0)&(i<ny);k[k]&=r[k]<S0[i[k],j[k]]+.02;G=np.zeros((ny,36));np.maximum.at(G,(i[k],j[k]),r[k])
        d=np.where(G>.55*S0,np.maximum(S0-G,0),0)*np.clip((yy-.13)/.05,0,1)[:,None]*np.clip((.86-yy)/.08,0,1)[:,None];d=np.where(d>.0015,d,0);D.append(gaussian_filter(maximum_filter(d,3,mode=('nearest','wrap')),(.8,.8),mode=('nearest','wrap')))
    D=np.array(D);print('  full legs',int((D>.003).sum()),'places, most %.0f mm'%(D.max()*1000))
    if D.max()<.002:return
    def out(P,w):
        sd,x,z,r,a=polar(P);i=((P[:,1]-.09)/.02).clip(0,ny-1.001);j=a/10;i0=i.astype(int);j0=j.astype(int)%36;fi,fj=i-i0,j-np.floor(j);s_=(sd<0).astype(int);h=lambda q_:D[s_,q_,j0]*(1-fj)+D[s_,q_,(j0+1)%36]*fj
        d=(h(i0)*(1-fi)+h(i0+1)*fi)*np.clip(w/.5,0,1)*(r<.17);R=np.maximum(r,1e-5);Q=P.copy();Q[:,0]+=sd*x/R*d;Q[:,2]+=z/R*d;return Q,d>1e-5
    for n,q in g.e.sh.items():
        if 'leg_' in q:q['P'],m=out(np.asarray(q['P'],float),q.pop('leg_'));q['done'][m]=True
    for p in g.parts:
        for x in {id(l):l for l in p.L}.values():x['P'],_=out(np.asarray(x['P'],float),lw(p,x))   # a part may be one and the same at every detail level
    g._bg=None
def follow(g):
    """see atelier.follow"""
    from scipy.spatial import cKDTree
    for sh,i,on in getattr(g,'follows',[]):
        q=g.e.sh[sh];pc=g.e.pieces(sh);v=np.flatnonzero((pc==i)&(q['drop']!=9));w=np.flatnonzero((pc==on)&(q['drop']!=9))
        if not len(v) or not len(w):continue
        P0=np.asarray(q['P0'],float);d,j=cKDTree(P0[w]).query(P0[v].mean(0),3)
        if d[0]>.05:g.e.cover(sh,v);continue   # what it was sewn on is gone
        w=w[j];q['P'][v]=P0[v]+(q['P'][w]-P0[w]).mean(0);nm=[str(b) for b in q['bone']];W={}
        for c in range(q['W'].shape[1]):
            for b,x in zip(q['I'][w,c],q['W'][w,c]):W[nm[b]]=W.get(nm[b],0)+float(x)/3
        g.e.weigh(sh,v,{b:np.full(len(v),x) for b,x in W.items() if x>.01});q['done'][v]=True
def make(m,out):
    g=Garment(m);importlib.import_module(m).build(g);capes(g);[f() for f in getattr(g,'late',[])];fulllegs(g);lap(g);soften(g);flow(g);crumbs(g);hidden(g);hems(g);flaps(g);sew(g);follow(g)
    if g.parts:st=write(g,f'{out}/{m}.zst')
    else:g._firm();g.e.save(f'{out}/{m}.zst');st={}   # nothing new to paint: cape and skirt at riding length only
    return g,st
if __name__=='__main__':
    for m in sys.argv[2:]:
        t=time.time();g,st=make(m,sys.argv[1]);cv2.imwrite(f'{sys.argv[1]}/{m}_sheet.jpg',g.sheet[0][:,:,[2,1,0]]);cv2.imwrite(f'{sys.argv[1]}/{m}_nm.jpg',np.dstack([g.sheet[1][:,:,0]*0+255,g.sheet[1][:,:,3],g.sheet[1][:,:,0]]));print(m,[(k[-22:],v[0],v[-1]) for k,v in st.items()],'%.1f s'%(time.time()-t))
