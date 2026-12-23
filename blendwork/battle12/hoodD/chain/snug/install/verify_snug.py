"""Check the staged CD_x06 carries the snug shells: every chain vertex of Credna.blend (p16, rejoined, as
apply_snug.py set it) is in the built LOD0 dress, the hood (non-chain robe vertices) is unchanged from hood D, the
link gaps at rest against the original CD_006 set, and the shell move against the installed bent chain. argv: stage dir."""
import sys,json,numpy as np
sys.path.insert(0,'/home/claude/native12')
from common import decode,work
import armour as A
from scipy.spatial import cKDTree
st=work/sys.argv[1]; H='/home/claude/deliver195/native12/credna-hood/blender/'; B='/home/claude/deliver195/native12/credna-chain/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']; C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
P7=np.load(B+'p7.npz')['Credna • Hood revised|co']; P9=np.load('/home/claude/deliver195/native12/credna-snug/p16.npz')['Credna • Hood revised|co']; P9b=np.load(B+'p9.npz')['Credna • Hood revised|co']
pos={}
for i,c in enumerate(P7): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
Q=P9.copy()
for g in pos.values():
    if len(g)>1:Q[g]=Q[g].mean(0)
moved=np.linalg.norm(P9-P7,axis=1)>1e-6
print('moved vertices',moved.sum(),'all on the chain:',bool((moved<=T).all()),'chain vertices',T.sum())
def game(p): return np.c_[p[:,0],p[:,2],-p[:,1]]
d=decode((st/'Mods/romfs/Character/CD/x06/CD_x06.bfres.zst').read_bytes())
s=A.bfres_shapes(d); i=next(j for j,x in enumerate(s) if '_Dress__' in x[0])
G=s[i][1][:A.I(d,A.Q(d,A.sh(d,i)+24)+56+48)].astype(float); kd=cKDTree(G)
dc,_=kd.query(game(Q[T])); dh,_=kd.query(game(Q[~T]))
print('chain vertices found in the built LOD0 dress: max distance %.6f m'%dc.max())
print('hood (non-chain) vertices at their hood D place: max distance %.6f m'%dh.max(),'; largest difference from installed hood D (p7) %.2e m'%np.abs(Q[~T]-P7[~T]).max())
# built positions for the chain (nearest), back to blender axes
_,ii=kd.query(game(Q[T])); BQ=G[ii]; BQ=np.c_[BQ[:,0],-BQ[:,2],BQ[:,1]]
V=(Og@C.T)[T]; lab=L[T]; ks=np.unique(lab)
pairs=[]
for a_,k in enumerate(ks):
    for b in ks[a_+1:]:
        dd,_=cKDTree(V[lab==b]).query(V[lab==k])
        if dd.min()<0.005: pairs.append((k,b,dd.min()))
lg=[abs(cKDTree(BQ[lab==b]).query(BQ[lab==k])[0].min()-d0) for k,b,d0 in pairs]
print('link pairs %d (touching in the original); largest gap change against the original %.5f m'%(len(pairs),max(lg)))
for k in (104,106,58,59):
    m=lab==k; print('tassel %d length: original %.4f m, built %.4f m'%(k,np.ptp(V[m][:,2]),np.ptp(BQ[m][:,2])))
Q9=P9b.copy()
for g in pos.values():
    if len(g)>1:Q9[g]=Q9[g].mean(0)
sh=np.linalg.norm(Q-Q9,axis=1)
for k in (117,118,111,112):
    m=L==k; print('shell %d moved against the installed bent chain: mean %.4f m, max %.4f m'%(k,sh[m].mean(),sh[m].max()))
A=np.load('/home/claude/deliver195/native12/credna-snug/after.npz')['Credna • Original • CD_006_Dress|co']
print('Credna.blend robe equals the rejoined p16: max %.2e m'%np.abs(A-Q).max())
