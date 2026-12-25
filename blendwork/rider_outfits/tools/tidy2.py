"""tidy2.py OUT.json CD_x...: fewest creases and broken pieces for the same clearance"""
import sys;sys.argv=[sys.argv[0]]+sys.argv[1:]
from tidy import *
ALT=[json.load(open('/tmp/wd/'+x)) for x in('touch_V.json','touch_N.json')]
LAM=float(os.environ.get('LAM','.2'));TMAX=float(os.environ.get('TMAX','150'))
def per(b):
    """seam and crease pixels of every piece"""
    n=b.c.max()+1;z=np.zeros(n);cr=np.cross(b.V[b.F[:,1]]-b.V[b.F[:,0]],b.V[b.F[:,2]]-b.V[b.F[:,0]]);cr/=np.maximum(np.linalg.norm(cr,axis=1,keepdims=True),1e-12)
    for y,p in TV:
        zb=np.full((330,330),-1e9);ib=np.full((330,330),-1);s.idras(np.ascontiguousarray((b.V-[0,.85,0])@s.rot(y,p).T),b.F,0,330,330,250,zb,ib);ok=ib>=0;i=np.where(ok,ib,0);t=np.where(ok,b.c[i],-1)
        for A,E in(((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))):
            d=ok[A]&ok[E]&(t[A]!=t[E]);np.add.at(z,t[A][d],.5);np.add.at(z,t[E][d],.5);q=ok[A]&ok[E]&~d&(abs(zb[A]-zb[E])<.02);np.add.at(z,t[A][q],1-np.clip(abs((cr[i[A][q]]*cr[i[E][q]]).sum(1)),0,1))
    return z
def body(b,v):
    bn=np.array(b.name)[b.sl];a=(b.Wt*np.array([any(u in q for u in('Arm','Hand','Finger')) for q in bn])[b.I]).sum(1)
    bo=np.array(['_Body' in n for n in b.nm])[b.shn];bd=bo&(a<.3)|np.isin(b.vc,np.flatnonzero(b.leg[:b.vc.max()+1]))&~np.isin(np.arange(len(b.V)),v)
    if (bd&(b.V[:,1]>.7)&(b.V[:,1]<1.2)).sum()<150:bd|=((b.Wt*np.array([any(u in q for u in('Leg','Hip','Knee','Spine')) and 'Sk' not in q for q in bn])[b.I]).sum(1)>.7)&~np.isin(np.arange(len(b.V)),v)
    return s.TC.hull(b.V[bd]) if (bd&(b.V[:,1]>.7)&(b.V[:,1]<1.2)).sum()>40 else None
def soften(op):
    if op[0]=='fit':return ['fit',round(min(1,op[1]+.25),2),round(min(1,op[2]+.15),2),min(.03,op[3]+.008),op[4]]
    if op[0]=='short':return [*op[:3],round((1+op[3])/2,3)]
    if op[0]=='draw':return [op[0],op[1],round((1+op[2])/2,3),*op[3:]]
    if op[0]=='slim':return [*op[:2],round((1+op[2])/2,3)]
    if op[0]=='move':return ['move',[round(x/2,3) for x in op[1]]] if max(map(abs,op[1]))>.02 else None
def work(m):
    try:
        t0=time.time();b=base(m);L0=looks(b);p0=per(b);S=s.states(b,m);T=[(idx(b,l),op) for l,op in json.load(open('/tmp/wd/snap.json')).get(m,[])];T=[(o[b.vc[o]>=0],op) for o,op in T];n=0
        def J(T,cut=1e9):
            apply(b,T);finish(b);u,_=untidy(b,L0)
            if LAM*u>=cut:return 1e9,u,0
            c=s.score(b,S,b.c,b.soft);return c+LAM*u,u,c
        cur=J(T);first=cur
        for alt in ALT:
            if m in alt:
                N=[(idx(b,l),op) for l,op in alt[m]];N=[(o[b.vc[o]>=0],op) for o,op in N];j=J(N,cur[0])
                if j[0]<cur[0]:cur,T=j,N
        sk=[i for i,(o,op) in enumerate(T) if op[0] in('short','fit') and len(o) and b.V0[o,1].max()<1.25];SK=np.unique(np.concatenate([T[i][0] for i in sk])) if sk else np.zeros(0,int)
        if len(SK)>50:
            SK=np.flatnonzero(np.isin(b.vc,np.unique(b.vc[SK]))&np.isin(np.arange(len(b.V)),b.F));H=next((op[4] for _,op in T if op[0]=='fit'),None) or body(b,SK);keep=[x for i,x in enumerate(T) if i not in sk];y=b.V0[SK,1];lo=float(np.percentile(y[y>.45] if (y>.45).any() else y,3))
            for up in(0,.08,.16,.25,.35):
                for fit in((),(.55,.85),(.35,.7),(.2,.5)):
                    if not up and not fit or fit and not H:continue
                    if up and lo+up>1.0:continue
                    N=([(SK,['short',1,1.02,round((1.02-lo-up)/(1.02-lo),3)])] if up else [])+([(SK,['fit',*fit,.025,H])] if fit else [])+keep;j=J(N,cur[0])
                    if j[0]<cur[0]-1:cur,T=j,N
        go=True
        while go and time.time()-t0<TMAX:
            go=False
            for i in range(len(T)-1,-1,-1):
                if time.time()-t0>TMAX:break
                a=soften(T[i][1])
                for N in(T[:i]+T[i+1:],T[:i]+[(T[i][0],a)]+T[i+1:] if a else None):
                    if N is None:continue
                    j=J(N,cur[0])
                    if j[0]<=cur[0]-(0 if len(N)<len(T) else 1.5):cur,T=j,N;go=True;break
            apply(b,T);finish(b);z=per(b)-p0
            for c in np.argsort(-z)[:6]:
                if z[c]<12 or time.time()-t0>TMAX:break
                N=[(o[b.vc[o]!=c],op) for o,op in T];N=[x for x in N if len(x[0])]
                if sum(len(x[0]) for x in N)==sum(len(x[0]) for x in T):continue
                j=J(N,cur[0])
                if j[0]<cur[0]-1.5:cur,T=j,N;go=True
        out=[[[[b.nm[i],s.runs(o[b.shn[o]==i]-b.st[i])] for i in np.unique(b.shn[o])],op] for o,op in T]
        return m,[round(x) for x in first[1:]],[round(x) for x in cur[1:]],out,round(time.time()-t0)
    except Exception:
        import traceback;return m,traceback.format_exc()[-400:],0,None,0
if __name__=='__main__':
    O=sys.argv[1];R=json.load(open(O)) if os.path.exists(O) else {}
    with Pool(4) as p:
        for r in p.imap_unordered(work,sys.argv[2:],1):
            print(r[0],r[1],'->',r[2],r[4],[x[1][:4] if x[1][0]!='move' else x[1] for x in r[3] or []],flush=True)
            if r[3] is not None:R[r[0]]=r[3];json.dump(R,open(O,'w'),default=lambda x:x.item())
