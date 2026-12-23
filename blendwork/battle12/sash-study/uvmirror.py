"""Body skin under the removed sash (CD_x04 LOD0): do those skin triangles use their own texels or share them with
the mirrored (uncovered) side of the torso? Shares UV = same painted skin as the side that is already seen."""
import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
from scipy.spatial import cKDTree
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
S=A.bfres_shapes(d); nm,p,uv,t,a=S[0]; sp,st=S[1][1],S[1][3]
# sash vertices (LOD0 dress pieces) -> body vertices within 2.5 cm behind them
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n=len(sp); e=np.r_[st[:,[0,1]],st[:,[1,2]]]; k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
sv=[]
for c in np.unique(lab[st[:,0]]):
    vs=np.unique(st[lab[st[:,0]]==c]); P=sp[vs]; bb=np.array([P.min(0),P.max(0)])
    if np.abs(bb-[[-0.117,1.088,0.046],[0.169,1.496,0.138]]).max()<0.01 or np.abs(bb-[[-0.117,1.088,0.05],[0.169,1.496,0.142]]).max()<0.01: sv.append(vs)
Ps=sp[np.concatenate(sv)]
# body vertices covered: within 1.5 cm in x-y of the sash band and in front
kd=cKDTree(Ps[:,:2]); dd,_=kd.query(p[:,:2]); cov=(dd<0.012)&(p[:,2]>0.0)&(p[:,1]>1.08)&(p[:,1]<1.5)
print('body vertices under the sash band: %d'%cov.sum())
# mirror partner: vertex at (-x,y,z); compare UVs
kp=cKDTree(p); dm,im=kp.query(p[cov]*[-1,1,1])
ok=dm<0.002
same=np.linalg.norm(uv[cov][ok]-uv[im[ok]],axis=1)<1e-3
print('with a mirror partner within 2 mm: %d; of those, same UV as the mirror vertex: %d (shared texels), different UV: %d'%(ok.sum(),same.sum(),(~same).sum()))
pu=uv[cov][ok][~same]; qu=uv[im[ok]][~same]
if len(pu): print('different-UV examples (under-sash uv, mirror uv):',np.round(np.c_[pu[:5],qu[:5]],3).tolist())
mirror_cov=np.zeros(len(p),bool); mirror_cov[im[ok]]=True
print('mirror partners that are themselves under the sash: %d'%(mirror_cov&cov).sum())
