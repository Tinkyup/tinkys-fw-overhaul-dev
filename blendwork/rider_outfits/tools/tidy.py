"""tidy.py: score of clipping and of untidiness (standing: seams between pieces and creases that the steps add) for the steps of touch.json"""
import sys,os,json,time
sys.path[:0]=['/home/user/tinkys-fw-overhaul-dev/blendwork/rider_outfits'];os.environ['MORE']='1'
import solve_touch as s,numpy as np
from multiprocessing import Pool
TV=[(0,8),(50,8),(-50,8),(125,8),(-125,8),(180,8)]
def base(m):
    s.MC.clear();b=s.rider(m,f'/tmp/w/r17/{m}.zst');b.V=b.V.copy();b.I=b.I.copy();b.Wt=b.Wt.copy();c,soft,sh=s.sheets(b)
    b.vc=np.zeros(len(b.V),int);b.vc[b.F]=np.asarray(c)[:,None];b.leg=s.legwear(b);b.c,b.soft,b.shn=c,soft,sh
    b.st=np.cumsum([0]+[len(x[1]) for x in b.sh]);b.nm=[x[0] for x in b.sh];b.V0,b.I0,b.W0=b.V.copy(),b.I.copy(),b.Wt.copy();b.big=np.bincount(b.vc)[c]<4000
    return b
def reset(b):b.V[:],b.I[:],b.Wt[:]=b.V0,b.I0,b.W0
def idx(b,l):return np.concatenate([b.st[b.nm.index(n)]+np.arange(x,y+1) for n,r in l for x,y in r])
def apply(b,T):
    reset(b);b.part=np.zeros(len(b.V),bool);b.lost=np.zeros(len(b.V),bool)
    for l,op in T:
        o=idx(b,l) if not isinstance(l,np.ndarray) else l;o=o[b.shn[o]>=0];s.edit(b,o,op)
        if op[0]=='gone':b.lost[o]=True
        else:b.part[o]=True
def finish(b):
    if not hasattr(b,'tog'):
        u=np.unique(b.F);x=np.full(len(b.V),-1);x[u]=np.arange(len(u));b.u=u;bo=np.array(['_Body' in n for n in b.nm])[b.shn][u];st=s.TC.standing(b.V0[u],b.W0[u],b.I0[u],b.vc[u],np.array(b.name)[b.sl],bo);b.tog=s.TC.Together(b.V0[u],b.W0[u],b.I0[u],b.vc[u],st,x[b.F])
    u=b.u;l=b.lost[u];P,W,I=b.tog.go(b.V[u],b.part[u],l);k=u[~l];b.V[k],b.Wt[k],b.I[k]=P[~l],W[~l],I[~l]
def looks(b):
    """per view: seams between pieces, creases"""
    o=[];N=len(b.F);cr=np.cross(b.V[b.F[:,1]]-b.V[b.F[:,0]],b.V[b.F[:,2]]-b.V[b.F[:,0]]);cr/=np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-12)
    for y,p in TV:
        zb=np.full((330,330),-1e9);ib=np.full((330,330),-1);s.idras(np.ascontiguousarray((b.V-[0,.85,0])@s.rot(y,p).T),b.F,0,330,330,250,zb,ib)
        i=np.where(ib<0,0,ib);t=np.where(ib<0,-1,b.c[i]);n=cr[i];seam=crease=0
        for ax in(0,1):
            a=(slice(None,-1),slice(None)) if ax==0 else (slice(None),slice(None,-1));e=(slice(1,None),slice(None)) if ax==0 else (slice(None),slice(1,None))
            in_=(ib[a]>=0)&(ib[e]>=0)&(np.arange(330)[:,None][a[0]] if 0 else True);d=t[a]!=t[e];seam+=(in_&d).sum();q=np.clip(np.abs((n[a]*n[e]).sum(-1)),0,1);crease+=((1-q)*(in_&~d&(zb[a]-zb[e]<.02)&(zb[e]-zb[a]<.02))).sum()
        area=(ib>=0).sum();b.vis=getattr(b,'vis',{});sf=b.soft[i]&(ib>=0);low=np.arange(330)[:,None]>90
        if (y,p) not in b.vis:b.vis[y,p]=(ib>=0)&~sf
        q_=b.vis[y,p]&(sf|(ib<0))&low;bare=q_.sum()+5*(q_&~(ib<0))[:195].sum();o.append((seam,crease,bare,area))
    return np.array(o,float)
def untidy(b,L0):
    L=looks(b);k=np.minimum(L[:,3:]/L0[:,3:],1);d=np.maximum(L-L0*k,0);d[:,2]=L[:,2];t=torn(b);return float(d[:,0].sum()*.35+d[:,1].sum()*1.+d[:,2].sum()*float(os.environ.get('BARE','.06'))+t*2500),d
def torn(b):
    """pieces that touched and have come apart, in metres"""
    if not hasattr(b,'touch'):
        u=np.unique(b.F);P=b.V0[u];T=s.cKDTree(P);D,j=T.query(P,k=min(24,len(P)),distance_upper_bound=.008);x,y=np.nonzero(np.isfinite(D));a,e=u[x],u[j[x,y]];q=b.vc[a]<b.vc[e];a,e,d=a[q],e[q],D[x,y][q];o=np.argsort(d,kind='stable');a,e,d=a[o],e[o],d[o];k=np.unique(b.vc[a].astype(np.int64)*(b.vc.max()+1)+b.vc[e],return_index=True)[1];b.touch=(a[k],e[k],d[k]);b.np_=b.vc.max()+1
    a,e,d=b.touch
    if not len(a):return 0.
    g=np.clip(np.linalg.norm(b.V[a]-b.V[e],axis=1)-d-.01,0,.06);z=np.full(b.np_,0.);np.maximum.at(z,b.vc[a],g);np.maximum.at(z,b.vc[e],g);return float(z.sum())/2
def one(m):
    try:
        t=time.time();b=base(m);L0=looks(b);S=s.states(b,m);T=json.load(open('/tmp/wd/snap.json')).get(m,[]);c0=s.score(b,S,b.c,b.soft);t1=time.time();apply(b,T);finish(b);t2=time.time();c1=s.score(b,S,b.c,b.soft);t3=time.time();u,d=untidy(b,L0);return m,round(c0),round(c1),round(u),d.sum(0).round().tolist(),L0.sum(0).round().tolist(),[round(x,1) for x in(t1-t,t2-t1,t3-t2,time.time()-t3)]
    except Exception:
        import traceback;return m,traceback.format_exc()[-300:]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(one,sys.argv[1:],1):print(*r,flush=True)
