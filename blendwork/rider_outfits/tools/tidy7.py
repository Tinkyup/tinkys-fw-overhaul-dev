"""tidy3.py IN.json OUT.json CD_x..: steps for the marks that are left, with the untidiness they bring in the balance"""
import sys
from tidy2 import *
def _sc(b,S,c,soft,want=False,f=s.score):
    z,r=f(b,S,c,soft,True);z=sum(min(x[3],300)**.7*(1 if x[1]=='hole' else .2) for x in r);return (z,r) if want else z
s.score=_sc
LAM=float(os.environ.get("LAM",".15"))
def add(m):
    try:
        t0=time.time();b=base(m);L0=looks(b);S=s.states(b,m);T=[(idx(b,l),op) for l,op in SRC.get(m,[])];bad=set();n0=len(T)
        def J(T,cut=1e9,S_=S):
            apply(b,T);finish(b);u,_=untidy(b,L0)
            if LAM*u>=cut:return 1e9,u,0,[]
            c,r=s.score(b,S_,b.c,b.soft,True);return c+LAM*u,u,c,r
        cur=J(T);first=cur
        while time.time()-t0<TMAX and cur[2]>8:
            w={}
            for x in cur[3]:w[x[4]]=w.get(x[4],0)+min(x[3],300)**.7*(1 if x[1]=='hole' else .2)
            t=next((t for t in sorted(w,key=lambda t:-w[t]) if t not in bad),None)
            if t is None or w[t]<3:break
            v=np.unique(b.F[b.c==t])
            if b.leg[t] or b.arm[t]>.4 or b.arms[v].all():bad.add(t);continue
            apply(b,T);v,va=s.attached(b,b.c,b.soft,t);on={x[0] for x in cur[3] if x[4]==t};S1=[q for q in S if q[:3] in on];b0=J(T,1e9,S1)[0];Z=[]
            apply(b,T);C=sorted(s.cands(b.V[v]),key=lambda q:q[0])
            # few of each kind
            for cost,op in C:
                if time.time()-t0>TMAX:break
                bst=min([z[0] for z in Z],default=b0)
                j=J(T+[(v if op[0]=='gone' else va,op)],bst-cost*.3,S1)[0]+cost*.3
                if j<b0-3:Z.append((j,op))
            ok=False
            for _,op in sorted(Z,key=lambda q:q[0])[:2]:
                N=T+[(v if op[0]=='gone' else va,op)];j=J(N,cur[0])
                if j[0]<cur[0]-2:cur,T,ok=j,N,True;break
            if not ok:bad.add(t)
        out=[[[[b.nm[i],s.runs(o[b.shn[o]==i]-b.st[i])] for i in np.unique(b.shn[o])],op] for o,op in T]
        return m,[round(x) for x in first[1:3]],[round(x) for x in cur[1:3]],out,round(time.time()-t0),[x[:5] for x in sorted(cur[3],key=lambda x:-x[3])[:4]]
    except Exception:
        import traceback;return m,traceback.format_exc()[-400:],0,None,0,0
if __name__=='__main__':
    SRC=json.load(open(sys.argv[1]));O=sys.argv[2];R=json.load(open(O)) if os.path.exists(O) else {}
    with Pool(4) as p:
        for r in p.imap_unordered(add,sys.argv[3:],1):
            print(r[0],r[1],'->',r[2],r[4],[x[1][:4] if x[1][0]!='move' else x[1] for x in (r[3] or [])[len(SRC.get(r[0],[])):]],[(q[0][0][-3:],q[0][1][:2],q[1][0],q[2],int(q[3])) for q in r[5] or []],flush=True)
            if r[3] is not None:R[r[0]]=r[3];json.dump(R,open(O,'w'),default=lambda x:x.item())
