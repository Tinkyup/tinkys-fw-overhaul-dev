"""thin.py DIR CD... : is any leg thinner than the unit's body type? The outermost thing drawn on the leg, in 24 directions at 14 heights, against the bare leg of the body type"""
import sys,numpy as np
from rideredit import Edit
from legfit import axis,skin,B
from multiprocessing import Pool
Y=np.arange(.20,.84,.04)
def go(c):
    e=Edit(c,None if sys.argv[1]=='-' else f'{sys.argv[1]}/{c}.zst');R=np.zeros((len(Y),2,24));u=np.stack(np.meshgrid(*[np.arange(8)]*2),-1).reshape(-1,2)/7.;u=u[u.sum(1)<=1.001];u=np.c_[u,1-u.sum(1)]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Gradation' in n:continue
        F=e.faces(n,0);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])];P=q['P0'];T=P[F];F=T[(T[:,:,1].max(1)>.17)&(T[:,:,1].min(1)<.86)]
        if not len(F):continue
        S=np.einsum('ij,fjk->fik',u,F).reshape(-1,3);k=np.round((S[:,1]-.20)/.04).astype(int);ok=(k>=0)&(k<len(Y))&(np.abs(S[:,1]-(.20+.04*k))<.012);S=S[ok];k=k[ok]
        A=np.array([axis(e,y) for y in Y]);s=(S[:,0]<0).astype(int);x=np.abs(S[:,0])-A[k][:,0];z=S[:,2]-A[k][:,1];a=(np.degrees(np.arctan2(x,z))%360/15).astype(int)%24;np.maximum.at(R,(k,s,a),np.hypot(x,z))
    kind=B['kind'][c];D=np.array([[skin(kind,np.full(24,y),np.arange(24)*15+7.5) for s in(0,1)] for y in Y]);d=R-D;r=[]
    d=d[:,:,1:12] if 0 else d
    for i,y in enumerate(Y):
        m=d[i][R[i]>0]
        bad=(d[i]<-.006)&(R[i]>0);
        if bad.sum()>=8:r.append((round(float(y),2),int(bad.sum()),round(float(np.median(d[i][bad]))*1000)))
    return c,kind,r
if __name__=='__main__':
    with Pool(3) as p:
        for c,k,r in p.imap(go,sys.argv[2:]):
            if r:print(c,k,r)
