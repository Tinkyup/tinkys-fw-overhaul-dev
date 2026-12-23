"""Verify Kalla's back fittings on exported vertices and sampled game poses."""
from pathlib import Path
import sys
import json
import numpy as np
from mathutils.bvhtree import BVHTree


def tree(points, faces):
    ids=np.unique(faces)
    return BVHTree.FromPolygons(points[ids].tolist(),np.searchsorted(ids,faces).tolist(),all_triangles=True)


def verify(root, motion, source):
    z=dict(np.load(source,allow_pickle=False))
    # kalla_openback.py removed the center drop (4542) and the four side ties.
    gone=np.array(json.loads((Path(__file__).resolve().parent/'kalla_openback.json').read_text())['src'])
    with np.load(root/'4.0.npz',allow_pickle=False) as a:
        present=np.isin(gone,a['src'])
    assert present.all() or not present.any()
    GONE=set()
    if not present.any():
        keepv=~np.isin(z['src'],gone); keepf=keepv[z['f']].all(1)
        assert np.array_equal(keepf,keepv[z['f']].any(1))
        GONE={int(g) for g in np.unique(z['g'][~keepv])}
        assert GONE=={1245,1408,2513,2659,4542},GONE
        remap=np.full(len(keepv),-1); remap[keepv]=np.arange(keepv.sum())
        for k in ('p','g','src','uv','w','names'): z[k]=z[k][keepv]
        z['f']=remap[z['f'][keepf]]
    parts=json.loads((root/'parts.json').read_text())
    with np.load(motion,allow_pickle=False) as poses:
        matrices,keys,bones=poses['M'],poses['keys'],list(poses['bones'])
    assert len(parts)==7 and keys[0]=='bind'
    points=[]
    faces=[]
    tags=[]
    offset=0
    for j,part in enumerate(parts):
        with np.load(root/f'{j}.0.npz',allow_pickle=False) as a:
            p,i,w,f,src=[a[k] for k in ('p','i','w','f','src')]
        idx=np.array([bones.index(g) if g in bones else -1 for g in part['groups']])[i]
        assert not ((idx<0)&(w>0)).any()
        b=np.zeros((len(p),len(bones)))
        np.add.at(b,(np.arange(len(p))[:,None],idx),w)
        sel=b.max(0)>0
        v=np.einsum('ekij,nk,nj->eni',matrices[:,sel],b[:,sel],
                    np.c_[p,np.ones(len(p))],optimize=True)[:,:,:3].astype('f')
        if j==4:
            lookup={s:i for i,s in enumerate(src)}
            seq=np.array([lookup[s] for s in z['src']])
            added=np.isin(src,z['src'])
            assert np.array_equal(added[f].all(1),added[f].any(1))
            assert np.array_equal(f[added[f[:,0]]],seq[z['f']])
            if not np.allclose(p[seq],z['p'],rtol=0,atol=1e-6):
                # kalla_fans.py put the scrolls back to their CD_007 form and weights. The joints
                # below belong to the refitted scrolls, so only the form is checked here.
                from battle_fit12 import archive,B
                assert np.allclose(p[seq],B.bfres_shapes(archive('007'))[1][1][z['src']],rtol=0,atol=1e-6)
                print('Collar scrolls match CD_007 on',len(seq),'vertices')
                return
            f=f[~added[f[:,0]]]
            # Identify original fan faces at the two new scroll seams.
            rootpos=np.array([p[lookup[10697]],p[lookup[10724]]])
            near=(np.linalg.norm(p[:,None]-rootpos,axis=2).min(1)<.047)
            fan=np.isin(src,np.load(Path(source).parent.parent/'trainfit/shape.npz')['src'])
            seams=set(offset+np.flatnonzero(near & fan))

            back=v[:,seq]
        points.append(v)
        faces.append(f+offset)
        tags.extend([j]*len(f))
        offset+=len(p)

    ff=z['f']
    groups=z['g'][ff[:,0]]
    rest=np.vstack(faces)
    tags=np.array(tags)
    # Each stud, clasp, scroll, and tie must stay mounted. Side ties and
    # the tip of the center drop are sewn into the upper back of the bodice.
    joints=[(3916,4542),(4839,3916,4542),(3018,3916,4542),(5624,3916,4542),
            (3018,2598,1414),(5624,6445,7534),(2598,1414),(6445,7534),
            (1324,1414),(8483,7534),(1245,1414),(2659,7534),(1245,4542),
            (2659,4542),(1408,1414),(2513,7534)]
    joints.extend((a,1414) for a in [1688,1872,2013,2261])
    joints.extend((a,7534) for a in [7547,7859,8124,8361])
    # Without the drop and the ties, the joints between the pieces that stay remain.
    # A piece that only touched the drop must stay within 4 mm of the pieces that remain.
    near=[(pair[0],)+tuple(s for s in pair[1:] if s not in GONE) for pair in joints if pair[0] not in GONE and GONE.intersection(pair[1:])]
    near=[pair for pair in near if len(pair)>1]
    joints=[pair for pair in joints if not GONE.intersection(pair)]
    gap={pair:0. for pair in near}
    split={s:ff[np.isin(groups,s)] for pair in joints for s in (pair[:1],pair[1:])}
    mounted=set()
    for n,key in enumerate(keys):
        q=back[n]
        pieces={s:tree(q,f) for s,f in split.items()}
        for pair in joints:
            assert pieces[pair[:1]].overlap(pieces[pair[1:]]),(key,'unseated',pair)
        for pair in near:
            to=tree(q,ff[np.isin(groups,pair[1:])])
            d=min(to.find_nearest(v)[3] for v in q[np.unique(ff[groups==pair[0]])].tolist())
            assert d<.004,(key,'loose',pair,d)
            gap[pair]=max(gap[pair],d)
        outfit=tree(np.vstack([p[n] for p in points]),rest)
        hits=tree(q,ff).overlap(outfit)
        fan_hits=[(a,b) for a,b in hits if tags[b]==4]
        for a,b in fan_hits:
            assert groups[a] in (1324,1408,1414,1688,1872,2013,2261,2513,3018,3916,5624,6445,7534), (key,groups[a])
            assert seams.intersection(rest[b]),(key,'contact beyond upper seam',groups[a])
            mounted.add(int(groups[a]))
        hits=[(a,b) for a,b in hits if tags[b]!=4]
        assert {(groups[a],tags[b]) for a,b in hits}=={(g,1) for g in (1408,2513,4542) if g not in GONE},(key,'attachment')
        for a,b in hits:
            assert z['p'][ff[a],1].max()<1.235,(key,'outside seam',groups[a])
    print('Shoulder seam contacts',sorted(mounted))
    if near:
        print('Without the drop, widest gaps in mm',{k:round(v*1000,2) for k,v in gap.items()})
    print(len(joints),'mounted joints,',3-len(GONE&{1408,2513,4542}),'bodice anchors, checked against outfit across',len(keys),'poses')


if __name__=='__main__':
    verify(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
