"""Option cords for Kalla's upper back, preview only."""
import sys; sys.path[:0]=['/home/claude/blendwork/battle12']
import numpy as np; from pathlib import Path; from scipy.spatial import cKDTree
import kalla_abce as A; from kalla_silhouette import shells
SRC=Path('/home/claude/deliver195/native12/kalla-hem/export/CD_x07'); MOT=Path('/home/claude/deliver195/native12/battle12/credna-review/kmotion2.npz'); O=Path('/home/claude/deliver195/native12/kalla-backopt')
A.SRC=SRC; m,parts=A.load(SRC,MOT)
p4,f4,W4=parts[4]['p'].astype(float),parts[4]['f'],parts[4]['W']; g4=shells(p4,f4)[f4[:,0]]
p1,W1=parts[1]['p'].astype(float),parts[1]['W']
collar=np.unique(f4[np.isin(g4,[3,24,30])]); Tc=cKDTree(p4[collar]); Tb=cKDTree(p1)
lace=np.unique(f4[g4==16]); q=p4[lace]; ax=np.linalg.svd(q-q.mean(0))[2][0]; d=(q-q.mean(0))-np.outer((q-q.mean(0))@ax,ax)
print('existing lace radius mm %.2f'%(np.median(np.linalg.norm(d,axis=1))*1000))
LACEUV=parts[4]['uv'][lace[0]]; GOLDUV=np.load('/home/claude/deliver195/native12/kalla-hem/data.npz')['uv'][0]
def wat(T,P,W,idx,x):
    dd,i=T.query(x,4); w=1/(dd+1e-4); w/=w.sum(); return (w[:,None]*W[idx[i]]).sum(0)
def cord(a,b,R,sag,n=24,k=6):
    a,b=np.array(a),np.array(b); t=np.linspace(0,1,n); c=a+(b-a)*t[:,None]; c[:,1]-=sag*np.sin(np.pi*t)
    tang=np.gradient(c,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]; r1=np.cross(tang,[0,0,1.]); r1/=np.linalg.norm(r1,axis=1)[:,None]; r2=np.cross(tang,r1)
    an=2*np.pi*np.arange(k)/k; P=(c[:,None]+R*(np.cos(an)[None,:,None]*r1[:,None]+np.sin(an)[None,:,None]*r2[:,None])).reshape(-1,3)
    F=[]
    for i in range(n-1):
        for j in range(k):
            a0,a1,b0,b1=i*k+j,i*k+(j+1)%k,(i+1)*k+j,(i+1)*k+(j+1)%k; F+=[[a0,b0,a1],[a1,b0,b1]]
    Wa=wat(Tc,p4,W4,collar,a); Wb=wat(Tb,p1,W1,np.arange(len(p1)),b); s=t*t*(3-2*t)
    W=np.repeat((1-s)[:,None]*Wa+s[:,None]*Wb,k,0)
    return P,np.array(F),W
def save(name,cords,uv):
    P,F,W=[],[],[]; n=0
    for c in cords: P.append(c[0]); F.append(c[1]+n); W.append(c[2]); n+=len(c[0])
    P,F,W=np.vstack(P),np.vstack(F),np.vstack(W)
    posed=np.einsum('ekij,nk,nj->eni',m['M'],W,np.c_[P,np.ones(len(P))],optimize=True)[:,:,:3]
    np.savez(O/f'{name}.npz',p=posed.astype('f4'),rest=P,f=F,uv=np.tile(uv,(len(P),1)),keys=np.array([str(x) for x in m['keys']]))
    print(name,'triangles',len(F))
# (b) short cords re-run like the original: from their collar ends, crossing the centre, into the bodice top edge on the far side
save('b',[cord((-.112,1.296,-.145),(.04,1.207,-.080),.0016,.012),cord((.112,1.296,-.145),(-.04,1.207,-.080),.0016,.012)],LACEUV)
# (d) one gold cord from under the gold heart to the bodice V
save('d',[cord((0,1.262,-.118),(0,1.162,-.075),.0018,0)],GOLDUV)
