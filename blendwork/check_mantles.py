"""Survey packed outfits. After -- optionally supply the folder containing both models.

Contact counts are a review veto until inspected. Authored seams can also make contact.
"""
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
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)<=1, 'Pass a directory containing both packed study models after --'
failures={}
for k,src,family,w in [('04','420a','420MA','W1'),('06','414a','414MA','W3')]:
    name='CD_x'+k
    folder=Path(args[0]) if args else stage/'Mods/romfs/Character/CD'/('x'+k)
    b=s.Body(name,str(folder/(name+'.bfres.zst')))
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
    strapped=k=='06' and len(armor)==len(ids)+60
    if strapped:
        armor,returns=armor[:-60],armor[-60:]
        assert np.array_equal(q[returns[:30]],q[returns[30:,::-1]])
    assert len(armor)==len(ids)
    guard=armor[np.isin(ids,[4,343,123] if k=='04' else [35,6932])]
    personal=parts(v,orig)
    def layer(*keys):
        return f[:len(orig)][np.isin(personal,keys)]
    cloak=layer(1 if k=='04' else 843)
    upper,lower=f[-1600:],f[-3200:-1600]
    assert len(guard) and len(cloak)
    if k=='04':
        center=(v[orig,0]==0)&(parts(v,orig)==1)[:,None]
        # The left-hand fit reverses winding only on the mirrored mantle.
        # Restore corner order before mapping the original centre seam.
        corners=f[:len(orig)].copy()
        if q[guard,0].mean()>0:
            assert np.all(q[guard,0]>0)
            corners[personal==1]=corners[personal==1,::-1]
        assert np.max(abs(q[corners[center],0]))<.0001
    panels=dict(cape=cloak,guard=guard,wrap=lower,chest=upper,
                robe=layer(756 if k=='04' else 278),
                plates=armor[np.isin(ids,[6560,1689,1680,6313] if k=='04' else [316,419,4182,4676])])
    pairs=['cape/guard','cape/skin','wrap/skin','chest/skin','wrap/robe','wrap/plates']
    if k=='04':
        panels.update(tabs=layer(875,1403,2142,2648,3122),pendant=layer(1960),
                      shoulder=armor[np.isin(ids,[1200,1277,1561])])
        pairs+=['chest/pendant','wrap/tabs','guard/skin','cape/shoulder']
    else:
        panels['coat']=layer(2)
        panels['shell']=armor[np.isin(ids,[419,4182])]
        panels['backing']=armor[np.isin(ids,[316,4676])]
        # Classify once in the rest mesh. The sleeves and the torso share one
        # component, and a sleeve hitting the hip can obscure a back panel fault.
        coat=panels['coat']
        robe=panels['robe']
        x,y,z=q[coat].mean(1).T
        panels['torso']=coat[abs(x)<=.29]
        panels['sleeve']=coat[abs(x)>.29]
        panels['back']=coat[(z<-.06)&(y<1.25)&(y>.742)&(abs(x)<.207)]
        x,y,z=q[robe].mean(1).T
        panels['lining']=robe[(z<-.03)&(y<1.27)&(y>.717)]
        # Use the actual draw list after the outfit's concealed-arm mask.
        _,body,skin,*_=b.sh[0]
        hand=skin[(body[skin,0]<-.34).all(1)]
        assert len(hand)
        panels.update(knot=layer(1327),collar=layer(329))
        [(j,mant)]=[(j,faces[parts(rest,faces)==0]) for j,(shape,rest,faces,*_) in enumerate(b.sh)
                    if j!=1 and shape.endswith('__Mat_Dress')]
        pairs+=['coat/guard','wrap/coat','chest/robe','chest/coat','plates/coat',
                'mantle/guard','mantle/skin','mantle/cape','wrap/knot','chest/collar']
        pairs+=['lining/back','plates/torso','plates/sleeve','sleeve/hand','plates/hand','shell/backing']
        if strapped:
            from scipy.spatial import cKDTree
            # Use the full white cloth and the free span of the back sash.
            # The neckline is a stitched seam shared with the clasp.
            part=personal[v[orig,2].min(1).argmin()]
            ribbon=layer(part)
            assert len(ribbon)==290
            panels['ribbon']=ribbon[q[ribbon,1].max(1)<1.415]
            links=layer(612,730,941,1005,1288,1328,1507,1533,1817,1855,2127,2196,2472)
            assert len(links)==752
            panels['chain']=links
            pairs+=['ribbon/cloth','chain/ribbon']
            panels['straps']=returns[:30]
            pairs+=['straps/torso','straps/robe','straps/sleeve','straps/hand','straps/wrap']
            edges=panels['straps'].ravel()
            rim=np.unique(panels['plates'])
            dist,idx=cKDTree(q[rim]).query(q[edges])
            assert np.max(dist)<1e-6
            mates=rim[idx]
            for layer in ('shell','backing'):
                assert np.isin(mates,panels[layer]).reshape(-1,3).any(1).all()
            print(name,'waist straps',len(edges)//3,'stitched faces')
            def areas(points):
                a,b,c=points[np.vstack([panels['plates'],panels['straps']])].transpose(1,0,2)
                return np.linalg.norm(np.cross(b-a,c-a),axis=1)
            resting=areas(q)
            assert np.all(resting>0)
            idle_ratio=[]
    assert all(len(t) for t in panels.values())
    print(name,'pair order',pairs,flush=True)
    def test(P,clip,frame):
        layers={key:(P[1],t) for key,t in panels.items()}
        if strapped:
            assert np.max(abs(P[1][edges]-P[1][mates]))<1e-5, (clip,frame,'split keeper')
            layers['cloth']=(P[j],b.sh[j][2])
            if clip.startswith('Idle'):
                ratio=areas(P[1])/resting
                idle_ratio.append([ratio[:-30].min(),ratio[-30:].min()])
        layers['skin']=(P[0],b.sh[0][2])
        if k=='06':
            layers['mantle']=(P[j],mant)
            layers['hand']=(P[0],hand)
        surfaces={key:tree(*surface) for key,surface in layers.items()}
        if k=='06' and clip=='bind':
            backing=np.vstack((P[0],P[1]))
            base_faces=np.vstack((b.sh[0][2],f[:len(orig)]+len(P[0])))
            base_tree=tree(backing,base_faces)
            for outside,inside in [(419,316),(4182,4676)]:
                outer,inner=(armor[ids==part] for part in (outside,inside))
                assert len(outer) and len(inner)
                seat=tree(P[1],inner)
                # A vertex of either layer can be nearest the other surface.
                for label,pts,faces,other in [('lining',backing,base_faces,base_tree),
                                              ('shell',P[1],outer,tree(P[1],outer))]:
                    gap=min(min(seat.find_nearest(pt)[3] for pt in pts[np.unique(faces)]),
                            min(other.find_nearest(pt)[3] for pt in P[1][np.unique(inner)]))
                    hits=len(seat.overlap(other))
                    print(name,inside,label,'anchor mm',gap*1000,'contacts',hits)
                    if hits or gap>.003:failures[f'{name}/{inside}/{label}']=(hits,gap*1000)
            for side in [35,6932]:
                points=P[1][np.unique(armor[ids==side])]
                gap=min(surfaces['coat'].find_nearest(point)[3] for point in points)
                print(name,'badge',side,'minimum sleeve gap mm',gap*1000)
                if gap>.003:failures[name+'/badge/'+str(side)]=gap*1000
        counts=[]
        for pair in pairs:
            left,right=pair.split('/')
            hits=surfaces[left].overlap(surfaces[right])
            counts.append(len(hits))
            if hits:
                points,faces=layers[left]
                center=points[faces[hits[0][0]]].mean(0)
                print(name,clip,frame,pair,len(hits),'example local faces',hits[0],
                      'left centroid mm',np.rint(center*1000).astype(int).tolist())
        return counts
    bind=test([x[1] for x in b.sh],'bind',0)
    print(name,'bind',bind,flush=True)
    all_contacts=[]
    for clip in ['AttackC','IdleLoop','IdleStart','IdleDLoop','IdleDStart']:
        d,A,_=s.clipf([family],w,clip)
        tests=[]
        for frame in range(0,A.frames,6):
            pose=b.pose(d,A,frame)
            W=s.gsettle(b,pose,s.gcols(b,pose),[],pat='.')[0]
            P=b.skin(W)
            assert all(np.isfinite(p).all() for p in P)
            tests.append(test(P,clip,frame))
        all_contacts.extend(tests)
        print(name,clip,len(tests),'contact frames',np.count_nonzero(tests,axis=0),'max pairs',np.max(tests,axis=0),flush=True)
    assert len(all_contacts)>=150
    if strapped:
        print(name,'minimum idle area ratios, plates and fasteners',np.min(idle_ratio,axis=0))
        assert np.min(idle_ratio)>.25, 'collapsed waist face'
    frames=np.count_nonzero(all_contacts,axis=0)
    failures[name]={p:(r,int(n)) for p,r,n in zip(pairs,bind,frames) if r or n}
    print(name,len(all_contacts),'bind pairs and motion frames',failures[name],flush=True)
assert not any(failures.values()), 'Inspect flagged layers before approval'
