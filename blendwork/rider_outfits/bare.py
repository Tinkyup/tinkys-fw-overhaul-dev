"""No bare hips: python3 bare.py MODELS_DIR CD_... prints the share of skin seen from outside round the seat (heights .80 to .98) of the rider version and of the normal outfit"""
import sys
import numpy as np
from rideredit import Edit
Y=np.arange(.80,.99,.02)
def seen(path,m):
    """by height: which share of the directions round the middle shows skin first, from outside"""
    e=Edit(m,path);N=48;R=np.full((len(Y),N),-1.);S=np.zeros((len(Y),N),bool);k=11;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[(np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)>1e-9)&(e.on(n,r'Arm|Hand|Finger|Wrist|Elbow|Mant|Cape')[f]<.3).all(1)];p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);i=((p[:,1]-Y[0])/.02).round().astype(int);z=(i>=0)&(i<len(Y));p,i=p[z],i[z];r=np.hypot(p[:,0],p[:,2]);a=(np.degrees(np.arctan2(p[:,0],p[:,2]))%360/(360/N)).astype(int)%N
        M=np.full(R.shape,-1.);np.maximum.at(M,(i,a),r);b=M>R+(.002 if 'Body' in n else -.002);R=np.where(b,M,R);S[b]='Body' in n
    return S.mean(1)
def go(a):
    try:return a[1],seen(f'{a[0]}/{a[1]}.zst',a[1]),seen(None,a[1])
    except Exception as x:return a[1],None,x
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for m,a,b in p.imap(go,[(sys.argv[1],m) for m in sys.argv[2:]]):
            if a is None:print(m,repr(b));continue
            if a.max()>.15:print(m,'rider',(a*100).astype(int),'normal',(b*100).astype(int))
