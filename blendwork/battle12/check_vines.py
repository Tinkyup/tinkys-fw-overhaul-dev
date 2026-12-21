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
    xyz_faces = faces
    outfit = np.vstack(faces)
    edge = len(outfit)-len(f)
    assert len(f)==926
    # Match every exported corner after the atlas seam splits.
    pts,tri,uv,idx,w,labels = design(p,f,w)
    p,f,weights = load(6)
    assert np.allclose(p[f],pts[tri],atol=1e-6)
    with np.load(root/'6.0.npz',allow_pickle=False) as data:
        assert np.allclose(data['uv'][f],uv,atol=1e-6)
    assert pieces[6]['source']=='007' and pieces[6]['material']=='Kalla • Personal details'
    v = np.zeros((len(pts),weights.shape[1]))
    np.add.at(v,(np.arange(len(v))[:,None],idx),w)
    assert np.allclose(weights[f],v[tri],atol=1e-6)
    trim = pose(6,p,weights)
    shells = [tag for tag,start,end in labels for _ in range(end-start)]
    assert len(shells)==len(f)
    rows = {(side, high): [] for side in (-1,1) for high in (False,True)}
    for tag,_,_ in labels:
        if tag[0]=='leaf':
            _,side,high,j = tag
            rows[side,high].append(j)
    assert rows == {(-1,True): list(range(10)), (1,True): [],
                    (-1,False): list(range(11)), (1,False): list(range(11))}
    # Measure the row where the blades are widest. The old gaps were
    # hidden by evenly staggered tips and by the camera in front views.
    for side,high in [(-1,True),(-1,False),(1,False)]:
        blades = [pts[np.unique(tri[start:end])].reshape(10,8,3)[5].mean(0)
                  for tag,start,end in labels if tag[:3]==('leaf',side,high)]
        x,_,z = np.array(blades).T
        gaps = np.diff(np.degrees(np.arctan2(x,z)))
        print('Blade intervals in degrees',side,high,gaps.round(1))
        assert gaps.min()>0 and gaps.max()/gaps.min() < (1.35 if side>0 else 1.65)
    assert pieces[7]['object']=='Kalla • Apsaras hip jewels'
    hp,hf,hw = load(7)
    hips = pose(7,hp,hw)
    assert len(hf)==1044+4*12
    with np.load(root/'1.0.npz',allow_pickle=False) as dress:
        waist = dress['uv'][dress['f']].mean(1)*2048
        belt = np.flatnonzero((waist[:,0]>1000)&(waist[:,0]<1195)&
                              (waist[:,1]>1210)&(waist[:,1]<1360))
    with np.load(root/'0.0.npz',allow_pickle=False) as body:
        seats = set(belt+len(body['f']))
    crown, = [(start,end) for tag,start,end in labels if tag[0]=='crown']
    assert crown[1]-crown[0]==366
    # The class outfit's own plates cross its skirt in all 220 samples, by 237
    # face pairs at rest. Kalla's plates stay clear at rest and in every idle
    # loop. Bow and entry poses may touch the skirt, always by less than that.
    # Three deep draws also press the front frame against the waist ties.
    skirt = range(len(xyz_faces[0]), len(xyz_faces[0])+len(xyz_faces[1]))
    ties = range(sum(map(len,xyz_faces[:4])), sum(map(len,xyz_faces[:5])))
    draws = {'AttackSC_138','AttackSC_144','AttackSC_162'}
    touched = {}
    joints = {('vine','stay'), ('rail','stay'), ('rail','clasp'),
              ('stay','clasp'), ('clasp','bud'), ('rail','bud')}
    for n,key in enumerate(keys):
        a = tree(base[n],outfit)
        b = tree(trim[n],f)
        jewels = tree(hips[n],hf[:1044])
        mounts = tree(hips[n],hf[1044:])
        assert not b.overlap(jewels), (key,'hip panel in garlands')
        contact = [x for x,_ in a.overlap(jewels)]
        on_skirt = sum(x in skirt for x in contact)
        on_ties = sum(x in ties for x in contact)
        assert on_skirt+on_ties==len(contact), (key,'hip panel in body or arm')
        assert on_skirt<237, (key,'hip panel in skirt',on_skirt)
        assert not on_ties or str(key) in draws, (key,'hip panel in ties',on_ties)
        if contact:
            assert not str(key).startswith(('bind','IdleLoop','IdleDLoop')), (key,'hip panel at rest')
            touched[str(key)] = len(contact)
        anchors = a.overlap(mounts)
        assert all(x in seats for x,y in anchors), (key,'mount outside belt',anchors[:4])
        assert {y//12 for x,y in anchors}==set(range(4)), (key,'belt attachment')
        assert {y//12 for x,y in jewels.overlap(mounts)}==set(range(4)), (key,'plate attachment')
        for x,y in a.overlap(b):
            # Only the four clasp posts and five upper pins pierce the flounce.
            assert x>=edge and shells[y][0] in ('clasp','pin'),(key,x,shells[y])
        mounted = set()
        for x,y in b.overlap(b):
            if x>=y or set(tri[x]) & set(tri[y]):
                continue
            u,r = shells[x],shells[y]
            assert u[1]==r[1] and u!=r,(key,u,r)
            if r[0]=='leaf':
                if r[2]:
                    assert u[0]=='crown',(key,u,r)
                else:
                    assert u[0]=='vine' or (u[0]=='stay' and r[3]==u[2]%11),(key,u,r)
                mounted.add(r)
            elif r[0]=='pin':
                assert u[0]=='crown' or (u[0]=='leaf' and u[2] and u[3]==r[2]),(key,u,r)
            else:
                assert (u[0],r[0]) in joints,(key,u,r)
        assert len(mounted)==32,(key,len(mounted))
        # The six added faces span the previous notch beneath the ruffle.
        patch = tree(base[n],outfit[-6:])
        assert not patch.overlap(tree(base[n],outfit[:edge])),key
    print('Hip panels touch the skirt or ties in',len(touched),'of',len(keys),'samples, at most',max(touched.values(),default=0),'face pairs')
    print('Garlands and flounce seam verified across',len(keys),'samples')


if __name__=='__main__':
    verify(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
