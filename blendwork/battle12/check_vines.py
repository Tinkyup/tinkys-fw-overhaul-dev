"""Check Kalla's garlands against the exported outfit in the Blender motion samples.

Pass the CD_x07 export folder and the cloth matrix archive after --.
"""
import json
from pathlib import Path
import sys
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kalla_vines import design


def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)


def verify(root, motion):
    pieces = json.loads((root/'parts.json').read_text())
    with np.load(motion,allow_pickle=False) as data:
        bones = list(data['bones'])
        keys, matrices = data['keys'], data['M']
    assert len(keys) == len(matrices) and keys[0]=='bind'
    assert all(any(k.startswith(name) for k in keys) for name in ('IdleLoop','IdleDStart','AttackS1','AttackS2','AttackSC'))

    def load(j):
        with np.load(root/f'{j}.0.npz',allow_pickle=False) as z:
            p,f,i,w = [z[k] for k in ('p','f','i','w')]
        names = pieces[j]['groups']
        weights = np.zeros((len(p),len(names)))
        np.add.at(weights,(np.arange(len(p))[:,None],i),w)
        return p,f,weights

    def pose(j,p,w):
        used = w.max(0)>0
        indices = [bones.index(g) for g,u in zip(pieces[j]['groups'],used,strict=True) if u]
        return np.einsum('ekij,nk,nj->eni',matrices[:,indices],w[:,used],
                         np.c_[p,np.ones(len(p))],optimize=True)[:,:,:3].astype('f')

    xyz, faces, count = [], [], 0
    for k in range(6):
        p,f,w = load(k)
        xyz.append(pose(k,p,w))
        faces.append(f+count)
        count += len(p)
    base = np.hstack(xyz)
    outfit = np.vstack(faces)
    edge = len(outfit)-len(f)
    assert len(f)==926
    # Match every exported corner after the atlas seam splits.
    pts,tri,uv,idx,w,labels = design(p,f,w)
    p,f,weights = load(6)
    assert np.allclose(p[f],pts[tri],atol=1e-6)
    v = np.zeros((len(pts),weights.shape[1]))
    np.add.at(v,(np.arange(len(v))[:,None],idx),w)
    assert np.allclose(weights[f],v[tri],atol=1e-6)
    trim = pose(6,p,weights)
    shells = [tag for tag,start,end in labels for _ in range(end-start)]
    assert len(shells)==len(f)
    for n,key in enumerate(keys):
        a = tree(base[n],outfit)
        b = tree(trim[n],f)
        for x,y in a.overlap(b):
            # Only the four fasteners pierce the flounce.
            assert x>=edge and shells[y][0]=='clasp',(key,x,shells[y])
        for x,y in b.overlap(b):
            if x>=y or set(tri[x]) & set(tri[y]):
                continue
            u,r = shells[x],shells[y]
            assert u[1]==r[1] and u!=r,(key,u,r)
            if r[0]=='leaf':
                assert u[0]=='vine' and u[2]==r[2],(key,u,r)
            else:
                assert u[0]=='vine' or (u[0]=='clasp' and r[0]=='bud'),(key,u,r)
        # The six added faces span the previous notch beneath the ruffle.
        patch = tree(base[n],outfit[-6:])
        assert not patch.overlap(tree(base[n],outfit[:edge])),key
    print('Garlands and flounce seam verified across',len(keys),'samples')


if __name__=='__main__':
    verify(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
