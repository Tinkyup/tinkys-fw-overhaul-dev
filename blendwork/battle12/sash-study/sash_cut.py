"""Study (owner 2026-12-23 05:07Z "Ditch the sash across the torso" + "Mars special outfit"): Mars's special
outfit CD_x04 from the staged stage (latest.txt, read-only). The diagonal torso sash is three loose strips of
the personal dress kept in CD_x04 (LOD0: 24 + 24 + 16 vertices, x -0.117..0.169, y 1.088..1.496, front of the
chest). For every LOD of the dress and of the shadow model, the connected pieces whose bounding box matches a
LOD0 strip within 1 cm are made degenerate in the index buffer (no buffer size or offset changes).
Also checks the body under the sash for holes (rays from the sash toward the body).
--write writes after/CD_x04.bfres.zst; before/ always gets the staged copy."""
import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from pathlib import Path
from divine import read,path,work
import armour as A
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S=Path(__file__).parent
stage=(work/'latest.txt').read_text().strip(); mods=work/stage/'Mods'
d=bytearray(read(mods,path('x04','bfres'))); print('stage',stage)
(S/'before').mkdir(exist_ok=True); (S/'after').mkdir(exist_ok=True)
(S/'before/CD_x04.bfres.zst').write_bytes(zstandard.ZstdCompressor(level=3).compress(bytes(d)))
def comps(t,n):
    e=np.r_[t[:,[0,1]],t[:,[1,2]]]
    k,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
    return lab[t[:,0]]
REF=[np.array([[-0.117,1.088,0.046],[0.169,1.496,0.138]]),np.array([[-0.117,1.088,0.05],[0.169,1.496,0.142]]),np.array([[-0.071,1.088,0.062],[0.169,1.441,0.133]])]
shapes=A.bfres_shapes(d); base=A.pool(d); total=0; sashpts=None
from scipy.spatial import cKDTree
# LOD0 sash vertices (the three strips), used to find the sash's own small trim pieces lying in the same band
_nm,_p,_u,_t,_a=next(x for x in shapes if '_Dress__' in x[0]); _t=_t[(_t[:,0]!=_t[:,1])&(_t[:,1]!=_t[:,2])]
_l=comps(_t,len(_p)); _keep=[]
for c in np.unique(_l):
    vs=np.unique(_t[_l==c]); bb=np.array([_p[vs].min(0),_p[vs].max(0)])
    if any(np.abs(bb-r).max()<0.01 for r in REF): _keep.append(vs)
BAND=cKDTree(_p[np.concatenate(_keep)]); BOX=np.array([[-0.122,1.083,0.04],[0.174,1.501,0.147]])
for i,(nm,p,tex,t,a) in enumerate(shapes):
    if not ('_Dress' in nm or nm.startswith('Shadow')): continue
    X=A.coords(A.vert(d,i)).astype(float) if not nm.startswith("Shadow") else p.astype(float)
    mesh=A.Q(d,A.sh(d,i)+24)
    for l in range(5):
        m=mesh+l*56
        try:
            if A.I(d,m+40)!=1: continue
        except Exception: break
        off=base+A.I(d,m+32); n=A.I(d,m+44); o=A.I(d,m+48)
        if n==0: continue
        idx=np.frombuffer(d,'<u2',n,off).astype(int).reshape(-1,3)+o
        if nm.startswith("Shadow") and l==0: print("   shadow LOD0 index matches bfres_shapes:",np.array_equal(idx,t))
        tl=comps(idx,len(X)); cut=np.zeros(len(idx),bool); found=[]
        for c in np.unique(tl):
            vs=np.unique(idx[tl==c]); bb=np.array([X[vs].min(0),X[vs].max(0)])
            hitref=False
            for r in REF:
                if np.abs(bb-r).max()<0.01: cut|=tl==c; found.append((len(vs),int((tl==c).sum()))); hitref=True; break
            if not hitref and len(vs)<=40 and (bb[0]>=BOX[0]).all() and (bb[1]<=BOX[1]).all() and BAND.query(X[vs])[0].max()<0.012:
                cut|=tl==c; found.append(('trim',len(vs),int((tl==c).sum()),np.round(bb,3).tolist()))
        if l==0 and '_Dress__' in nm: sashpts=X[np.unique(idx[cut])]
        print('shape %d %s LOD %d: %d triangles; sash pieces (verts, tris) %s'%(i,nm,l,len(idx),found))
        if '--write' in sys.argv and cut.any():
            new=idx-o; new[cut]=new[cut][:,:1]
            d[off:off+2*n]=new.ravel().astype('<u2').tobytes(); total+=cut.sum()
# body under the sash: ray from each sash vertex straight back (-z) to the body (shape 0, LOD0)
nm,p,tex,t,a=shapes[0]
tri=p[t]; miss=0; dist=[]
for q in sashpts:
    o_=q; dvec=np.array([0,0,-1.])
    e1=tri[:,1]-tri[:,0]; e2=tri[:,2]-tri[:,0]; h=np.cross(dvec,e2); aa=(e1*h).sum(1); ok=np.abs(aa)>1e-12
    f=np.where(ok,1/np.where(ok,aa,1),0); s_=o_-tri[:,0]; u=f*(s_*h).sum(1); qv=np.cross(s_,e1); v=f*(qv@dvec); tt=f*(qv*e2).sum(1)
    hit=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>0)
    if hit.any(): dist.append(tt[hit].min())
    else: miss+=1
print('body under the sash: %d of %d sash vertices have body skin straight behind, %d miss; skin gap min %.4f median %.4f max %.4f m'%(len(sashpts)-miss,len(sashpts),miss,min(dist),np.median(dist),max(dist)))
if '--write' in sys.argv:
    (S/'after/CD_x04.bfres.zst').write_bytes(zstandard.ZstdCompressor(level=3).compress(bytes(d))); print('degenerated',total,'triangles; wrote after/')
