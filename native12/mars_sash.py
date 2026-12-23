"""Mars's special outfit CD_x04 without the diagonal torso sash (owner, 2026-12-23: "Ditch the sash across the
torso", "Mars special outfit", then "Do mars first").

The sash in CD_x04 is three loose strips of the personal CD_004 dress kept by the battle build (LOD0: 24 + 24 + 16
vertices, x -0.117..0.169, y 1.088..1.496, front of the chest) plus three small trim pieces of it that lie on the
skin (6 + 6 + 8 vertices in LOD0; seen as a thin dark/gold line on the abs once the strips were gone). They are
connected to nothing else. cut() makes their triangles degenerate in the index buffers of every detail level of
the dress and of the shadow model; no buffer size, offset or vertex changes. Collar, sun medallion, cape, belt,
body and every other shape stay byte for byte. Study and renders: blendwork/battle12/sash-study/,
blendwork/battle12/review-2026-12-23/sash-mars2-*.jpg.

cut() is idempotent: a model already cut has no strip left and comes back unchanged."""
import numpy as np
import armour as A
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

# Bounding boxes of the three LOD0 strips (dress, and the shadow's own copy); a piece matches within 1 cm.
REF=[np.array([[-0.117,1.088,0.046],[0.169,1.496,0.138]]),np.array([[-0.117,1.088,0.05],[0.169,1.496,0.142]]),
     np.array([[-0.071,1.088,0.062],[0.169,1.441,0.133]])]
# Trim: a piece of at most 40 vertices inside this box with every vertex within 12 mm of the LOD0 strips.
BOX=np.array([[-0.122,1.083,0.04],[0.174,1.501,0.147]])
TRIS=339   # triangles the first cut removes from the staged CD_x04 of enemyai-h7x5mije (sha256 977479ed...)

def _comps(t,n):
    e=np.r_[t[:,[0,1]],t[:,[1,2]]]
    return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1][t[:,0]]

def _live(t):
    return (t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])

def _ref(bb):
    return any(np.abs(bb-r).max()<0.01 for r in REF)

def levels(d):
    """(shape index, name, LOD, index offset, count, base vertex, positions) for every dress and shadow level."""
    out=[];base=A.pool(d)
    for i,(nm,p,tex,t,a) in enumerate(A.bfres_shapes(d)):
        if not ('_Dress__' in nm or nm.startswith('ShadowModel__')):continue
        X=p.astype(float) if nm.startswith('Shadow') else A.coords(A.vert(d,i)).astype(float)
        mesh=A.Q(d,A.sh(d,i)+24)
        for l in range(5):
            m=mesh+l*56
            try:
                if A.I(d,m+40)!=1:continue
            except Exception:break
            off=base+A.I(d,m+32);n=A.I(d,m+44);o=A.I(d,m+48)
            if n:out.append((i,nm,l,off,n,o,X))
    return out

def find(d):
    """{(shape, LOD): bool mask of sash triangles} and the LOD0 strip vertex count (0 when already cut)."""
    L=levels(d)
    i0,_,_,off,n,o,X=next(q for q in L if '_Dress__' in q[1] and q[2]==0)
    t=np.frombuffer(d,'<u2',n,off).astype(int).reshape(-1,3)+o;t=t[_live(t)];lab=_comps(t,len(X))
    keep=[np.unique(t[lab==c]) for c in np.unique(lab) if _ref(np.array([X[np.unique(t[lab==c])].min(0),X[np.unique(t[lab==c])].max(0)]))]
    if not keep:return {},0
    band=cKDTree(X[np.concatenate(keep)])
    masks={}
    for i,nm,l,off,n,o,X in L:
        idx=np.frombuffer(d,'<u2',n,off).astype(int).reshape(-1,3)+o
        live=_live(idx);tl=_comps(idx,len(X));cut=np.zeros(len(idx),bool)
        for c in np.unique(tl[live]):
            sel=(tl==c)&live;vs=np.unique(idx[sel]);bb=np.array([X[vs].min(0),X[vs].max(0)])
            if _ref(bb) or (len(vs)<=40 and (bb[0]>=BOX[0]).all() and (bb[1]<=BOX[1]).all() and band.query(X[vs])[0].max()<0.012):
                cut|=sel
        masks[(i,l)]=cut
    return masks,sum(len(v) for v in keep)

def cut(raw):
    """(new bytes, triangles removed)."""
    d=bytearray(raw);masks,_=find(raw);total=0
    for i,nm,l,off,n,o,X in levels(raw):
        m=masks.get((i,l))
        if m is None or not m.any():continue
        idx=np.frombuffer(raw,'<u2',n,off).astype(int).reshape(-1,3)
        idx[m]=idx[m][:,:1];d[off:off+2*n]=idx.ravel().astype('<u2').tobytes();total+=int(m.sum())
    return bytes(d),total

def check(before,after):
    """Asserts: same size; only the dress/shadow index buffers differ; every changed triangle is now degenerate and
    was a sash triangle; no sash or trim triangle is left; every other byte (body, collar, medallion, cape, belt,
    vertices, materials, textures) is identical. Returns the number of removed triangles."""
    assert len(before)==len(after)
    masks,_=find(before)
    diff=np.flatnonzero(np.frombuffer(before,'u1')!=np.frombuffer(after,'u1'))
    allowed=np.zeros(len(before),bool);removed=0
    for i,nm,l,off,n,o,X in levels(before):
        allowed[off:off+2*n]=True
        b=np.frombuffer(before,'<u2',n,off).reshape(-1,3);a=np.frombuffer(after,'<u2',n,off).reshape(-1,3)
        ch=(a!=b).any(1);m=masks.get((i,l),np.zeros(len(b),bool))
        assert not (ch&~m).any(),('non-sash triangle changed',nm,l)
        assert (~_live(a[m])).all(),('sash triangle left',nm,l)
        removed+=int(m.sum())
    assert allowed[diff].all(),'bytes outside the dress/shadow index buffers changed'
    left,strips=find(after)
    assert strips==0 and not any(v.any() for v in left.values()),'sash pieces still in the model'
    return removed
