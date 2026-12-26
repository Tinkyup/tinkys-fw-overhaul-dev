"""Is the hip and the leg closed all round, wherever the normal outfit has something there? python3 covered.py MODELS_DIR CD_... prints the share of open places by height"""
import sys
import numpy as np
from rideredit import Edit,Body
from legfit import skin,B
BINS=(np.arange(.56,1.10,.02),24)
def shell(path,m):
    """what lies round the leg (below the crotch) and round the hip: True where some face does. (heights, sides, directions)"""
    b=Body(m,path);b.prep();X=np.stack([b.W0[b.ix['Jnt_L_'+k]][:3,3] for k in('Foot','Leg2','Leg1')]);V=b.V;f=b.F;f=f[np.linalg.norm(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]),axis=1)>1e-9]
    bn=np.array(b.name)[b.sl];arm=(b.Wt*np.array([any(t in q for t in('Arm','Hand','Finger','Wrist','Elbow','Mant','Cape')) for q in bn])[b.I]).sum(1);f=f[(arm[f]<.3).all(1)];y=V[f][:,:,1];f=f[(y.max(1)>.54)&(y.min(1)<1.12)]
    k=9;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];S=np.einsum('ij,fjk->fik',g,V[f]).reshape(-1,3);H,N=BINS;O=np.zeros((len(H),2,N),bool);i=((S[:,1]-H[0])/.02).round().astype(int);ok=(i>=0)&(i<len(H));S,i=S[ok],i[ok]
    for s,sd in enumerate((1,-1)):
        lo=S[:,1]<.84;cx=np.where(lo,np.interp(S[:,1],X[:,1],X[:,0]),0);cz=np.where(lo,np.interp(S[:,1],X[:,1],X[:,2]),0.);x=S[:,0]*sd-cx;z=S[:,2]-cz;k=(S[:,0]*sd>-.005)&(np.hypot(x,z)<.30)&(np.hypot(x,z)>.03);a=(np.degrees(np.arctan2(x,z))%360/(360/N)).astype(int)%N;O[i[k],s,a[k]]=True
    return O
def open_(path,m):
    A,B_=shell(path,m),shell(None,m);H,N=BINS;need=B_.copy();need[H>=.84][:,:,N//2:]=False
    lost=need&~A
    for s in(0,1):lost[H>=.84,s,N//2:]=False
    return lost.sum((1,2))/np.maximum(need.sum((1,2)),1)
def go(a):
    try:return a[1],open_(f'{a[0]}/{a[1]}.zst',a[1])
    except Exception as x:return a[1],repr(x)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for m,o in p.imap(go,[(sys.argv[1],m) for m in sys.argv[2:]]):print(m,o if isinstance(o,str) else ' '.join('%2d'%round(100*x) for x in o))
