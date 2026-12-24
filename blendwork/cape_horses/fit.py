"""Settings per body: python3 fit.py BASE.pkl OUT.pkl. Tries lateral limit Z (degrees, 0 = none), joint radius R and collider raise U on three armours."""
import itertools
from survey import *
import os
HIPS={'Jnt_C_Hip':(.30,.06,1),'Loc_C_HipCol':(.37,.08,1),'Jnt_L_Hip':(.22,.3,0),'Jnt_R_Hip':(.22,-.3,0)}
def raised(u):return {k:[r+u,l,a] for k,(r,l,a) in HIPS.items()} if u else None
def tuner(Z,R,Y=0):
    def f(c,gs):
        m=np.isin(c.gid,gs)&(c.par>=0);c.cap[m]=True;c.rad[m]=np.maximum(c.rad[m],R)
        for g in gs:c.mnt[g]=True;c.nocol[g]=False
        if Z:
            q=m&~c.zl;c.zl[q]=True;c.zlo[q]=-Z;c.zhi[q]=Z
        if Y:
            q=m&c.yl;c.ylo[q]=np.minimum(c.ylo[q],-abs(Y))
            if Y<0:c.yhi[q]=np.maximum(c.yhi[q],-Y)
    return f
CONF=[(Z,R,U) for Z in(0,6,10,16) for R in(.04,.07) for U in(0,.03,.06)]
if os.environ.get('CONF'):CONF=eval(os.environ['CONF'])
ARMF=('CD_290','CD_291','CD_298')
def one(t):
    m,rows=t;o={}
    for (arm,(sex,a,w,h,u)) in rows:
        for cn in CLIPS:
            s=aset(a+'_'+w,cn)
            if s:
                for cf in CONF:
                    x=case(m,h,arm,s,cn,mcol=raised(cf[2]),tune=tuner(*cf[:2],*cf[3:]))
                    if x is not None:o[arm,cn,cf]=np.mean(x,0)
    return m,o
if __name__=='__main__':
    P,R=pickle.load(open(sys.argv[1],'rb'));b=collections.defaultdict(float)
    for k,r in R.items():
        for v in r.values():b[k[0]]=max(b[k[0]],np.mean([x[0] for x in v]))
    bs=[m for m in b if b[m]>=3];T=[]
    for m in bs:
        q=[(k[1],P[k]) for k in P if k[0]==m];s=[x for x in q if x[0] in ARMF] or q[:2];T.append((m,s))
    if len(sys.argv)>3:T=[t for t in T if re.search(sys.argv[3],t[0])]
    print(len(T),'bodies')
    with Pool(4) as p:pickle.dump(dict(p.imap_unordered(one,T)),open(sys.argv[2],'wb'))
    print('done')
