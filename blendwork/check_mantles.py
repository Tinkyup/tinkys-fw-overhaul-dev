"""Survey the fitted cape, blade, fasteners and new cloth through class clips in Blender."""
import sys
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0,'/home/claude/blendwork')
import survey as s

def parts(p,t):
    _,inv=np.unique(np.rint(p*10000),axis=0,return_inverse=True)
    tri=inv.ravel()[t]
    graph=coo_matrix((np.ones(t.size),(tri.ravel(),np.roll(tri,1,1).ravel())),shape=(int(tri.max())+1,)*2)
    return connected_components(graph,directed=False)[1][tri[:,0]]

def tree(points,t):
    u,i=np.unique(t,return_inverse=True)
    return BVHTree.FromPolygons(points[u].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)

work=Path('/home/claude/deliver195/native12')
stage=work/(work/'latest.txt').read_text().strip()
for k,src,family,w in [('04','420a','420MA','W1'),('06','414a','414MA','W3')]:
    name='CD_x'+k
    b=s.Body(name,str(stage/'Mods/romfs/Character/CD'/('x'+k)/(name+'.bfres.zst')))
    assert not b.skip
    for u in s.udm(b).values():
        if u.get('cloth_use_mass_param',[0])[0]:u['cloth_use_mass_param']=[0]
        if len(u.get('col',[]))>2 and u['col'][2]==2:u['col'][2]=0
    _,q,f,*_=b.sh[1]
    _,v,orig,*_=s.Body('CD_0'+k).sh[1]
    donor=s.Body('CD_'+src)
    _,a,t,*_=next(o for o in donor.sh if '_Dress__' in o[0])
    ids=parts(a,t)
    sel=([4,343,123,1561,1200,1277,6560,1689,1680,6313,5766,2955,6396,3195,4150,5929,4045,6334] if k=='04' else
         [419,4182,4676,316,341,5025,4678,412,117,6447,108,6269,35,6932,1424,3986,1461,3991,1534,4030,1418,3987,2327,4483,1068,3722,1183,3796,1086,3735,3911,1241])
    ids=ids[np.isin(ids,sel)]
    armor=f[len(orig):-3200]
    assert len(armor)==len(ids)
    guard=armor[np.isin(ids,[4,343,123] if k=='04' else [35,6932])]
    cloak=f[:len(orig)][parts(v,orig)==(1 if k=='04' else 843)]
    upper,lower=f[-1600:],f[-3200:-1600]
    assert len(guard) and len(cloak)
    if k=='04':
        center=(v[orig,0]==0)&(parts(v,orig)==1)[:,None]
        assert np.max(abs(q[f[:len(orig)][center],0]))<.0001
    def test(P):
        body=tree(P[0],b.sh[0][2])
        cape=tree(P[1],cloak)
        arm=tree(P[1],guard)
        capes=[cape]
        if k=='06':
            for j,(shape,rest,faces,*_) in enumerate(b.sh):
                if j!=1 and shape.endswith('__Mat_Dress'):
                    capes.append(tree(P[j],faces[parts(rest,faces)==0]))
        return [sum(len(c.overlap(arm)) for c in capes),sum(len(c.overlap(body)) for c in capes),len(body.overlap(tree(P[1],lower))),len(body.overlap(tree(P[1],upper)))]
    print(name,'cape/guard cape/skin wrap/skin chest/skin pairs at rest',test([x[1] for x in b.sh]),flush=True)
    all_contacts=[]
    for clip in ['AttackC','IdleLoop','IdleStart','IdleDLoop','IdleDStart']:
        d,A,_=s.clipf([family],w,clip)
        tests=[]
        for frame in range(0,A.frames,6):
            pose=b.pose(d,A,frame)
            W=s.gsettle(b,pose,s.gcols(b,pose),[],pat='.')[0]
            P=b.skin(W)
            assert all(np.isfinite(p).all() for p in P)
            tests.append(test(P))
        all_contacts.extend(tests)
        print(name,clip,len(tests),'contact frames',np.count_nonzero(tests,axis=0),'max pairs',np.max(tests,axis=0),flush=True)
    assert len(all_contacts)>=150
    assert not any(c[0] for c in all_contacts), 'cape hits forearm gear'
