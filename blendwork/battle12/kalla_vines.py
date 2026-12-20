"""Fit Kalla’s green vines and heart leaves to the two Apsaras swags in Kalla's battle scene.

The angle and slant coordinates below follow the fitted flounce, in mm.
Run in Blender with -- input.blend output.blend to refit a copy.
"""
from pathlib import Path
import sys
import numpy as np

NAME = 'Kalla • Leaf garlands'
TIER = 'Kalla • Apsaras middle skirt'
# The CD_007 half of Kalla's fitted atlas includes the natural greens
# from the waist, wraps and the shadowed backs of the leaves.
SHADE, GREEN, SAGE, PALE = (87,1025), (1875,70), (898,290), (1600,559)
PERSONAL = 'Kalla • Original • CD_007_Dress'


def design(p, f, weights):
    """Ray fit the paths to the outside of the cloth and inherit its skinning."""
    pts, wt, faces, uvs, parts = [], [], [], [], []
    # Positive lift travels outwards and up, across the slope of the flounce.
    xyz = np.array(p, float) * 1000
    theta = np.degrees(np.arctan2(xyz[:, 0], xyz[:, 2]))
    radius = np.hypot(xyz[:, 0], xyz[:, 2])
    flat = np.stack([theta, radius-xyz[:, 1]], axis=1)
    tri = flat[f]
    valid = np.ptp(tri[:, :, 0], axis=1) < 30
    a, b, c = tri.transpose(1, 0, 2)
    mat = np.stack([a-c, b-c], axis=2)
    valid &= abs(np.linalg.det(mat)) > .001
    inv = np.zeros_like(mat)
    inv[valid] = np.linalg.inv(mat[valid])

    def anchor(angle, d):
        co = np.einsum('nij,nj->ni', inv, [angle,d]-c)
        bary = np.c_[co, 1-co.sum(axis=1)]
        inside = np.where(valid & (bary.min(axis=1)>-1e-7))[0]
        assert len(inside), (angle, d)
        s = inside[np.argmax(np.einsum('ij,ij->i', xyz[f[inside],1], bary[inside]))]
        pos = bary[s] @ xyz[f[s]]
        weight = bary[s] @ weights[f[s]]
        u = np.radians(angle)
        edge = np.array([np.cos(u), 0., -np.sin(u)])
        along = np.array([np.sin(u), -1., np.cos(u)]) * .70710678
        out = np.cross(along, edge)
        return pos, weight, edge, along, out

    def point(pos, weight):
        pts.append(pos/1000)
        wt.append(weight)
        return len(pts)-1

    def surface(face, color, coords):
        faces.append(face)
        uvs.append((np.array(coords)*[6, 11] + color)/2048)

    def sweep(rings, colors, label, stem=0):
        # Winding follows the section around the direction of travel.
        start = len(faces)
        n = len(colors)
        for j, (r, s) in enumerate(zip(rings, rings[1:])):
            x, y = (1,-1) if j%2 else (-1,1)
            for h, color in enumerate(colors):
                if j < stem: color=GREEN
                k = (h+1)%n
                surface((r[h],r[k],s[k]), color, [(-1,x),(1,x),(1,y)])
                surface((r[h],s[k],s[h]), color, [(-1,x),(1,y),(-1,y)])
        for ids in [rings[0][::-1],rings[-1]]:
            for h in range(1,n-1):
                surface((ids[0],ids[h],ids[h+1]), GREEN, [(-1,0),(1,1),(1,-1)])
        parts.append((label,start,len(faces)))

    # Measured from the axes of CD_419a's 32 separate skirt pendants.
    # Each tuple gives the root angles, slant positions in mm, flare
    # angles and lengths. The two hips have different constructions.
    guides = {
        -1: ([-145,-131,-119,-106,-93,-81,-67,-54,-41,-28,-15],
             [-383,-338,-296,-263,-248,-247,-252,-263,-291,-329,-380],
             [-4,-4,-3,-4,-2,1,2,4,7,6,5],
             [129,133,140,147,148,147,146,145,143,142,142]),
        1: ([54,61,69,76,84,92,101,108,115,121,126],
            [-316,-290,-271,-254,-244,-237,-231,-227,-234,-251,-273],
            [-12,-9,-6,-4,-2,0,2,4,6,8,10],
            [149,151,152,151,151,152,154,155,154,149,141])
    }
    top_slant = [-412,-387,-374,-371,-373,-377,-388,-402,-422,-439]
    ends = []

    def unit(x):
        return x/np.linalg.norm(x)

    def ray(angle):
        a=np.radians(angle)
        edge=np.array([np.cos(a),0,-np.sin(a)])
        down=np.array([np.sin(a),-1,np.cos(a)])/np.sqrt(2)
        return edge,down,np.cross(down,edge)

    def spline(values,x):
        j=min(int(x),len(values)-2)
        t=x-j
        a,b=values[j:j+2]
        m=(b-values[j-1])/2 if j else b-a
        n=(values[j+2]-a)/2 if j<len(values)-2 else b-a
        return a+t*(m+t*(3*(b-a)-2*m-n+t*(2*(a-b)+m+n)))

    def guide(angles,slant,base):
        samples=[]
        for t in np.arange(0,len(angles)-.99,.25):
            angle,d=spline(angles,t),spline(slant,t)
            edge,down,out=ray(angle)
            _,w,_,_,_=anchor(angle,d*np.sqrt(2))
            height=spline(base,t)
            samples.append((d*down+height*out,w,edge,down,out))
        return samples

    def wire(samples,label,r):
        rings=[]
        for j,(pos,w,edge,down,out) in enumerate(samples):
            axis=unit(np.cross(out,samples[min(j+1,len(samples)-1)][0]-samples[max(0,j-1)][0]))
            rings.append([point(pos+r*(v*out+u*axis),w)
                          for u,v in [(1,0),(.55,.83),(-.55,.83),(-1,0),(0,-.8)]])
        sweep(rings,[GREEN,SAGE,SAGE,GREEN,SHADE],label)

    def branch(nodes,side,j,high,span=19.5):
        rings=[]
        # Two rounded lobes rising on either side of a folded central vein.
        section=[(1,0),(.66,.18),(.07,.23),(-.07,.23),(-.66,.18),(-1,0),(-.52,-.14),(.52,-.14)]
        for t,r,notch in [(0,.18,0),(.13,.16,0),(.18,.17,0),(.294,.32,.038),
                          (.366,.79,.091),(.446,1,.112),(.54,.88,.065),
                          (.71,.58,.02),(.9,.25,0),(1,.045,0)]:
            pos,w,edge,down,out=nodes(t)
            rings.append([point(pos+span*r*(u*edge+v*out)-notch*105*abs(u)*down,w)
                          for u,v in section])
        sweep(rings,[GREEN,GREEN,SAGE,GREEN,GREEN,SHADE,SHADE,SHADE],
              ('leaf',side,high,j),stem=3)

    for side,(old,d,flare,lengths) in guides.items():
        if side<0:
            ang=np.interp(old,[-145,-93,-81,-15],[-129,-91.875,-81,-23])
            d=np.array(d)+[43,19,20,38,60,61,45,31,28,24,43]
            heights=[677,689.5,682,691,705,706,701,689,676,663,659]
        else:
            # Space the eleven roots along the arc, including the drawing hand.
            ang=np.array([55.,61.7,68.5,75.,81.6,88.2,94.8,101.4,108.,114.6,121.])
            d=np.array(d)+[23,9,8,4,3,2,0,0,-4,-6,-4]
            heights=[704,708,724,725,720,720,730,732,732,726,718]
        lower=guide(ang,d,heights)
        inner=guide(ang,d-25,heights)
        wire(lower,('vine',side,False),4.4)
        wire(inner,('rail',side,False),3.8)
        for j in [0,-1]:
            wire([lower[j],inner[j]],('stay',side,j),4.2)
            ends.append((side,None,*inner[j]))
        # Leave every other leaf off, retaining both end leaves.
        for j,delta in enumerate(flare):
            if j%2:continue
            root,w,edge,down,out=lower[j*4]
            direction=unit(down+edge*np.radians(delta)*(np.hypot(root[0],root[2])+95)/lengths[j])
            lateral=unit(np.cross(out,direction))
            def curve(t):
                center=root+lengths[j]*t*direction+(23*t-12*t*t)*out
                # Return the stem under the fingers in IdleDStart frame 36.
                if side>0 and j==2:
                    center-=12*np.sin(np.pi*np.sqrt(t))*out
                return center,w,lateral,direction,out
            branch(curve,side,j,False,16.5 if side>0 and j<=3 else 19.5)
        if side>0:
            continue
        # Long upper leaves sit across the pair of rails, staggered
        # between the lower leaves as on the class skirt.
        a=[-120.,-110.,-101.,-91.,-81.,-70.,-59.,-48.,-37.,-28.]
        high=guide(a,np.array(top_slant)+[41,28,26,28,45,48,51,57,55,59],
                   [688,690,690,693,693,690,683,676,666,661])
        # Sweep over the forearm in AttackSC without changing the drape
        # weights at the stitched roots. Distances follow the skirt in mm.
        for k,(pos,w,edge,down,out) in enumerate(high):
            rear=max(0,1-((k-14)/5.7)**2)**2
            front=max(0,1-((k-24)/6.4)**2)**2
            pos=pos+rear*(-16*down-4*out+10*edge)
            pos=pos+front*(-20*down+22*out-17*edge)
            high[k]=(pos,w,edge,down,out)
        # The upper vine ties together all ten roots below the ruffle.
        wire(high,('crown',side,True),3.9)
        for j in (0,2,4,8,9):
            ends.append((side,j,*high[4*j]))
        for j in range(0,10,2):
            root=4*j
            top,w0,_,_,normal=high[root]
            # Leave room for the passing forearm in AttackSC.
            slot=4*j+2
            end,w1,_,along,n1=lower[slot]
            # Keep the top drops long enough to overlap the two thin
            # horizontal bands, including where they rise at the sides.
            ext=max(8.,120.-np.linalg.norm(end-top))
            end=end+ext*unit(along+(j-4.5)*.07*lower[slot][2])+n1*(9+ext*.10)
            def spoke(t):
                w=w0*(1-t)+w1*t
                if j in (4,6):
                    # Flex with the neighbouring fold at the wrist, retaining
                    # the exact band weights at both ends of the leaf.
                    influence=.09*np.sin(t*np.pi)**.75
                    w*=1-influence
                    w[26 if j==4 else 22]+=influence
                out=unit(normal*(1-t)+n1*t)
                down=unit(end-top)
                edge=unit(np.cross(out,down))
                bend={4:5,7:3}.get(j,0)
                center=top*(1-t)+end*t+out*t+(out*({0:13,6:12,7:26}.get(j,8))+edge*bend)*np.sin(t*np.pi)
                if j==6:
                    # Bow around the wrist in AttackSC 204 without sliding the
                    # root along the band. Preserve the four-weight limit.
                    ang=np.arctan2(top[0],top[2])
                    across,_,away=ray(np.degrees(ang))
                    center+=(20*away-6*across)*np.sin(t*np.pi)**.55
                    influence=.10*np.sin(t*np.pi)**.44
                    w[np.argsort(-w)[4:]]=0
                    w*=1-influence
                    w[22]+=influence
                return center,w,edge,down,out
            branch(spoke,side,j,True,15.5)

    # Two riveted leaf clasps per hip and five upper pins. Fit each post along the actual
    # surface normal ray through its seat, including across doubled folds.
    for side, pin, pos, w, edge, down, out in ends:
        v = xyz[f]
        mat = np.stack([v[:,0]-v[:,2], v[:,1]-v[:,2], np.tile(out,(len(v),1))], axis=2)
        use = abs(np.linalg.det(mat))>1e-6
        test = np.einsum('nij,nj->ni', np.linalg.inv(mat[use]), pos-v[use,2])
        ok = (test[:,0]>=0)&(test[:,1]>=0)&(test[:,0]+test[:,1]<=1)
        depth = test[ok,2].min()
        assert 3 < depth < 50, (pin,depth)
        if pin is not None:
            rings = []
            for h,scale in [(-depth-2.0,2.8),(0.,5.5),(3.,5.4),(6.,2.4)]:
                rings.append([point(pos+h*out+scale*(np.cos(t)*edge-np.sin(t)*down),w)
                              for t in np.arange(6)*np.pi/3])
            sweep(rings,[GREEN]*6,('pin',side,pin))
            continue
        rings = []
        shape = [(0.,1.3),(-.68,.46),(-.82,0),(-.64,-.68),
                 (0,-1.45),(.64,-.68),(.82,0),(.68,.46)]
        for h,scale in [(-depth-1.5,3),(.5,4.),(1.,13.),(5.,15.),(7.,10.)]:
            rings.append([point(pos+h*out+scale*(x*edge-y*down),w) for x,y in shape])
        sweep(rings,[GREEN]*8,('clasp',side))
        rings = [[point(pos+h*out+scale*(x*edge-y*down),w) for x,y in shape]
                 for h,scale in [(6.95,7.4),(8.8,7.5),(11.7,1.25)]]
        sweep(rings,[SAGE]*4+[PALE]*4,('bud',side))

    wt = np.array(wt)
    idx = np.argsort(-wt,axis=1)[:,:4]
    w = np.maximum(np.take_along_axis(wt,idx,axis=1),0)
    w /= w.sum(1)[:,None]
    return np.array(pts), np.array(faces), np.array(uvs), idx, w, parts


def close_return(tier):
    """Continue the outer fold and lining up to the top edge below the ruffle."""
    import bmesh
    mesh = tier.data
    if len(mesh.polygons) == 926:
        return
    assert len(mesh.polygons) == 920
    bm = bmesh.new()
    bm.from_mesh(mesh)
    source = bm.verts.layers.int['fw_vertex']
    ids = {v[source]: v for v in bm.verts}
    layer = bm.loops.layers.uv.active
    coords = {v: v.link_loops[0][layer].uv.copy() for v in bm.verts}
    for tri in [(21037,21040,21044), (21037,21044,21057), (21057,21044,21053),
                (20532,20534,20525), (20525,20534,20526), (20522,20525,20526)]:
        face = bm.faces.new([ids[i] for i in tri])
        face.smooth = True
        for loop in face.loops:
            loop[layer].uv = coords[loop.vert]
        assert all(e.is_boundary or e.is_contiguous for e in face.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(mesh.polygons) == 926


def build(source, target):
    import bpy
    import bmesh
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from prepare import load, verify
    assert source.resolve() != target.resolve()
    load(source)
    coll = bpy.data.collections['Battle']
    tier = coll.objects[TIER]
    close_return(tier)
    assert tier.vertex_groups[22].name == 'Jnt_C_SkirtF0'
    points = np.array([(v.co.x, v.co.z, -v.co.y) for v in tier.data.vertices])
    tris = np.array([tuple(poly.vertices) for poly in tier.data.polygons])
    skin = np.zeros((len(points),len(tier.vertex_groups)))
    for v in tier.data.vertices:
        for g in v.groups:
            skin[v.index,g.group] = g.weight
    p, f, uv, idx, w, labels = design(points, tris, skin)
    if NAME in coll.objects:
        old = coll.objects[NAME]
        mesh = old.data
        bpy.data.objects.remove(old,do_unlink=True)
        assert not mesh.users
        bpy.data.meshes.remove(mesh)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(np.c_[p[:,0], -p[:,2], p[:,1]].tolist(), [], f.tolist())
    mesh.update()
    assert not mesh.validate()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(face.calc_area()>1e-11 for face in bm.faces)
    bm.free()
    for _,start,end in labels:
        # Each clasp, leaf and rail is a separate closed shell.
        a,b,c = p[f[start:end]].transpose(1,0,2)
        assert (a*np.cross(b,c)).sum() > 0
    for poly in mesh.polygons:
        poly.use_smooth = True
    layer = mesh.uv_layers.new(name='UVMap')
    for loop,(u,v) in zip(layer.data,uv.reshape(-1,2),strict=True):
        loop.uv = (float(u),1-float(v))
    # Inherit the CD_007 vine and leaf vertex flags. The positions,
    # tangent frame and weights belong to the fitted skirt.
    attr = mesh.attributes.new(name='fw_vertex',type='INT',domain='POINT')
    for tag,start,end in labels:
        for v in np.unique(f[start:end]):
            attr.data[int(v)].value = 9045 if tag[0]=='leaf' else 9651
    obj = tier.copy()
    obj.data = mesh
    obj.name = NAME
    obj['source_asset'] = 'CD_007'
    obj['source_shape'] = 1
    mesh.materials.append(coll.objects[PERSONAL].active_material)
    coll.objects.link(obj)
    if not len(obj.vertex_groups):
        for group in tier.vertex_groups:
            obj.vertex_groups.new(name=group.name)
    assert list(obj.vertex_groups.keys()) == list(tier.vertex_groups.keys())
    for j,(groups,values) in enumerate(zip(idx,w,strict=True)):
        for g,value in zip(groups,values):
            if value>0:
                obj.vertex_groups[int(g)].add([j],float(value),'REPLACE')
    obj['fw_shape'] = 16
    obj['fitted_to'] = TIER
    obj['leaf_count'] = sum(tag[0]=='leaf' for tag,_,_ in labels)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    verify('Kalla',target)


if __name__ == '__main__':
    build(*(Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]))
