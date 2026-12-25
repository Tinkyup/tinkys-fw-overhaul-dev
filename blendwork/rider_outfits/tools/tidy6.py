"""tidy4.py IN.json OUT.json CD_x..: small local bumps where a corner of the mount still comes through"""
import sys
from tidy2 import *
from scipy.spatial import cKDTree
def _sc(b,S,c,soft,want=False,f=s.score):
    z,r=f(b,S,c,soft,True);z=sum(min(x[3],300)**.7*(1 if x[1]=='hole' else .25) for x in r);return (z,r) if want else z
s.score=_sc
LAM=float(os.environ.get('LAM','.04'))
def bump(m):
    try:
        t0=time.time();b=base(m);L0=looks(b);S=s.states(b,m);T=[(idx(b,l),op) for l,op in SRC.get(m,[])];bad=set();n0=len(T);SI={q[:3]:q for q in S}
        body_=np.array(['_Body' in n for n in b.nm])[b.shn];allv=np.flatnonzero(np.isin(np.arange(len(b.V)),b.F)&~body_&~b.leg[b.vc]);
        def J(T,cut=1e9):
            apply(b,T);finish(b);u,_=untidy(b,L0)
            if LAM*u>=cut:return 1e9,u,0,[]
            c,r=s.score(b,S,b.c,b.soft,True);return c+LAM*u,u,c,r
        cur=J(T);first=cur
        while time.time()-t0<TMAX:
            q=next((x for x in sorted(cur[3],key=lambda x:-x[3]) if x[1]=='hole' and (x[0],x[2],x[4],x[5]//8,x[6]//8,2) not in bad),None)
            if q is None:break
            key,_,vi,ar,t,x,y=q;z=(key,vi,t,x//8,y//8);bad.add(next(z+(i,) for i in range(9) if z+(i,) not in bad));a,cn,fr,W,(Vm,Fm),ctr=SI[key]
            apply(b,T);finish(b);V=s.Body.skin(b,W);yaw,pit=s.VW[vi];R=s.rot(yaw,pit).T
            zb=np.full((s.HH,s.WW),-1e9);ib=np.full((s.HH,s.WW),-1);s.idras(np.ascontiguousarray((Vm-ctr)@R),Fm,0,s.HH,s.WW,s.SC,zb,ib)
            zc=np.full((s.HH,s.WW),-1e9);ic=np.full((s.HH,s.WW),-1);f=b.F[b.c==t];s.idras(np.ascontiguousarray((V-ctr)@R),f,0,s.HH,s.WW,s.SC,zc,ic)
            r=int(np.sqrt(ar))+2;Y,X_=np.mgrid[max(0,y-r):min(s.HH,y+r+1),max(0,x-r):min(s.WW,x+r+1)];d=(zb-zc)[Y,X_];ok=(ic[Y,X_]>=0)&(d>0)&(d<.14)
            if not ok.any():continue
            dep=float(d[ok].max());i=np.argmax(np.where(ok,d,-1));fc=f[ic[Y,X_].ravel()[i]];v=fc[0]
            M=np.stack([(s.Body.skin(b,W)*0)[0]]*0) if False else None
            # the rest place and direction: small moves of the three points of the face, skinned
            c0=b.V[fc].mean(0);w0=V[fc].mean(0);A=np.zeros((3,3));keep=b.V[fc].copy()
            for k in range(3):b.V[fc]=keep+np.eye(3)[k]*.01;A[:,k]=(s.Body.skin(b,W)[fc].mean(0)-w0)/.01
            b.V[fc]=keep;n=np.linalg.inv(A)@R[:,2]
            ok=False
            for amt,rad in((dep+.006,.05),(dep+.006,.09),(dep*1.5+.01,.09),(dep*1.5+.01,.14),(dep*1.3+.01,.2),(dep*2+.015,.14)):
                if amt>.14 or time.time()-t0>TMAX:break
                rr=rad+np.sqrt(ar)/s.SC;near=allv[np.linalg.norm(b.V[allv]-c0,axis=1)<rr];vv=allv[np.linalg.norm(b.V0[allv]-c0,axis=1)<rr*1.6+.02]
                N=T+[(vv,['bump',[round(float(z),3) for z in c0],round(float(rr),3),[round(float(z),4) for z in n*amt]])];j=J(N,cur[0]);
                if j[0]<cur[0]-1.5:cur,T,ok=j,N,True;break
                apply(b,T);finish(b)
        out=[[[[b.nm[i],s.runs(o[b.shn[o]==i]-b.st[i])] for i in np.unique(b.shn[o])],op] for o,op in T]
        return m,[round(x) for x in first[1:3]],[round(x) for x in cur[1:3]],out,round(time.time()-t0),[x[:5] for x in sorted(cur[3],key=lambda x:-x[3])[:4]],len(T)-n0
    except Exception:
        import traceback;return m,traceback.format_exc()[-500:],0,None,0,0,0
if __name__=='__main__':
    SRC=json.load(open(sys.argv[1]));O=sys.argv[2];R=json.load(open(O)) if os.path.exists(O) else {}
    with Pool(4) as p:
        for r in p.imap_unordered(bump,sys.argv[3:],1):
            print(r[0],r[1],'->',r[2],r[4],'bumps',r[6],[(q[0][0][-3:],q[0][1][:2],q[1][0],q[2],int(q[3])) for q in r[5] or []],flush=True)
            if r[3] is not None:R[r[0]]=r[3];json.dump(R,open(O,'w'),default=lambda x:x.item())
