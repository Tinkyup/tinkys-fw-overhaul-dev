"""Body (shape 0, LOD0) of the staged CD_x04: open edges along the former sash path, and the gap from each
open-edge vertex there to the nearest open-edge vertex of a different body piece."""
import sys,numpy as np,zstandard,collections
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=zstandard.ZstdDecompressor().decompress(open('/home/claude/deliver195/native12/sash-study/before/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30)
nm,p,tex,t,a=A.bfres_shapes(d)[0]
n=len(p); e=np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1)
cnt=collections.Counter(map(tuple,e)); bnd=np.array([k for k,v in cnt.items() if v==1])
k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
bv=np.unique(bnd)
A0=np.array([-0.117,1.496]); B0=np.array([0.169,1.088]); dv=B0-A0
P=p[bv]; s=np.clip(((P[:,:2]-A0)@dv)/(dv@dv),0,1); dist=np.linalg.norm(P[:,:2]-(A0+s[:,None]*dv),axis=1)
near=bv[(dist<0.03)&(P[:,2]>0.03)]
print('open-edge vertices on the body within 3 cm of the sash line (front):',len(near),'pieces',sorted(collections.Counter(lab[near]).items()))
gaps=[]
for v in near:
    other=bv[lab[bv]!=lab[v]]
    dd=np.linalg.norm(p[other]-p[v],axis=1); gaps.append(dd.min())
gaps=np.array(gaps); print('gap to the nearest open edge of another piece: min %.4f median %.4f max %.4f m; same position (<0.1 mm): %d'%(gaps.min(),np.median(gaps),gaps.max(),(gaps<1e-4).sum()))
# same-position pairs mean a split seam (normals/UV seam), not a crack
uvd=[]
for v,g in zip(near,gaps):
    pass
np.save('/home/claude/deliver195/native12/sash-study/crack_near.npy',near)
# distance from each open-edge vertex near the line to the nearest open edge segment of another piece
segs=bnd
def segdist(q,a_,b_):
    ab=b_-a_; s=np.clip(((q-a_)*ab).sum(1)/np.maximum((ab*ab).sum(1),1e-12),0,1); return np.linalg.norm(a_+s[:,None]*ab-q,axis=1),s
rows=[]
for v,g in zip(near,gaps):
    m=(lab[segs[:,0]]!=lab[v]); dd,ss=segdist(p[v],p[segs[m,0]],p[segs[m,1]])
    rows.append((dd.min(),g,v,lab[v],np.round(p[v],3)))
for r in sorted(rows,key=lambda r:-r[0])[:20]: print('vertex %d piece %d at %s: to other piece open edge %.4f m, to its nearest open vertex %.4f m'%(r[2],r[3],r[4],r[0],r[1]))
