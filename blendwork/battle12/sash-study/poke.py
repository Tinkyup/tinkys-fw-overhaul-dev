"""Dress pieces (LOD0, after the sash removal) lying on or under the front-torso skin: signed distance to the body."""
import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from divine import read
import armour as A
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z=zstandard.ZstdDecompressor()
S=A.bfres_shapes(Z.decompress(open('/home/claude/deliver195/native12/sash-study/after/CD_x04.bfres.zst','rb').read(),max_output_size=1<<30))
_,bp,_,bt,_=S[0]; bvh=BVHTree.FromPolygons(bp.tolist(),bt.tolist(),all_triangles=True)
nm,p,u,t,a=S[1]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])]
n=len(p); e=np.r_[t[:,[0,1]],t[:,[1,2]]]; k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
tl=lab[t[:,0]]
for c in np.unique(tl):
    vs=np.unique(t[tl==c]); P=p[vs]
    reg=(P[:,0]>-0.16)&(P[:,0]<0.18)&(P[:,1]>1.06)&(P[:,1]<1.42)&(P[:,2]>0.0)
    if reg.sum()<3: continue
    sd=[]
    for q in P[reg]:
        loc,nrm,_,d=bvh.find_nearest(Vector(q)); sd.append(d*np.sign((Vector(q)-loc).dot(nrm)))
    sd=np.array(sd)
    if (np.abs(sd)<0.006).mean()>0.5 or (sd<-0.002).mean()>0.3:
        print('comp',c,len(vs),'verts; in region',reg.sum(),'signed dist to skin min %.4f med %.4f max %.4f'%(sd.min(),np.median(sd),sd.max()),'bbox',np.round(P.min(0),3),np.round(P.max(0),3),'uv',np.round(u[vs].mean(0),3))
