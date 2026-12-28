"""Every place where a mount shows through a rider outfit, or a bit of the outfit comes out of the mount, and the smallest steps that clear it.
  python3 solve_touch.py find MODELS OUT.json [CD_006 ...]   (default: all outfits) MODELS = a folder of built models CD_xxx.zst (peplum.py, recipes.py)
  python3 solve_touch.py solve MODELS OUT.json CD_006 ...     steps for touch.json (appended to it with 'add'); solve from models built with the present touch.json
  python3 solve_touch.py add OUT.json ...
  python3 solve_touch.py levels MODELS                        do the coarser detail levels end where the full mesh ends?
find looks from 9 sides at 250 pixels a metre: 'hole' = mount inside the outfit, 'island' = outfit inside the mount, both only where the two touch. Cloth behind the rim of a
saddle is an island too: look at the pictures. CLIP=AttackC FR=.3,.5 ARMS="CD_290 CD_280 CD_286" for other moments; solve: MORE=1 takes attack and gallop in,
EAGER=.3 cuts sooner, N=4 processes. Needs the game's files (tview.py)."""
import sys,os,json
import numpy as np
import tview
from tview import *
from rideredit import Edit
import touch as TC
from scipy.spatial import cKDTree
from multiprocessing import Pool
P=__import__("contact").P
SEX={}
for (q,_),v in P.items():SEX.setdefault(q,v[0])
ARMS=os.environ.get('ARMS','CD_290 CD_277 CD_280 CD_286 CD_284').split()
from fit import tuner
import mount_capes_table as MT
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','native12'))
from rider_outfits import RIDERS
CP={v[0]:k for k,v in RIDERS.items()}
RIDERS_SRC=sorted(k for k in CP if k.startswith('CD_'))   # the outfits, by the name of the source model
def NEWT(a):
    peg=a in MT.PEGASUS;S=MT.PEGASI if peg else MT.FLYERS;v=MT.WINGS if peg else MT.BROAD if a==MT.ELEPHANT else MT.AIR
    return lambda m:tuner(*v) if CP.get(m,m) in S else None
def T1(m):
    c=MT.BODIES.get(CP.get(m,m));return tuner(*MT.CLASSES[c]) if c else None
from numba import njit
from scipy import ndimage as nd
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
CN=os.environ.get('CLIP','IdleLoop');FR=[float(x) for x in os.environ.get('FR','.1,.6').split(',')]
SC=250;HH=330;WW=330
VW=[(180,22),(145,16),(215,16),(100,12),(-100,12),(180,50),(45,14),(-45,14),(0,18)]
@njit(cache=True)
def idras(Q,F,off,H,Wd,sc,zb,idb):
    for t in range(len(F)):
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H*.5-y0*sc;y1=H*.5-y1*sc;y2=H*.5-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:zb[y,x]=z;idb[y,x]=t+off
def sheets(b):
    _,ix=np.unique(b.V.round(5),axis=0,return_inverse=True);ix=ix.ravel();F=b.F
    c=connected_components(sp.coo_matrix((np.ones(2*len(F)),(np.r_[ix[F[:,0]],ix[F[:,1]]],np.r_[ix[F[:,1]],ix[F[:,2]]])),shape=(ix.max()+1,)*2))[1][ix]
    sh=np.zeros(len(b.V),int);o=0
    for k,x in enumerate(b.sh):sh[o:o+len(x[1])]=k;o+=len(x[1])
    bn=np.array(b.name)[b.sl];W=lambda t:(b.Wt*np.array([any(u in q for u in t) for q in bn])[b.I]).sum(1)
    leg=W(('Leg','Knee','Foot','Toe'));arm=W(('Finger','Hand','Arm2'))
    body=np.array(['_Body' in x[0] for x in b.sh])[sh]
    soft=(body|(leg>.55)|(arm>.5))   # legs, skin, hands: sitting and holding
    return c[F[:,0]],soft[F].all(1),sh
def describe(b,c,t,V):
    v=np.unique(b.F[c==t]);P=b.V[v];i=b.I[v,b.Wt[v].argmax(1)];q=np.bincount(i).argmax();return dict(n=len(v),lo=P.min(0).round(2).tolist(),hi=P.max(0).round(2).tolist(),bone=str(np.array(b.name)[b.sl][q]))
MC={}
def look(b,V,mount,ctr,c,soft,res,key,cache=False):
    Vm,Fm=mount;n=len(b.F);k8=nd.generate_binary_structure(2,2)
    for vi,(yaw,pit) in enumerate(VW):
        R=rot(yaw,pit).T;q=(id(Vm),vi)
        if q not in MC:
            zb=np.full((HH,WW),-1e9);ib=np.full((HH,WW),-1);idras(np.ascontiguousarray((Vm-ctr)@R),Fm,n,HH,WW,SC,zb,ib)
            if cache:MC[q]=(zb,ib)
        else:zb,ib=MC[q]
        zb=zb.copy();ib=ib.copy();idras(np.ascontiguousarray((V-ctr)@R),b.F,0,HH,WW,SC,zb,ib)
        o=np.where(ib<0,0,np.where(ib<n,1,2))
        # contact between neighbours
        con=np.zeros_like(o,bool);nb1=np.zeros_like(o,bool)
        for d in((0,1),(1,0)):
            a=(slice(0,HH-d[0]),slice(0,WW-d[1]));e=(slice(d[0],HH),slice(d[1],WW))
            m=(o[a]!=o[e])&(o[a]>0)&(o[e]>0);t=m&(abs(zb[a]-zb[e])<.014);con[a]|=t;con[e]|=t;nb1[a]|=m;nb1[e]|=m
        # holes: mount seen through the outfit
        l,nn=nd.label(o==2,k8)
        for i,s in enumerate(nd.find_objects(l),1):
            m=l[s]==i;ar=int(m.sum())
            if ar<2 or ar>2500:continue
            s2=tuple(slice(max(0,x.start-1),x.stop+1) for x in s);m=l[s2]==i;ring=nd.binary_dilation(m,k8)&~m;ro=o[s2][ring];
            if (ro==1).mean()<.97:continue
            edge=con[s2]&m;ed=m&~nd.binary_erosion(m)
            if edge.sum()<.35*ed.sum():continue
            ti=ib[s2][ring];ti=ti[(ti>=0)&(ti<n)]
            if soft[ti].mean()>.5:continue
            t=int(np.bincount(c[ti[~soft[ti]]]).argmax());y,x=np.argwhere(l==i).mean(0)
            res.append((key,'hole',vi,ar,t,int(x),int(y)))
        l,nn=nd.label(o==1,k8);sz=np.bincount(l.ravel());sz[0]=0;main=sz.argmax()
        for i,s in enumerate(nd.find_objects(l),1):
            if i==main:continue
            m=l[s]==i;ar=int(m.sum())
            if ar<2 or ar>4000:continue
            s2=tuple(slice(max(0,x.start-1),x.stop+1) for x in s);m=l[s2]==i;ed=m&~nd.binary_erosion(m,k8);edge=con[s2]&m
            if edge.sum()<.3*ed.sum():continue
            ti=ib[s2][m]
            if soft[ti].mean()>.5:continue
            t=int(np.bincount(c[ti[~soft[ti]]]).argmax());y,x=np.argwhere(l==i).mean(0)
            res.append((key,'island',vi,ar,t,int(x),int(y)))
        cc=con&(o==1);ti=ib[cc];ti=ti[~soft[ti]]
        for t,k in zip(*np.unique(c[ti],return_counts=True)):
            if k>=4:res.append((key,'line',vi,int(k),int(t),0,0))
def find(a):
    MDx,m,arm=a
    try:
        b=rider(m,f'{MDx}/{m}.zst' if os.path.exists(f'{MDx}/{m}.zst') else None);c,soft,sh=sheets(b);res=[]
        if arm not in tview.OTHER and (m,arm) not in P:return m,arm,[],{}
        tview.TUNE_FOR=T1 if arm in MCOL else NEWT(arm)
        for fr,(V,mt,ctr) in zip(FR,mounted(b,m,P,arm,CN,FR)):look(b,V,mt,ctr-np.array([0,.05,0]),c,soft,res,fr)
        return m,arm,res,{t:describe(b,c,t,None) for t in {r[4] for r in res}}
    except Exception as e:return m,arm,repr(e)[:200],{}
CLIPS=[('IdleLoop',[.1,.6])]
if os.environ.get('MORE'):CLIPS+=[('AttackC',[.3,.5]),('RunLoop',[.4])]
def states(b,m):
    o=[];sk=b.skin;b.skin=lambda W:W
    for a in ARMS:
        if a in('CD_280','CD_296','CD_294') and SEX.get(m)=='男':continue
        if a not in tview.OTHER and (m,a) not in P:continue
        tview.TUNE_FOR=T1 if a in MCOL else NEWT(a)
        for cn,fr in CLIPS:
            try:
                for q,(W,mt,ctr) in zip(fr,mounted(b,m,P,a,cn,fr)):o.append((a,cn,q,W.copy(),mt,ctr-np.array([0,.05,0])))
            except AttributeError:pass
    b.skin=sk;return o
def score(b,S,c,soft,want=False):
    res=[]
    for a,cn,q,W,mt,ctr in S:
        r=[];look(b,Body.skin(b,W),mt,ctr,c,soft,r,(a,cn,q),True);res+=[x for x in r if x[1]!='line' and x[3]>=4]
    s=sum(min(x[3],300)**.7 for x in res)
    return (s,res) if want else s
def edit(b,v,op):
    """v: vertices of the piece"""
    if op[0]=='gone':b.V[v]=b.V[v].mean(0)
    else:TC.moved(b.V,b.Wt,b.I,v,b.vc,op)
def legwear(b):
    """trousers and boots: pieces that go down the leg and move with it. They sit on the saddle as legs do, and stay"""
    bn=np.array(b.name)[b.sl];w=(b.Wt*np.array([any(u in q for u in('Leg','Knee','Foot','Toe')) for q in bn])[b.I]).sum(1);low=b.V[:,1]<.6;n=b.vc.max()+1
    a=(b.Wt*np.array([any(u in q for u in('Arm','Hand','Finger','__Sl_')) for q in bn])[b.I]).sum(1);b.arm=np.bincount(b.vc,a,minlength=n)/np.maximum(np.bincount(b.vc,minlength=n),1)
    z=np.zeros(n);np.minimum.at(z,b.vc,b.V[:,2]);b.arms=a>.3;b.arm[z<-.28]=0;b.arms&=b.arm[b.vc]>0   # what hangs from the arms behind the back is a cape or a scarf, no sleeve
    c=np.bincount(b.vc[low],minlength=n);return (c>12)&(np.bincount(b.vc[low],w[low],minlength=n)>.35*np.maximum(c,1))
def attached(b,c,soft,t):
    """the piece t and what is sewn on it"""
    v=np.unique(b.F[c==t]);T=cKDTree(b.V[v]);o=[v];lo,hi=b.V[v].min(0),b.V[v].max(0);far=hi[1]-lo[1]>.6
    for u in np.unique(c[~soft]):
        if u==t or b.leg[u] or b.arm[u]>.4:continue
        w=np.unique(b.F[c==u]);small=TC.trim(b.V[w])
        if (b.V[w].min(0)<lo-(.09 if small else .03)).any() or (b.V[w].max(0)>hi+(.05 if small else .03)).any():continue
        q=T.query(b.V[w])[0]
        if np.median(q)<(.03 if far else .018) or small and q.min()<(.06 if far else .02):o.append(w)
    v=v[~b.arms[v]];o=np.unique(np.concatenate(o));return v,o[~b.arms[o]]   # sleeves stay
def cands(P):
    lo,hi=P.min(0),P.max(0);o=[];h=hi[1]-lo[1]
    if h>.4 and (lo[2]<-.42 or lo[1]<.2):
        for top in(.9,.7,.5):
            t=lo[1]+top*h
            for end in(.55,.7,.8,.88,.96,1.04,1.12):
                if lo[1]+.03<end<t-.12 and (hi[1]>1.3 or end-lo[1]<.5*(t-lo[1])):o.append((14*(end-lo[1])+4*(1-top)*(1-(t-end)/(t-lo[1])),('short',1,round(float(t),3),round(float((t-end)/(t-lo[1])),3)) if hi[1]<1.3 else ('draw',round(float(t),3),round(float((t-end)/(t-lo[1])),3),round(float(t),3),round(float(np.median(P[np.argsort(abs(P[:,1]-t))[:40],2])),3))))
        for c0 in(.2,.14,.08):
            for f in(.7,.45):
                if hi[0]-lo[0]>2*c0:o.append((30*(hi[0]-c0)*(1-f),('slim',c0,f)))
        return o
    if len(P)<130 and h<.16 and (hi-lo).max()<.2:o+=[(1.5,('move',[0,.05,0])),(2.5,('move',[0,.09,0])),(4,('gone',))]
    if h<.4 and hi[1]<1.2 and (hi[2]<.02 or lo[2]>-.02):o+=[(28*d,('move',[0,d,0])) for d in(.03,.06,.09)]   # what hangs only behind or only in front goes up whole
    if h>.05:
        for d in(.03,.06,.1,.15,.21,.28):
            t=min(hi[1],lo[1]+max(.22,2.2*d),max(1.08,lo[1]+.1))   # the bodice stays
            if d<.58*(t-lo[1]):o.append((40*d,('short',1,round(float(t),3),round(float(1-d/(t-lo[1])),3))))
    if lo[2]<-.13:
        for c0,f in((-.14,.75),(-.13,.5),(-.11,.6),(-.1,.45),(-.12,.38)):o.append((12*(1-f)*abs(lo[2]-c0)/.1,('short',2,c0,f)))
    if hi[2]>.12:
        for c0,f in((.12,.6),(.08,.5)):o.append((12*(1-f)*(hi[2]-c0)/.1,('short',3,c0,f)))
    return o
def runs(k):
    k=np.sort(k);s=np.flatnonzero(np.diff(k)!=1);return [[int(x),int(y)] for x,y in zip(np.r_[k[0],k[s+1]],np.r_[k[s],k[-1]])]
def solve(a):
    MDx,m=a
    try:
        MC.clear();b=rider(m,f'{MDx}/{m}.zst');b.V=b.V.copy();b.I=b.I.copy();b.Wt=b.Wt.copy();c,soft,sh=sheets(b);b.vc=np.zeros(len(b.V),int);b.vc[b.F]=np.asarray(c)[:,None];b.leg=legwear(b);S=states(b,m);s0,res=score(b,S,c,soft,True);best=s0;L=[];tried=set();vs={}
        names=[x[0] for x in b.sh];st=np.cumsum([0]+[len(x[1]) for x in b.sh])
        for it in range(10):
            w={}
            for x in res:w[x[4]]=w.get(x[4],0)+min(x[3],300)**.7
            t=next((t for t in sorted(w,key=lambda t:-w[t]) if t not in tried),None)
            if t is None or best<2:break
            tried.add(t)
            if b.leg[t] or b.arm[t]>.4 or b.arms[np.unique(b.F[c==t])].all():continue
            v,va=attached(b,c,soft,t)
            V0,I0,W0=b.V.copy(),b.I.copy(),b.Wt.copy();on={x[0] for x in res if x[4]==t};T=[q for q in S if q[:3] in on];base=score(b,T,c,soft);Z=[]
            for cost,op in sorted(cands(b.V[v]),key=lambda q:q[0]):
                cost*=max(1,len(v)/600)**.5*float(os.environ.get("EAGER","1"))
                if Z and cost>=min(Z)[0]:break   # nothing dearer can win
                if cost>=base:break
                edit(b,v if op[0]=='gone' else va,op);Z.append((score(b,T,c,soft)+cost,cost,op));b.V[:],b.I[:],b.Wt[:]=V0,I0,W0
            ok=False
            for z in sorted(Z,key=lambda q:q[0])[:3]:
                if z[0]>base-2:break
                u=v if z[2][0]=='gone' else va;edit(b,u,z[2]);now,r2=score(b,S,c,soft,True)
                if now+z[1]<best-1.5:ok=True;break
                b.V[:],b.I[:],b.Wt[:]=V0,I0,W0
            if not ok:L.append(dict(t=t,fail=round(w[t]),**describe(b,c,t,None)));continue
            best,res=now,r2
            L.append(dict(t=int(t),shapes=[[names[g],runs(u[sh[u]==g]-st[g])] for g in np.unique(sh[u])],op=z[2],left=round(best)))
            tried-={t} if sum(q.get('t')==t for q in L)<2 else set()
        return m,round(s0),round(best),L,[x[:4]+(int(x[4]),) for x in sorted(res,key=lambda x:-x[3])[:6]]
    except Exception:
        import traceback;return m,-1,-1,[traceback.format_exc()[-400:]],[]
def shown(d,A,nv,L):
    """points of the mesh, and the vertices that show in each detail level"""
    f,o,st=A['_p0'];b=np.frombuffer(bytes(d),np.uint8);P=np.frombuffer(b[o+st*np.arange(nv)[:,None]+np.arange(12)].tobytes(),'<f4').reshape(-1,3);U=[]
    for off,cnt,first in L:
        g=np.frombuffer(bytes(d[off:off+2*cnt]),'<u2').reshape(-1,3).astype(int)+first;p=P[g];U.append(np.unique(g[np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-9]))
    return P,U
def levels(a):
    """shapes whose coarser levels lie further from the full mesh than the game's own do. A leg or a boot that another shape covers is no fault"""
    import zstandard
    MDx,m=a;e=Edit(m);d=zstandard.ZstdDecompressor().decompress(open(f'{MDx}/{m}.zst','rb').read(),max_output_size=1<<28);o=[]
    for n in {x[0] for l,_ in TC.TOUCH.get(m,[]) for x in l}:
        r=[]
        for x in(e.d,d):P,U=shown(x,*e.S[n][:3]);T=cKDTree(P[U[0]]);r.append([round(float(np.percentile(T.query(P[u])[0],99.5)),3) if len(u) else 0. for u in U[1:4]])
        if max((y-x for x,y in zip(*r)),default=0)>.03:o.append((n,*r))
    return m,o
if __name__=='__main__':
    N=int(os.environ.get('N','4'));w,*A=sys.argv[1:];TJ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'touch.json')
    if w=='add':
        T=json.load(open(TJ))
        for f in A:
            for m,r in json.load(open(f)).items():
                s=[[q['shapes'],q['op']] for q in r[2] if isinstance(q,dict) and 'op' in q]
                if s:T.setdefault(m,[]).extend(s)
        json.dump(T,open(TJ,'w'),separators=(',',':'),sort_keys=True);print(len(T),'outfits')
    elif w=='find':
        B=A[2:] or [k for k in RIDERS_SRC]
        with Pool(N) as p:R=p.map(find,[(A[0],m,a) for m in B for a in ARMS if not(a in('CD_280','CD_296','CD_294') and SEX.get(m)=='男')],2)
        json.dump(R,open(A[1],'w'));print(len(R),'cases',sum(isinstance(r[2],str) for r in R),'errors')
        for m in B:
            q=sorted(((r[3],r[1],a,r[2],r[4]) for x,a,s,_ in R if x==m and not isinstance(s,str) for r in s if r[1]!='line' and r[3]>=6),reverse=True)
            if q:print(m,*('%s %d px on %s side %d'%(k,ar,a,v) for ar,k,a,v,t in q[:4]),sep=' | ')
    elif w=='solve':
        R=json.load(open(A[1])) if os.path.exists(A[1]) else {}
        with Pool(N) as p:
            for r in p.imap_unordered(solve,[(A[0],m) for m in A[2:]]):
                R[r[0]]=r[1:];print(r[0],r[1],'->',r[2],[q.get('op',q.get('fail')) if isinstance(q,dict) else q for q in r[3]],flush=True);json.dump(R,open(A[1],'w'),default=lambda x:x.item())
    elif w=='levels':
        with Pool(N) as p:
            for m,o in p.imap(levels,[(A[0],m) for m in A[1:] or TC.TOUCH]):
                if o:print(m,o)
