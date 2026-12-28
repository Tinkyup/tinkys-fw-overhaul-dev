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
        t=np.clip((d-rim)/(deep-rim),0,1);return d>deep,-V*np.maximum(thin*t*t*(3-2*t),out*np.clip(d/rim,0,1))[:,None]   # what stands out of the cloth goes back under it
    for p in g.parts:
        if p.name not in('trousers','thigh'):continue
        for L in p.L:
            hid,mv=under(L['P'],L['F'])
            if L['P'][:,1].min()>.70:k=L['P'][:,1]<L['P'][:,1].min()+.045;hid&=~k   # the hem of shorts stays whole: it shows as soon as the thigh is raised
            L['F']=L['F'][~hid[L['F']].all(1)];L['P']=L['P']+mv
        print('  hidden',p.name,int(hid.sum()),'of',len(hid))
    for s in CAPES.get(g.m,()):   # the outfit's own shorts, trousers or thigh plates (own: [(shape, piece)])
        for w,i in s.get('own',()):
            n=g.e.named(w)[0];q=g.e.sh[n];v=g.e.pieces(n)==i;f=g.e.faces(n,0);f=f[v[f].all(1)&(q['drop'][f]!=9).all(1)];u,ix=np.unique(f,return_inverse=True);f=ix.reshape(-1,3);P=np.asarray(q['P'][u],float)
            t,k=np.unique(P.round(4),axis=0,return_inverse=True);hid,mv=under(t,k.ravel()[f]);hid=hid[k.ravel()];q['P'][u]+=mv[k.ravel()];g.e.cover(n,u[hid]);print('  hidden own',i,int(hid.sum()),'of',len(u))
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
def make(m,out):
    g=Garment(m);importlib.import_module(m).build(g);capes(g);[f() for f in getattr(g,'late',[])];fulllegs(g);lap(g);soften(g);crumbs(g);hidden(g)
    if g.parts:st=write(g,f'{out}/{m}.zst')
    else:g._firm();g.e.save(f'{out}/{m}.zst');st={}   # nothing new to paint: cape and skirt at riding length only
    return g,st
if __name__=='__main__':
    for m in sys.argv[2:]:
        t=time.time();g,st=make(m,sys.argv[1]);cv2.imwrite(f'{sys.argv[1]}/{m}_sheet.jpg',g.sheet[0][:,:,[2,1,0]]);cv2.imwrite(f'{sys.argv[1]}/{m}_nm.jpg',np.dstack([g.sheet[1][:,:,0]*0+255,g.sheet[1][:,:,3],g.sheet[1][:,:,0]]));print(m,[(k[-22:],v[0],v[-1]) for k,v in st.items()],'%.1f s'%(time.time()-t))
